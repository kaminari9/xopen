#!/usr/bin/env python3
"""
Keep xopen's Open Family directory alive.

Every run it:
  1. discovers new Open* projects from public, keyless sources (GitHub, HN),
  2. filters them hard (name shape, score, reachable homepage, no duplicates),
  3. appends survivors to data/open-family.json (the single source of truth),
  4. health-checks existing entries and hides links that stay broken,
  5. rebuilds the English, Chinese, and Japanese pages from that JSON.

Because every locale is rendered from the same data file, automatic additions
can no longer make the three language pages drift apart.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_open_family as builder  # noqa: E402

USER_AGENT = "xopen-open-family-updater/2.0 (+https://xopen.io/open-family.html)"
DEFAULT_DAYS = 21
DEFAULT_LIMIT = 3
MIN_SCORE = 55
HEALTH_FAIL_LIMIT = 3

# A curated directory should not swallow every new repo called "open-something".
# Only projects with real traction are published straight into the grid; the
# rest land on the public Radar strip, which is explicitly labelled as raw,
# auto-discovered signal.
PUBLISH_SCORE = 75
PUBLISH_STARS = 800
PUBLISH_POINTS = 100
RADAR_KEEP = 8
RADAR_MAX_AGE_DAYS = 60


@dataclass
class Candidate:
    name: str
    url: str
    description: str
    source: str
    category: str
    chips: list[str] = field(default_factory=list)
    score: int = 0
    stars: int = 0
    points: int = 0
    repo: str = ""
    license: str = ""
    pushed: str = ""

    def publishable(self) -> bool:
        # Only GitHub repos can enter the curated grid unattended: their name is
        # the actual project name, unlike a name scraped out of a news headline.
        if self.source != "GitHub" or " " in self.name.strip():
            return False
        return self.score >= PUBLISH_SCORE and self.stars >= PUBLISH_STARS


# --------------------------------------------------------------------------- io


def fetch_json(url: str, timeout: int = 20) -> dict:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if urllib.parse.urlparse(url).netloc == "api.github.com" and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8", "replace"))


def fetch_bytes(url: str, timeout: int = 20) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def url_alive(url: str, timeout: int = 15) -> bool:
    if url.startswith("/"):
        return True
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                if response.status < 400:
                    return True
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 405, 429):  # bot walls, not dead links
                return True
        except Exception:
            continue
    return False


# ------------------------------------------------------------------- filtering


def normalize_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def clean_text(value: str, limit: int = 170) -> str:
    import html as html_module

    value = html_module.unescape(value or "")
    value = re.sub(r"\s+", " ", value).strip()
    value = re.sub(r"[\x00-\x1f\x7f]", "", value)
    if len(value) <= limit:
        return value
    # 在词边界截断并用省略号收尾，避免 "Bring any AG." 这种看似完整的半句
    return value[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,.;:-") + "…"


def plausible_open_name(name: str) -> bool:
    name = name.strip()
    if not re.match(r"(?i)^open[a-z0-9][a-z0-9 ._-]{1,45}$", name):
        return False
    lowered = name.lower()
    if lowered in {"open", "opensource", "open source", "open-source", "openai api", "open issue", "open source project"}:
        return False
    if re.search(r"\b(raises|raised|launches|launched|announces|announced|releases|released|adds|added|hits|hit|gets|got)\b", lowered):
        return False
    if re.search(r"\b(the|first|new|open-source|opensource|source-available)\b", lowered):
        return False
    if lowered.count("-") >= 2 or lowered.count("_") >= 2:
        return False
    if any(part in lowered for part in ("cookbook", "examples", "sample", "template", "starter", "sdk", "python", "javascript", "typescript", "skill", "plugin", "package", "awesome", "clone", "tutorial")):
        return False
    if lowered.startswith("openai") and lowered != "openai":
        return False
    return True


def category_for(text: str) -> tuple[str, list[str]]:
    haystack = text.lower()
    rules = [
        ("observability", ["observability", "logging", "logs", "metrics", "traces", "monitoring", "analytics", "status", "session replay"], ["observability", "monitoring", "analytics"]),
        ("security", ["security", "auth", "authorization", "identity", "secret", "secrets", "vault", "vpn", "tls", "compliance", "sanctions"], ["security", "identity", "compliance"]),
        ("infra", ["infrastructure", "kubernetes", "cloud", "database", "devops", "terraform", "iac", "deploy", "storage"], ["cloud", "infra", "automation"]),
        ("knowledge", ["dataset", "map", "maps", "research", "scholarly", "library", "catalog", "knowledge", "encyclopedia"], ["data", "knowledge", "API"]),
        ("devtools", ["developer", "coding", "code", "agent", "cli", "ide", "sdk", "github", "build", "react", "next.js"], ["devtools", "agents", "workflow"]),
        ("ai", ["ai", "llm", "model", "prompt", "rag", "chat", "ollama", "mcp", "memory"], ["AI", "LLM", "agents"]),
    ]
    for category, needles, chips in rules:
        if any(needle in haystack for needle in needles):
            return category, chips
    return "devtools", ["open", "tooling", "web"]


def score_candidate(name: str, description: str, url: str, stars: int = 0, points: int = 0) -> int:
    score = 0
    if plausible_open_name(name):
        score += 35
    if re.match(r"(?i)^open[A-Z0-9]", name.replace("-", "")):
        score += 10
    if description:
        score += 10
    if stars >= 500:
        score += 25
    elif stars >= 100:
        score += 15
    elif stars >= 25:
        score += 8
    if points >= 50:
        score += 15
    elif points >= 10:
        score += 8
    domain = urllib.parse.urlparse(url).netloc.lower()
    if domain and not any(blocked in domain for blocked in ("facebook.com", "x.com", "twitter.com", "reddit.com")):
        score += 10
    if any(word in (name + " " + description).lower() for word in ("ai", "agent", "open source", "self-host", "cloud", "security", "observability", "data")):
        score += 10
    return score


# ------------------------------------------------------------------- discovery


def discover_github(since: dt.date) -> list[Candidate]:
    queries = [
        f"open in:name stars:>20 created:>={since.isoformat()}",
        f"open in:name topic:ai stars:>10 created:>={since.isoformat()}",
        f"open in:name topic:self-hosted stars:>10 created:>={since.isoformat()}",
        f"open in:name topic:developer-tools stars:>10 created:>={since.isoformat()}",
    ]
    results: list[Candidate] = []
    for query in queries:
        params = urllib.parse.urlencode({"q": query, "sort": "stars", "order": "desc", "per_page": "12"})
        try:
            data = fetch_json(f"https://api.github.com/search/repositories?{params}")
        except Exception as exc:
            print(f"github discovery failed for {query!r}: {exc}", file=sys.stderr)
            continue
        for repo in data.get("items", []):
            name = repo.get("name") or ""
            if not plausible_open_name(name):
                continue
            homepage = (repo.get("homepage") or "").strip()
            if not homepage.startswith(("http://", "https://")):
                continue
            description = clean_text(repo.get("description") or f"Open project from {repo.get('full_name', name)}.")
            category, chips = category_for(f"{name} {description} {' '.join(repo.get('topics') or [])}")
            stars = int(repo.get("stargazers_count") or 0)
            results.append(Candidate(
                name=name,
                url=homepage,
                description=description,
                source="GitHub",
                category=category,
                chips=chips,
                score=score_candidate(name, description, homepage, stars=stars),
                stars=stars,
                repo=repo.get("full_name") or "",
                license=(repo.get("license") or {}).get("spdx_id") or "",
                pushed=(repo.get("pushed_at") or "")[:10],
            ))
        time.sleep(1)
    return results


def discover_hacker_news(since: dt.date) -> list[Candidate]:
    timestamp = int(dt.datetime.combine(since, dt.time.min, tzinfo=dt.UTC).timestamp())
    params = urllib.parse.urlencode({
        "query": "Open",
        "tags": "story",
        "numericFilters": f"created_at_i>{timestamp},points>25",
        "hitsPerPage": "40",
    })
    try:
        data = fetch_json(f"https://hn.algolia.com/api/v1/search_by_date?{params}")
    except Exception as exc:
        print(f"hacker news discovery failed: {exc}", file=sys.stderr)
        return []

    results: list[Candidate] = []
    for hit in data.get("hits", []):
        title = clean_text(hit.get("title") or hit.get("story_title") or "", 120)
        match = re.search(r"\b(Open[A-Za-z0-9][A-Za-z0-9._-]{1,30})", title)
        if not match:
            continue
        name = match.group(1).strip(" -:|")
        if not plausible_open_name(name):
            continue
        target = hit.get("url")
        if not target:
            continue
        category, chips = category_for(title)
        points = int(hit.get("points") or 0)
        results.append(Candidate(
            name=name,
            url=target,
            description=title,
            source="Hacker News",
            category=category,
            chips=chips,
            score=score_candidate(name, title, target, points=points),
            points=points,
        ))
    return results


def dedupe(candidates: Iterable[Candidate], names: set[str], urls: set[str]) -> list[Candidate]:
    seen_names, seen_urls = set(names), set(urls)
    output: list[Candidate] = []
    for candidate in sorted(candidates, key=lambda item: item.score, reverse=True):
        key = normalize_name(candidate.name)
        url = candidate.url.rstrip("/")
        if key in seen_names or url in seen_urls or candidate.score < MIN_SCORE:
            continue
        seen_names.add(key)
        seen_urls.add(url)
        output.append(candidate)
    return output


# ----------------------------------------------------------------------- write


def logo_for(candidate: Candidate, brands_dir: Path, dry_run: bool) -> str:
    slug = builder_slug(candidate.name)
    target = brands_dir / f"{slug}-auto.png"
    if target.exists():
        return f"/assets/brands/{target.name}"
    domain = urllib.parse.urlparse(candidate.url).netloc
    if not domain:
        return "/assets/brands/xopen.svg"
    favicon_url = "https://www.google.com/s2/favicons?" + urllib.parse.urlencode({
        "sz": "128", "domain_url": f"https://{domain}"})
    if dry_run:
        return f"/assets/brands/{target.name}"
    try:
        data = fetch_bytes(favicon_url)
        if len(data) >= 120:
            target.write_bytes(data)
            return f"/assets/brands/{target.name}"
    except Exception as exc:
        print(f"logo fetch failed for {candidate.name}: {exc}", file=sys.stderr)
    return "/assets/brands/xopen.svg"


def builder_slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:60] or "open-project"


def entry_from(candidate: Candidate, logo: str, today: dt.date) -> dict:
    desc = candidate.description
    facts = {key: value for key, value in (("repo", candidate.repo), ("stars", candidate.stars),
                                           ("license", candidate.license), ("pushed", candidate.pushed)) if value}
    return {
        **facts,
        "id": builder_slug(candidate.name),
        "name": candidate.name,
        "url": candidate.url,
        "logo": logo,
        "category": candidate.category,
        "source": candidate.source,
        "auto": True,
        "added": today.isoformat(),
        "i18n": {
            "en": {"desc": f"{desc} Auto-discovered from {candidate.source}.", "chips": candidate.chips[:3]},
            "zh": {"desc": f"{desc}（自动收录，来源：{candidate.source}）", "chips": candidate.chips[:3]},
            "ja": {"desc": f"{desc}（{candidate.source} から自動収録）", "chips": candidate.chips[:3]},
        },
    }


def radar_item(candidate: Candidate, today: dt.date) -> dict:
    return {
        "id": builder_slug(candidate.name),
        "name": candidate.name,
        "url": candidate.url,
        "category": candidate.category,
        "source": candidate.source,
        "stars": candidate.stars,
        "points": candidate.points,
        "found": today.isoformat(),
        "desc": candidate.description,
    }


def merge_radar(existing: list[dict], fresh: list[dict], today: dt.date, known_urls: set[str]) -> list[dict]:
    """Newest first, deduped, capped, and aged out."""
    merged: list[dict] = []
    seen: set[str] = set()
    for item in fresh + existing:
        url = item.get("url", "").rstrip("/")
        if not url or url in seen or url in known_urls:
            continue
        try:
            age = (today - dt.date.fromisoformat(item.get("found", ""))).days
        except ValueError:
            age = 0
        if age > RADAR_MAX_AGE_DAYS:
            continue
        seen.add(url)
        merged.append(item)
    return merged[:RADAR_KEEP]


def guestbook_since(last_run: str | None) -> dict:
    """没有邮件通道，那就至少让每 3 天的任务输出里能看到有人留过言。"""
    path = Path(os.environ.get("XOPEN_FEEDBACK_DIR", "/var/lib/xopen-feedback")) / "guestbook.jsonl"
    if not path.exists():
        return {"new": 0, "samples": []}
    try:
        cutoff = int(dt.datetime.fromisoformat(last_run).timestamp()) if last_run else 0
    except ValueError:
        cutoff = 0

    fresh = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if int(entry.get("created_at", 0)) > cutoff:
            fresh.append(entry)
    return {
        "new": len(fresh),
        "samples": [f"{e.get('name', 'Anonymous')}: {(e.get('message') or '')[:60]}" for e in fresh[-5:]],
    }


def health_check_alternatives(root: Path, today: dt.date) -> dict:
    """替代品页的外链同样会烂，用同一套三次容错的规则巡检。"""
    path = root / "data" / "alternatives.json"
    if not path.exists():
        return {"checked": 0, "flagged": [], "recovered": []}

    payload = json.loads(path.read_text(encoding="utf-8"))
    checked, flagged, recovered = 0, [], []
    for item in payload.get("items", []):
        for alt in item.get("alternatives", []):
            checked += 1
            if url_alive(alt["url"]):
                if alt.pop("unavailable", None):
                    recovered.append(alt["name"])
                alt.pop("fail_count", None)
                continue
            alt["fail_count"] = int(alt.get("fail_count", 0)) + 1
            alt["last_failed"] = today.isoformat()
            if alt["fail_count"] >= HEALTH_FAIL_LIMIT and not alt.get("unavailable"):
                alt["unavailable"] = True
                flagged.append(f"{item['proprietary']} → {alt['name']}")

    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"checked": checked, "flagged": flagged, "recovered": recovered}


def refresh_repo_facts(entries: list[dict]) -> int:
    """列表里的许可证 / star / 最近提交来自这里。失败就保留上一次的值，绝不清空。"""
    refreshed = 0
    for entry in entries:
        repo = entry.get("repo")
        if not repo:
            continue
        try:
            data = fetch_json(f"https://api.github.com/repos/{repo}")
        except urllib.error.HTTPError as exc:
            print(f"repo facts failed for {repo}: HTTP {exc.code}", file=sys.stderr)
            if exc.code in (403, 429):  # 限流：这一轮到此为止，3 天后再来
                break
            continue
        except Exception as exc:
            print(f"repo facts failed for {repo}: {exc}", file=sys.stderr)
            continue
        entry["repo"] = data.get("full_name") or repo  # 仓库改名/迁移后跟着走
        entry["stars"] = int(data.get("stargazers_count") or 0)
        spdx = (data.get("license") or {}).get("spdx_id")
        if spdx:
            entry["license"] = spdx
        if data.get("pushed_at"):
            entry["pushed"] = data["pushed_at"][:10]
        refreshed += 1
    return refreshed


def health_check(entries: list[dict], today: dt.date, events: list[dict] | None = None) -> tuple[int, list[str]]:
    """Re-check existing links; hide the ones that keep failing.

    events 收集隐藏 / 恢复事件，写进数据里的 log，公开显示在雷达与日志页。
    """
    hidden: list[str] = []
    events = events if events is not None else []

    def note(kind: str, entry: dict) -> None:
        events.append({"date": today.isoformat(), "type": kind, "id": entry["id"], "name": entry["name"]})

    checked = 0
    for entry in entries:
        url = entry.get("url", "")
        if url.startswith("/"):
            continue
        checked += 1
        if url_alive(url):
            entry.pop("fail_count", None)
            if entry.get("hidden") and entry.get("hidden_reason") == "unreachable":
                entry.pop("hidden", None)
                entry.pop("hidden_reason", None)
                note("restored", entry)
            continue
        entry["fail_count"] = int(entry.get("fail_count", 0)) + 1
        entry["last_failed"] = today.isoformat()
        if entry["fail_count"] >= HEALTH_FAIL_LIMIT and not entry.get("hidden"):
            entry["hidden"] = True
            entry["hidden_reason"] = "unreachable"
            hidden.append(entry["name"])
            note("hidden", entry)
    return checked, hidden


def promote(payload: dict, radar_id: str, brands_dir: Path, today: dt.date, dry_run: bool) -> dict | None:
    """把雷达里的某条人工提升进正式目录。

    自动入库门槛（★800）故意定得很高，所以真正值得收录的中小项目需要这条人工通道，
    否则雷达只会越积越多。zh/ja 说明先用英文占位并打 TODO，等人工补写。
    """
    radar = payload.get("radar", [])
    item = next((entry for entry in radar if entry.get("id") == radar_id), None)
    if item is None:
        print(f"radar item not found: {radar_id}", file=sys.stderr)
        return None

    if any(entry["id"] == radar_id for entry in payload["entries"]):
        print(f"already in the directory: {radar_id}", file=sys.stderr)
        return None

    desc = clean_text(item.get("desc", ""))
    category, chips = category_for(f"{item.get('name', '')} {desc}")
    candidate = Candidate(
        name=item["name"], url=item["url"], description=desc,
        source=item.get("source", "Radar"), category=item.get("category") or category, chips=chips,
    )
    entry = entry_from(candidate, logo_for(candidate, brands_dir, dry_run), today)
    entry["source"] = f"{item.get('source', 'Radar')} (promoted)"
    entry["i18n"]["en"]["desc"] = desc
    entry["i18n"]["zh"]["desc"] = desc
    entry["i18n"]["ja"]["desc"] = desc
    entry["needs_translation"] = True  # 提醒人工补 zh/ja 文案

    if dry_run:
        print(f"would promote {entry['name']} [{entry['category']}] {entry['url']}")
        return entry

    payload["entries"].append(entry)
    payload["radar"] = [other for other in radar if other.get("id") != radar_id]
    return entry


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=os.environ.get("XOPEN_ROOT", "/var/www/html"))
    parser.add_argument("--days", type=int, default=DEFAULT_DAYS)
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-health", action="store_true")
    parser.add_argument("--promote", metavar="RADAR_ID", nargs="+",
                        help="把雷达里的条目提升进目录（跳过抓取，只做这件事）")
    args = parser.parse_args()

    root = Path(args.root)
    data_path = root / "data" / "open-family.json"
    brands_dir = root / "assets" / "brands"
    backup_dir = root / "_open-family-backups"
    if not data_path.exists():
        raise SystemExit(f"missing data file: {data_path}")
    brands_dir.mkdir(parents=True, exist_ok=True)

    today = dt.date.today()
    since = today - dt.timedelta(days=args.days)
    payload = json.loads(data_path.read_text(encoding="utf-8"))
    entries: list[dict] = payload["entries"]
    names = {normalize_name(entry["name"]) for entry in entries}
    urls = {entry["url"].rstrip("/") for entry in entries}

    if args.promote:
        promoted = [entry for entry in
                    (promote(payload, radar_id, brands_dir, today, args.dry_run) for radar_id in args.promote)
                    if entry]
        if promoted and not args.dry_run:
            backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = dt.datetime.now().strftime("%Y%m%d%H%M%S")
            shutil.copy2(data_path, backup_dir / f"open-family.json.{stamp}.bak")
            payload["updated"] = today.isoformat()
            data_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            builder.main_with_args(root=root, data=data_path)
        print(json.dumps({
            "promoted": [entry["name"] for entry in promoted],
            "total_visible": len([e for e in payload["entries"] if not e.get("hidden")]),
            "dry_run": args.dry_run,
        }, ensure_ascii=False, indent=2))
        return 0

    candidates = discover_github(since) + discover_hacker_news(since)
    shortlist = dedupe(candidates, names, urls)
    additions: list[dict] = []
    radar_fresh: list[dict] = []
    for candidate in shortlist:
        if not url_alive(candidate.url):
            print(f"dropped unreachable candidate: {candidate.name} {candidate.url}", file=sys.stderr)
            continue
        if candidate.publishable() and len(additions) < args.limit:
            additions.append(entry_from(candidate, logo_for(candidate, brands_dir, args.dry_run), today))
        else:
            radar_fresh.append(radar_item(candidate, today))

    radar = merge_radar(payload.get("radar", []), radar_fresh, today, urls)

    hidden: list[str] = []
    checked = 0
    alt_health: dict = {"checked": 0, "flagged": [], "recovered": []}
    facts_refreshed = 0
    events: list[dict] = []
    if not args.skip_health:
        checked, hidden = health_check(entries, today, events)
        facts_refreshed = refresh_repo_facts(entries) if not args.dry_run else 0
        alt_health = health_check_alternatives(root, today)

    changed = bool(additions or hidden) or radar != payload.get("radar", [])
    if args.dry_run:
        for entry in additions:
            print(f"+ grid: {entry['name']} [{entry['category']}] {entry['url']}")
        for item in radar:
            print(f"~ radar: {item['name']} ({item['source']}, ★{item['stars']}/▲{item['points']}) {item['url']}")
        for name in hidden:
            print(f"- would hide (unreachable): {name}")
    else:
        if changed:
            backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = dt.datetime.now().strftime("%Y%m%d%H%M%S")
            shutil.copy2(data_path, backup_dir / f"open-family.json.{stamp}.bak")
            entries.extend(additions)
            payload["updated"] = today.isoformat()
        payload["entries"] = entries
        payload["radar"] = radar
        if events:
            payload["log"] = (payload.get("log", []) + events)[-200:]
        payload["checked"] = today.isoformat()
        data_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        builder.main_with_args(root=root, data=data_path)

    guestbook = guestbook_since(payload.get("checked"))
    print(json.dumps({
        "root": str(root),
        "since": since.isoformat(),
        "guestbook_new": guestbook["new"],
        "guestbook_samples": guestbook["samples"],
        "discovered": len(candidates),
        "added": [entry["name"] for entry in additions],
        "radar": [item["name"] for item in radar],
        "health_checked": checked,
        "repo_facts_refreshed": facts_refreshed,
        "hidden": hidden,
        "alternatives_checked": alt_health["checked"],
        "alternatives_flagged": alt_health["flagged"],
        "alternatives_recovered": alt_health["recovered"],
        "total_visible": len([e for e in entries if not e.get("hidden")]),
        "dry_run": args.dry_run,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
