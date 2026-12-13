#!/usr/bin/env python3
"""Merge the server's directory data with local editorial edits.

Both sides own different things and a plain overwrite loses one of them:

  server  — crawler additions, radar, link-health state (hidden / fail_count),
            repo facts (stars / license / pushed)
  local   — editorial fields: names, URLs, logos, repo, categories, i18n copy,
            the by_xopen disclosure flag

So we start from the server copy (it is authoritative for what exists) and
overlay the local editorial fields on top, entry by entry.

Usage: python3 scripts/sync_open_family.py --remote <pulled.json> [--local data/open-family.json]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

EDITORIAL_FIELDS = ("name", "url", "logo", "logo_bg", "repo", "related", "category", "i18n", "by_xopen", "added", "source")
# 仓库事实由线上巡检每 3 天刷新；线上还没有时（刚加 repo 的条目）先用本地抓到的垫上
FACT_FIELDS = ("stars", "license", "pushed")
OPERATIONAL_FIELDS = ("hidden", "hidden_reason", "fail_count", "last_failed")


def merge(remote: dict, local: dict) -> tuple[dict, dict]:
    local_by_id = {entry["id"]: entry for entry in local.get("entries", [])}
    remote_by_id = {entry["id"]: entry for entry in remote.get("entries", [])}
    stats = {"kept_remote": 0, "editorial_applied": 0, "local_only_added": 0}

    merged_entries = []
    for entry in remote.get("entries", []):
        stats["kept_remote"] += 1
        mine = local_by_id.get(entry["id"])
        if mine:
            changed = False
            for field in EDITORIAL_FIELDS:
                if field in mine and mine[field] != entry.get(field):
                    entry[field] = mine[field]
                    changed = True
            if changed:
                stats["editorial_applied"] += 1
            for field in FACT_FIELDS:
                if field not in entry and field in mine:
                    entry[field] = mine[field]
        merged_entries.append(entry)

    for entry in local.get("entries", []):
        if entry["id"] not in remote_by_id:
            merged_entries.append(entry)
            stats["local_only_added"] += 1

    merged = dict(remote)
    merged["entries"] = merged_entries
    # radar 与巡检时间戳始终以线上为准
    merged["radar"] = remote.get("radar", [])
    for key in ("updated", "checked"):
        if key in remote:
            merged[key] = remote[key]
    return merged, stats


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--remote", required=True)
    parser.add_argument("--local", default="data/open-family.json")
    args = parser.parse_args()

    remote_path, local_path = Path(args.remote), Path(args.local)
    remote = json.loads(remote_path.read_text(encoding="utf-8"))
    local = json.loads(local_path.read_text(encoding="utf-8")) if local_path.exists() else {"entries": []}

    merged, stats = merge(remote, local)
    local_path.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"merged: {stats['kept_remote']} from server, "
          f"{stats['editorial_applied']} with local edits re-applied, "
          f"{stats['local_only_added']} local-only added "
          f"(operational fields {', '.join(OPERATIONAL_FIELDS)} kept from server)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
