#!/usr/bin/env python3
"""Render the Open Family observatory (home + open-family.html + radar + project dossiers)
in English, Chinese, and Japanese from data/open-family.json.

Usage:
  python3 scripts/build_open_family.py [--root DIR] [--check]

--check renders without writing and exits non-zero if pages are out of date.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

LOCALES = ("en", "zh", "ja")
HOME_PAGE_FOR = {"en": "index.html", "zh": "zh/index.html", "ja": "ja/index.html"}
PAGE_FOR = {"en": "open-family.html", "zh": "zh/open-family.html", "ja": "ja/open-family.html"}
RADAR_PAGE_FOR = {"en": "radar.html", "zh": "zh/radar.html", "ja": "ja/radar.html"}
LOG_ITEMS = 80
HOME_URL = {"en": "https://xopen.io/", "zh": "https://xopen.io/zh/", "ja": "https://xopen.io/ja/"}
BASE = {"en": "/", "zh": "/zh/", "ja": "/ja/"}
CATEGORY_ORDER = ["ai", "devtools", "infra", "security", "observability", "knowledge"]
NEW_DAYS = 45
ASSET_VERSION = "20261129a"
OG_VERSION = "20261126"
EAGER_IMAGES = 9
RADAR_NAME_MAX = 28
FEED_ITEMS = 20
FEED_TITLE = "xopen · Open Family"
FEED_DESC = "New entries in the xopen Open Family directory, plus raw radar finds. Auto-checked every 3 days."

ARROW = ('<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M7 17L17 7M7 7h10v10" '
         'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')

APERTURE_MARK = (
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<path d="M6 6L18 18M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>'
    '<circle cx="12" cy="12" r="2.6" fill="var(--accent)"/>'
    '</svg>'
)

SEARCH_ICON = (
    '<svg class="atlas-search-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2"/>'
    '<path d="M20 20l-3.5-3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
)

THEME_ICONS = (
    '<svg class="icon-sun" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<circle cx="12" cy="12" r="4" stroke="currentColor" stroke-width="2"/>'
    '<path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
    '<svg class="icon-moon" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)

GRID_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<rect x="3" y="3" width="7" height="7" rx="1.5" stroke="currentColor" stroke-width="2"/>'
    '<rect x="14" y="3" width="7" height="7" rx="1.5" stroke="currentColor" stroke-width="2"/>'
    '<rect x="3" y="14" width="7" height="7" rx="1.5" stroke="currentColor" stroke-width="2"/>'
    '<rect x="14" y="14" width="7" height="7" rx="1.5" stroke="currentColor" stroke-width="2"/></svg>'
)

LIST_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<path d="M4 6h16M4 12h16M4 18h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
)

BOOKMARK_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<path d="M6 4h12v17l-6-4-6 4V4z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>'
)

THEME_BOOT_SCRIPT = (
    '<script>(function(){try{var t=localStorage.getItem("xopen-theme")||"light";'
    'document.documentElement.dataset.theme=t;}catch(e){document.documentElement.dataset.theme="light";}})()</script>'
)

AUTO_SUFFIX = {
    "en": re.compile(r"\s*Auto-discovered from [^.]+\.$"),
    "zh": re.compile(r"（自动收录，来源：[^）]+）$"),
    "ja": re.compile(r"（[^）]+ から自動収録）$"),
}

T = {
    "en": {
        "lang": "en",
        "title": "xopen — curated open-source tools &amp; alternatives",
        "desc": "xopen is a curated map of the open ecosystem — open AI, developer tools, infrastructure, security, observability, and public knowledge projects, organized for discovery.",
        "og_title": "xopen — curated open-source tools &amp; alternatives",
        "og_desc": "A curated map of the open ecosystem: open AI, developer tools, infrastructure, security, observability, and public knowledge.",
        "ld_name": "The Open Family — a curated open-source directory",
        "skip": "Skip to the index", "nav_aria": "Primary",
        "nav": ["Index", "Alternatives", "Radar", "About"], "suggest": "Suggest",
        "cmd_label": "Search", "cmd_aria": "Open command palette", "theme_aria": "Toggle dark or light theme",
        "h1a": "Everything {open}, in one atlas.",
        "lead": "{n} curated open-source projects, alphabetised by what follows Open. Licence, stars, and activity at a glance, re-checked every 3 days.",
        "stat_projects": "{n} projects", "stat_stars": "{stars_total} stars", "stat_checked": "Checked {checked}",
        "orbit_h": "Ecosystem map.", "orbit_p": "Hover any project node to inspect its licence and stars, or click to jump directly to its entry.",
        "orbit_aria": "Interactive map of the Open Family ecosystem. Hover a node for details, click to jump.",
        "bento_pulse": "Flagship &amp; rising",
        "find": "Filter by name, tag, or licence…", "find_label": "Filter the index",
        "reset": "Reset", "saved": "Saved", "save_aria": "Save {name} to shortlist", "saved_empty": "No saved projects yet. Click the bookmark icon on any project to build your shortlist.",
        "view_grid": "Grid", "view_list": "Ledger",
        "all": "All",
        "cats": {"ai": "AI", "devtools": "Devtools", "infra": "Infra", "security": "Security", "observability": "Observability", "knowledge": "Knowledge"},
        "cat_aria": "Category filters", "sort": "Sort", "sorts": {"az": "A–Z", "new": "Newest", "stars": "Stars"},
        "cols": ["Name", "What it is", "Category", "Licence", "Stars", "Last push"],
        "new": "New", "auto": "auto", "by": "by xopen",
        "ok": "Reachable at the last check, {checked}", "warn": "Failed a recent check, retrying",
        "details": "Details for {name}", "visit": "Visit site", "repo": "Repository", "copy": "Copy link", "copied": "Copied",
        "added": "Added", "source": "Source", "curated": "curated by hand", "discovered": "auto-discovered on {src}",
        "empty": "No matching entries yet. Try another word or suggest the missing project.",
        "empty_tpl": "No match for “{q}”. Nothing here fits that yet.", "empty_cta": "Tell us what to add",
        "radar_h": "On the radar.",
        "radar_p": "Found by the crawler on GitHub and Hacker News, not yet in the index. Raw finds, shown as-is — each stays up to 60 days and only moves up once it earns it.",
        "radar_empty": "Nothing new on the radar right now. The crawler runs again within 3 days.",
        "spotted": "spotted on", "found": "found",
        "alt_h": "Or start from what you pay for.",
        "alt_p": "{p} proprietary tools, {a} open replacements. Pick what you already use to see open-source alternatives.",
        "alt_url": "/alternatives/{id}.html",
        "footer": "© 2026 xopen · A curated map of the open ecosystem.",
        "foot": [("Index", "/"), ("Alternatives", "/alternatives.html"), ("Guestbook", "/guestbook.html"), ("Feedback", "/feedback.html"),
                 ("About", "/about.html"), ("Privacy", "/privacy.html"), ("中文", "/zh/"), ("日本語", "/ja/"), ("RSS", "/feed.xml")],
        "r_title": "Radar &amp; log · xopen", "r_desc": "Projects the xopen crawler is watching, and a public log of what was added, hidden and restored.",
        "r_eyebrow": "Radar", "r_h1": "What’s being watched, and what changed.",
        "r_lead": "The crawler looks at GitHub and Hacker News every three days. New finds wait here first; everything that enters or leaves the index is written down below.",
        "log_h": "The log.", "log_p": "Every entry added to the index, and every link that was hidden after failing three checks in a row — or came back.",
        "ev": {"added": "added", "hidden": "hidden", "restored": "restored"}, "radar_more": "Radar and the full log",
        "details_link": "Dossier",
        "p_title": "{name} — {cat} · xopen Open Family", "p_eyebrow": "Open Family", "p_back": "Back to the index",
        "p_labels": {"licence": "Licence", "stars": "Stars", "pushed": "Last push", "cat": "Category", "added": "Added", "source": "Source", "check": "Link check", "repo": "Repository"},
        "p_ok": "reachable {checked}", "p_warn": "failing — retrying",
        "p_replaces_h": "An open alternative to", "p_replaces_p": "Listed in the alternatives section as a replacement for these tools.",
        "p_more_h": "More in {cat}.", "p_more_p": "Other entries in the same category of the index.",
        "p_badge_h": "Link to this page.", "p_badge_p": "If this is your project, you are welcome to use the badge. No permission needed, no strings attached.",
        "copy_code": "Copy", "copied_code": "Copied ✓",
        "ago": {"today": "today", "d": "{n}d", "w": "{n}w", "mo": "{n}mo", "y": "{n}y"},
    },
    "zh": {
        "lang": "zh-CN",
        "title": "xopen — 开源工具与开放替代品的策展目录",
        "desc": "xopen 是一张策展的开放生态地图，涵盖开放 AI、开发者工具、基础设施、安全、可观测性和公共知识项目，为发现而组织。",
        "og_title": "xopen · 开放生态地图",
        "og_desc": "一张策展的开放生态地图：开放 AI、开发者工具、基础设施、安全、可观测性与公共知识。",
        "ld_name": "Open Family — 开放生态策展目录",
        "skip": "跳到索引", "nav_aria": "主导航",
        "nav": ["索引", "开放替代", "雷达", "关于"], "suggest": "提交项目",
        "cmd_label": "搜索", "cmd_aria": "打开全局命令面板", "theme_aria": "切换深色或浅色主题",
        "h1a": "{open} 方案，一图尽览。",
        "lead": "{n} 个策展开源项目，按 Open 之后的字母编目。许可证、Star 与活跃度一目了然，每条链接每 3 天自动巡检。",
        "stat_projects": "{n} 个项目", "stat_stars": "{stars_total} Star", "stat_checked": "巡检于 {checked}",
        "orbit_h": "生态星图。", "orbit_p": "悬停任意节点查看许可证与 Star，点击直接跳转到对应条目。",
        "orbit_aria": "Open Family 生态星图：悬停查看项目详情，点击直达。",
        "bento_pulse": "标杆与新锐",
        "find": "按名称、标签或许可证筛选…", "find_label": "筛选索引",
        "reset": "重置", "saved": "已收藏", "save_aria": "收藏 {name}", "saved_empty": "还没有收藏项目。点击卡片上的书签图标即可建立你的对比清单。",
        "view_grid": "卡片", "view_list": "账本",
        "all": "全部",
        "cats": {"ai": "AI", "devtools": "开发工具", "infra": "基础设施", "security": "安全", "observability": "可观测性", "knowledge": "知识"},
        "cat_aria": "分类筛选", "sort": "排序", "sorts": {"az": "A–Z", "new": "最新", "stars": "Star"},
        "cols": ["名称", "是什么", "分类", "许可证", "Star", "最近提交"],
        "new": "新收录", "auto": "自动", "by": "xopen 自有",
        "ok": "最近一次巡检可达（{checked}）", "warn": "最近巡检失败，重试中",
        "details": "{name} 的详情", "visit": "访问官网", "repo": "代码仓库", "copy": "复制链接", "copied": "已复制",
        "added": "收录于", "source": "来源", "curated": "人工收录", "discovered": "从 {src} 自动收录",
        "empty": "没有匹配的条目。换个词试试，或者推荐这个缺失的项目。",
        "empty_tpl": "没有匹配“{q}”的条目。", "empty_cta": "告诉我们该收录什么",
        "radar_h": "雷达。",
        "radar_p": "爬虫在 GitHub 和 Hacker News 上发现、尚未进入索引的项目。原样展示，每条最多观察 60 天，站得住才会晋升。",
        "radar_empty": "雷达暂时没有新发现，抓取任务会在 3 天内再次运行。",
        "spotted": "来自", "found": "发现于",
        "alt_h": "或者，从你正在付费的工具出发。",
        "alt_p": "{p} 个闭源工具，{a} 个开源替代。点击你正在用的闭源软件，直接查看可自托管的开放替代。",
        "alt_url": "/zh/alternatives.html#{id}",
        "footer": "© 2026 xopen · 一张策展的开放生态地图。",
        "foot": [("索引", "/zh/"), ("开放替代", "/zh/alternatives.html"), ("留言板", "/zh/guestbook.html"), ("反馈", "/zh/feedback.html"),
                 ("关于", "/zh/about.html"), ("隐私", "/zh/privacy.html"), ("English", "/"), ("日本語", "/ja/"), ("RSS", "/feed.xml")],
        "r_title": "雷达与日志 · xopen 中文", "r_desc": "xopen 爬虫正在观察的项目，以及一份公开的收录、隐藏、恢复记录。",
        "r_eyebrow": "雷达", "r_h1": "正在观察什么，发生了什么变化。",
        "r_lead": "爬虫每 3 天查看一次 GitHub 和 Hacker News。新发现先放在这里；每一次收录、隐藏和恢复，都记在下面。",
        "log_h": "日志。", "log_p": "每一条进入索引的项目，以及连续 3 次巡检失败被隐藏、或之后恢复的链接。",
        "ev": {"added": "收录", "hidden": "隐藏", "restored": "恢复"}, "radar_more": "雷达与完整日志",
        "details_link": "档案页",
        "p_title": "{name} — {cat} · xopen Open Family", "p_eyebrow": "Open Family", "p_back": "返回索引",
        "p_labels": {"licence": "许可证", "stars": "Star", "pushed": "最近提交", "cat": "分类", "added": "收录于", "source": "来源", "check": "链接巡检", "repo": "代码仓库"},
        "p_ok": "{checked} 可达", "p_warn": "失败，重试中",
        "p_replaces_h": "可以替代", "p_replaces_p": "在「开放替代」里，它被列为这些工具的开源替代。",
        "p_more_h": "{cat}里的其他项目。", "p_more_p": "索引中同一分类的其他条目。",
        "p_badge_h": "链接到这一页。", "p_badge_p": "如果这是你的项目，欢迎使用这个徽章。无需申请，没有附加条件。",
        "copy_code": "复制", "copied_code": "已复制 ✓",
        "ago": {"today": "今天", "d": "{n} 天", "w": "{n} 周", "mo": "{n} 个月", "y": "{n} 年"},
    },
    "ja": {
        "lang": "ja-JP",
        "title": "xopen — open-source ツールと代替のキュレーション",
        "desc": "xopen は、オープンな AI・開発者ツール・インフラ・セキュリティ・可観測性・公共知識プロジェクトを、発見のために整理したキュレーション地図です。",
        "og_title": "xopen · オープンエコシステムの地図",
        "og_desc": "オープンな AI・開発者ツール・インフラ・セキュリティ・可観測性・公共知識のキュレーション地図。",
        "ld_name": "Open Family — キュレーテッド open-source ディレクトリ",
        "skip": "索引へスキップ", "nav_aria": "メインナビゲーション",
        "nav": ["索引", "代替候補", "レーダー", "このサイト"], "suggest": "提案する",
        "cmd_label": "検索", "cmd_aria": "コマンドパレットを開く", "theme_aria": "テーマ切り替え",
        "h1a": "{open} な世界を、ひとつの地図に。",
        "lead": "{n} 件のオープンプロジェクトを Open に続く文字順に整理。ライセンスと開発活発度をひと目で把握でき、リンクは 3 日ごとに自動巡回します。",
        "stat_projects": "{n} 件収録", "stat_stars": "{stars_total} Star", "stat_checked": "確認日 {checked}",
        "orbit_h": "エコシステム軌道図。", "orbit_p": "ノードにカーソルを合わせて詳細を確認、クリックで該当エントリへ移動します。",
        "orbit_aria": "Open Family エコシステム軌道マップ。ホバーで詳細、クリックで移動。",
        "bento_pulse": "注目・新着",
        "find": "名前・タグ・ライセンスで絞り込む…", "find_label": "索引を絞り込む",
        "reset": "リセット", "saved": "保存済み", "save_aria": "{name} を保存", "saved_empty": "保存済みのプロジェクトはまだありません。ブックマークボタンからリストを作成できます。",
        "view_grid": "カード", "view_list": "台帳",
        "all": "すべて",
        "cats": {"ai": "AI", "devtools": "Devtools", "infra": "Infra", "security": "Security", "observability": "Observability", "knowledge": "Knowledge"},
        "cat_aria": "カテゴリで絞り込む", "sort": "並び順", "sorts": {"az": "A–Z", "new": "新着", "stars": "Star"},
        "cols": ["名前", "概要", "カテゴリ", "ライセンス", "Star", "最終更新"],
        "new": "New", "auto": "自動", "by": "by xopen",
        "ok": "前回のチェックで到達可能（{checked}）", "warn": "直近のチェックに失敗。再試行中",
        "details": "{name} の詳細", "visit": "公式サイト", "repo": "リポジトリ", "copy": "リンクをコピー", "copied": "コピーしました",
        "added": "収録日", "source": "出典", "curated": "手動で収録", "discovered": "{src} から自動収録",
        "empty": "一致する項目がありません。別の語で試すか、不足しているプロジェクトを教えてください。",
        "empty_tpl": "「{q}」に一致する項目はありません。", "empty_cta": "収録してほしいものを教える",
        "radar_h": "レーダー。",
        "radar_p": "クローラーが GitHub と Hacker News で見つけた、まだ索引に入っていないプロジェクト。そのまま掲載し、最長 60 日間ようすを見ます。",
        "radar_empty": "レーダーに新しい発見はありません。クローラーは 3 日以内に再実行されます。",
        "spotted": "出典", "found": "発見",
        "alt_h": "あるいは、いま有料で使っているツールから。",
        "alt_p": "クローズドなツール {p} 件に、オープンな代替 {a} 件。気になるツールをクリックして代替候補を確認できます。",
        "alt_url": "/ja/alternatives.html#{id}",
        "footer": "© 2026 xopen · キュレーションされたオープンエコシステムの地図。",
        "foot": [("索引", "/ja/"), ("代替候補", "/ja/alternatives.html"), ("ゲストブック", "/ja/guestbook.html"), ("フィードバック", "/ja/feedback.html"),
                 ("このサイト", "/ja/about.html"), ("プライバシー", "/ja/privacy.html"), ("English", "/"), ("中文", "/zh/"), ("RSS", "/feed.xml")],
        "r_title": "レーダーとログ · xopen", "r_desc": "xopen のクローラーが見ているプロジェクトと、収録・非表示・復帰の公開ログ。",
        "r_eyebrow": "レーダー", "r_h1": "いま見ているもの、変わったこと。",
        "r_lead": "クローラーは 3 日ごとに GitHub と Hacker News を確認します。新しい発見はまずここに置き、収録・非表示・復帰はすべて下に記録します。",
        "log_h": "ログ。", "log_p": "索引に加わった項目と、3 回連続でチェックに失敗して非表示になった、または復帰したリンクの記録。",
        "ev": {"added": "収録", "hidden": "非表示", "restored": "復帰"}, "radar_more": "レーダーとログの全体",
        "details_link": "詳細",
        "p_title": "{name} — {cat} · xopen Open Family", "p_eyebrow": "Open Family", "p_back": "索引に戻る",
        "p_labels": {"licence": "ライセンス", "stars": "Star", "pushed": "最終更新", "cat": "カテゴリ", "added": "収録日", "source": "出典", "check": "リンクチェック", "repo": "リポジトリ"},
        "p_ok": "{checked} 到達可能", "p_warn": "失敗。再試行中",
        "p_replaces_h": "次のツールの代替として", "p_replaces_p": "「代替候補」で、これらのツールのオープンな代替として掲載しています。",
        "p_more_h": "{cat} のほかの項目。", "p_more_p": "索引で同じカテゴリにあるプロジェクト。",
        "p_badge_h": "このページにリンクする。", "p_badge_p": "ご自身のプロジェクトであれば、このバッジを自由にお使いください。許可は不要です。",
        "copy_code": "コピー", "copied_code": "コピー済み ✓",
        "ago": {"today": "今日", "d": "{n} 日", "w": "{n} 週", "mo": "{n} か月", "y": "{n} 年"},
    },
}


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def localized(entry: dict, locale: str) -> dict:
    i18n = entry.get("i18n", {})
    return i18n.get(locale) or i18n.get("en") or {"desc": "", "chips": []}


def is_new(entry: dict, today: dt.date) -> bool:
    try:
        added = dt.date.fromisoformat(entry.get("added", ""))
    except ValueError:
        return False
    return (today - added).days <= NEW_DAYS


def split_name(name: str) -> tuple[str, str, str]:
    match = re.search(r"open", name, re.I)
    if not match:
        return name, "", ""
    return name[: match.start()], match.group(0), name[match.end():]


def name_html(name: str) -> str:
    pre, word, rest = split_name(name)
    if not word:
        return f'<span class="o"><b>{esc(name)}</b></span>'
    return f'<span class="o">{esc(pre)}<i>{esc(word)}</i><b>{esc(rest)}</b></span>'


def suffix_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", split_name(name)[2].lower()) or re.sub(r"[^a-z0-9]", "", name.lower()) or "z"


def sorted_entries(entries: list[dict]) -> list[dict]:
    return sorted(entries, key=lambda entry: suffix_key(entry["name"]))


def short_name(value: str) -> str:
    value = value.strip()
    if len(value) <= RADAR_NAME_MAX:
        return value
    return value[:RADAR_NAME_MAX].rstrip(" -–—:·,") + "…"


def stars_fmt(count: int | None) -> str:
    if not count:
        return "—"
    return f"{count / 1000:.1f}k".replace(".0k", "k") if count >= 1000 else str(count)


def stars_total_fmt(entries: list[dict]) -> str:
    total = sum(int(e.get("stars") or 0) for e in entries)
    if total >= 1_000_000:
        return f"{total / 1_000_000:.1f}M+".replace(".0M+", "M+")
    if total >= 1000:
        return f"{total // 1000}k+"
    return str(total)


def licence_fmt(spdx: str | None) -> str:
    if not spdx:
        return "—"
    return "Custom" if spdx == "NOASSERTION" else spdx


def ago(date: str, ref: dt.date, labels: dict) -> str:
    try:
        days = (ref - dt.date.fromisoformat(date or "")).days
    except ValueError:
        return "—"
    if days <= 0:
        return labels["today"]
    if days < 14:
        return labels["d"].format(n=days)
    if days < 60:
        return labels["w"].format(n=days // 7)
    if days < 365:
        return labels["mo"].format(n=days // 30)
    return labels["y"].format(n=days // 365)


def related_link(entry: dict, locale: str, attrs: str) -> str:
    related = entry.get("related")
    if not related:
        return ""
    label = related.get("label", {})
    return f'<a{attrs} href="{esc(related["url"])}">{esc(label.get(locale) or label.get("en", related["url"]))}</a>'


def row_html(entry: dict, locale: str, today: dt.date, checked: dt.date, first: bool, eager: bool) -> str:
    t = T[locale]
    base = BASE[locale]
    text = localized(entry, locale)
    desc = AUTO_SUFFIX[locale].sub("", text.get("desc", ""))
    chips = text.get("chips", [])[:3]
    cat_key = entry["category"]
    cat = t["cats"].get(cat_key, cat_key)
    lic = licence_fmt(entry.get("license"))
    stars = stars_fmt(entry.get("stars"))
    act = ago(entry.get("pushed", ""), checked, t["ago"])
    nil = lambda value: " nil" if value == "—" else ""  # noqa: E731

    tags = ""
    if is_new(entry, today):
        tags += f'<span class="t t-new">{esc(t["new"])}</span>'
    if entry.get("auto"):
        tags += f'<span class="t">{esc(t["auto"])}</span>'
    if entry.get("by_xopen"):
        tags += f'<span class="t">{esc(t["by"])}</span>'

    url = entry["url"]
    attrs = "" if url.startswith("/") else ' target="_blank" rel="noopener"'
    warn = int(entry.get("fail_count", 0)) > 0
    status = (t["warn"] if warn else t["ok"]).format(checked=checked.isoformat())
    origin = t["discovered"].format(src=entry.get("source", "GitHub")) if entry.get("auto") else t["curated"]
    facts = [f'{t["added"]} {entry.get("added", "—")}', f'{t["source"]}: {origin}']
    actions = f'<a href="{base}p/{esc(entry["id"])}.html">{esc(t["details_link"])}</a>'
    actions += f'<a href="{esc(url)}"{attrs}>{esc(t["visit"])} ↗</a>'
    if entry.get("repo"):
        facts.append(entry["repo"])
        actions += f'<a href="https://github.com/{esc(entry["repo"])}" target="_blank" rel="noopener">{esc(t["repo"])} ↗</a>'
    actions += related_link(entry, locale, "")
    actions += f'<button type="button" data-copy="{esc(entry["id"])}" data-done="{esc(t["copied"])}">{esc(t["copy"])}</button>'
    img_class = ' class="on-dark"' if entry.get("logo_bg") == "dark" else ""
    eid = esc(entry["id"])
    tag_buttons = "".join(
        f'<button type="button" class="tag-btn" data-tag="{esc(c)}">#{esc(c)}</button>' for c in chips
    )
    return (
        f'        <li class="row{" first" if first else ""}" data-row id="{eid}" data-category="{esc(cat_key)}" '
        f'data-key="{esc(suffix_key(entry["name"]))}" data-added="{esc(entry.get("added", ""))}" data-stars="{int(entry.get("stars") or 0)}">\n'
        f'          <span class="idx" data-l="{esc(suffix_key(entry["name"])[0].upper())}" aria-hidden="true"></span>\n'
        f'          <h3 class="name"><img{img_class} src="{esc(entry.get("logo", ""))}" alt="" width="24" height="24" '
        f'loading="{"eager" if eager else "lazy"}"><a href="{esc(url)}"{attrs}>{name_html(entry["name"])}</a>{tags}</h3>\n'
        f'          <p class="desc">{esc(desc)}</p>\n'
        f'          <div class="meta"><span class="cat"><span class="cat-dot" data-cat="{esc(cat_key)}" aria-hidden="true"></span>{esc(cat)}</span>'
        f'<span class="lic{nil(lic)}">{esc(lic)}</span>'
        f'<span class="stars{nil(stars)}">{stars}</span><span class="act{nil(act)}">{esc(act)}</span></div>\n'
        f'          <div class="card-foot"><div class="card-tags">{tag_buttons}</div>'
        f'<a class="card-dossier" href="{base}p/{eid}.html">{esc(t["details_link"])} →</a></div>\n'
        f'          <span class="dot{" warn" if warn else ""}" title="{esc(status)}"></span>\n'
        f'          <button class="save-btn" type="button" data-save="{eid}" aria-pressed="false" '
        f'aria-label="{esc(t["save_aria"].format(name=entry["name"]))}">{BOOKMARK_ICON}</button>\n'
        f'          <button class="tog" type="button" aria-expanded="false" aria-controls="m-{eid}" '
        f'aria-label="{esc(t["details"].format(name=entry["name"]))}">+</button>\n'
        f'          <div class="more" id="m-{eid}" hidden><p class="tags">{"".join(f"<span>#{esc(c)}</span>" for c in chips)}</p>'
        f'<p>{esc(" · ".join(facts))}</p><p class="acts">{actions}</p></div>\n'
        f'        </li>'
    )


def radar_html(item: dict, locale: str) -> str:
    t = T[locale]
    stat = ""
    if item.get("stars"):
        stat = f" · ★ {stars_fmt(item['stars'])}"
    elif item.get("points"):
        stat = f" · ▲ {item['points']}"
    meta = f"{t['spotted']} {item.get('source', '')}{stat} · {t['found']} {item.get('found', '')}"
    return (
        f'        <li id="radar-{esc(item.get("id", ""))}"><h3><a href="{esc(item["url"])}" target="_blank" rel="noopener nofollow">'
        f'{name_html(short_name(item["name"]))}</a></h3>\n'
        f'          <p>{esc(item.get("desc", ""))}</p>\n'
        f'          <p class="rmeta">{esc(meta)}</p></li>'
    )


def ld_json(entries: list[dict], locale: str, updated: str) -> str:
    home = HOME_URL[locale]
    payload = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "xopen",
            "url": "https://xopen.io/",
            "description": T["en"]["og_desc"],
            "potentialAction": {
                "@type": "SearchAction",
                "target": "https://xopen.io/?q={search_term_string}",
                "query-input": "required name=search_term_string",
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": T[locale]["ld_name"],
            "url": home,
            "dateModified": updated,
            "isPartOf": {"@type": "WebSite", "name": "xopen", "url": "https://xopen.io/"},
            "mainEntity": {
                "@type": "ItemList",
                "numberOfItems": len(entries),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": index + 1,
                        "url": entry["url"] if entry["url"].startswith("http") else f"https://xopen.io{entry['url']}",
                        "name": entry["name"],
                        "description": localized(entry, locale).get("desc", ""),
                    }
                    for index, entry in enumerate(entries)
                ],
            },
        },
    ]
    return json.dumps(payload, ensure_ascii=False, indent=2).replace("</", "<\\/")


def page_top(locale: str, *, title: str, desc: str, og_title: str, og_desc: str, path: str, ld: str,
             current_nav: int | None = 0) -> str:
    t = T[locale]
    base = BASE[locale]
    url = f"https://xopen.io{base}{path}"
    nav_hrefs = [base, f"{base}alternatives.html", f"{base}radar.html", f"{base}about.html"]
    nav = "\n".join(
        f'        <a href="{href}"{" aria-current=\"page\"" if index == current_nav else ""}>{esc(label)}</a>'
        for index, (label, href) in enumerate(zip(t["nav"], nav_hrefs)))
    langs = "".join(
        f'<a href="{BASE[code]}{path}"{" aria-current=\"true\"" if code == locale else ""}>{label}</a>'
        for code, label in (("en", "EN"), ("zh", "中文"), ("ja", "日本語")))
    return f"""<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  {THEME_BOOT_SCRIPT}
  <title>{title}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="theme-color" content="#f6f7f9">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{og_title}">
  <meta property="og:description" content="{esc(og_desc)}">
  <meta property="og:image" content="https://xopen.io/assets/og-default.png?v={OG_VERSION}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:image" content="https://xopen.io/assets/og-default.png?v={OG_VERSION}">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="en" href="https://xopen.io/{path}">
  <link rel="alternate" hreflang="zh-CN" href="https://xopen.io/zh/{path}">
  <link rel="alternate" hreflang="ja-JP" href="https://xopen.io/ja/{path}">
  <link rel="alternate" hreflang="x-default" href="https://xopen.io/{path}">
  <link rel="icon" type="image/png" href="/assets/favicon-logo.png?v=20260511a">
  <link rel="apple-touch-icon" href="/assets/xopen-logo-192.png?v=20260511a">
  <link rel="manifest" href="/manifest.json">
  <link rel="alternate" type="application/rss+xml" title="xopen · Open Family" href="/feed.xml">
  <link rel="alternate" type="application/feed+json" title="xopen · Open Family" href="/feed.json">
  <link rel="preload" href="/assets/fonts/newsreader-latin-roman.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/newsreader-latin-italic.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/xopen-ledger.css?v={ASSET_VERSION}">
  <script src="/assets/xopen-site.js?v={ASSET_VERSION}" defer></script>
  <script type="application/ld+json">
{ld}
  </script>
</head>
<body>
  <a class="skip-link" href="#main">{esc(t["skip"])}</a>
  <header class="nav">
    <div class="nav-inner">
      <a class="nav-brand" href="{base}" aria-label="xopen">
        <span class="brand-mark" aria-hidden="true">{APERTURE_MARK}</span>
        <span class="nav-brand-text"><b>x</b><span class="word">open</span><span class="tld">.io</span></span>
      </a>
      <nav class="nav-links" aria-label="{esc(t["nav_aria"])}">
{nav}
      </nav>
      <div class="nav-side">
        <button type="button" class="nav-cmd" data-cmd-open aria-label="{esc(t["cmd_aria"])}">
          {SEARCH_ICON.replace('class="atlas-search-icon" ', '')}
          <span class="nav-cmd-label">{esc(t["cmd_label"])}</span>
          <kbd>⌘K</kbd>
        </button>
        <span class="nav-lang">{langs}</span>
        <button type="button" class="theme-toggle" data-theme-toggle aria-label="{esc(t["theme_aria"])}" aria-pressed="false">
          {THEME_ICONS}
        </button>
        <a class="nav-cta" href="{base}feedback.html">{esc(t["suggest"])}{ARROW}</a>
      </div>
    </div>
  </header>

"""


def page_bottom(locale: str) -> str:
    t = T[locale]
    foot = "".join(f'<a href="{href}">{esc(label)}</a>' for label, href in t["foot"])
    return f"""  <footer class="site-footer">
    <div class="footer-row">
      <span>{esc(t["footer"])}</span>
      <div class="footer-links">{foot}</div>
    </div>
  </footer>
</body>
</html>
"""


def render_index(entries: list[dict], radar: list[dict], alts: list[dict], locale: str,
                 updated: str, checked: str, today: dt.date) -> str:
    t = T[locale]
    base = BASE[locale]
    try:
        checked_day = dt.date.fromisoformat(checked)
    except ValueError:
        checked_day = today
    total_alts = sum(len(item["alternatives"]) for item in alts)
    fmt = {
        "n": len(entries),
        "r": len(radar),
        "a": total_alts,
        "p": len(alts),
        "stars_total": stars_total_fmt(entries),
        "checked": checked_day.isoformat(),
    }

    rows, letter = [], ""
    for index, entry in enumerate(entries):
        current = suffix_key(entry["name"])[0].upper()
        rows.append(row_html(entry, locale, today, checked_day, current != letter, index < EAGER_IMAGES))
        letter = current

    counts = {cat: sum(1 for entry in entries if entry["category"] == cat) for cat in CATEGORY_ORDER}
    tabs = (
        f'<button type="button" data-filter="all" aria-pressed="true">{esc(t["all"])}<sup>{len(entries)}</sup></button>'
        + "".join(
            f'<button type="button" data-filter="{cat}" aria-pressed="false"><span class="cat-dot" data-cat="{cat}" aria-hidden="true"></span>{esc(t["cats"][cat])}<sup>{counts[cat]}</sup></button>'
            for cat in CATEGORY_ORDER
        )
        + f'<button type="button" data-filter="saved" aria-pressed="false">{BOOKMARK_ICON}{esc(t["saved"])}<sup data-saved-count>0</sup></button>'
    )
    sorts = "".join(
        f'<button type="button" data-sort="{key}" aria-pressed="{"true" if key == "az" else "false"}">{esc(label)}</button>'
        for key, label in t["sorts"].items())

    legend_html = "".join(
        f'<span><span class="cat-dot" data-cat="{cat}" aria-hidden="true"></span>{esc(t["cats"][cat])}</span>'
        for cat in CATEGORY_ORDER
    )

    spectrum_segs = "".join(
        f'<button type="button" class="spectrum-seg" data-cat="{cat}" data-filter-jump="{cat}" '
        f'style="flex:{max(1, counts[cat])}" title="{esc(t["cats"][cat])}: {counts[cat]}" '
        f'aria-label="{esc(t["cats"][cat])}: {counts[cat]}"></button>'
        for cat in CATEGORY_ORDER
    )

    top_stars = sorted(entries, key=lambda e: int(e.get("stars") or 0), reverse=True)[:4]
    newest = [e for e in sorted(entries, key=lambda e: e.get("added", ""), reverse=True) if e["id"] not in {x["id"] for x in top_stars}][:2]
    pulse_rows = ""
    for e in top_stars + newest:
        meta_txt = esc(t["new"]) if is_new(e, today) else f'★ {stars_fmt(e.get("stars"))}'
        pulse_rows += (
            f'<a class="pulse-row" href="#{esc(e["id"])}">'
            f'<span class="pulse-row-left"><span class="cat-dot" data-cat="{esc(e["category"])}" aria-hidden="true"></span>{esc(e["name"])}</span>'
            f'<span class="pulse-row-meta">{meta_txt}</span></a>'
        )

    cols = "".join(f'<span class="c{i}">{esc(c)}</span>' for i, c in enumerate(t["cols"]))
    if radar:
        radar_body = "\n".join(radar_html(item, locale) for item in radar)
    else:
        radar_body = f'        <li class="empty-note">{esc(t["radar_empty"])}</li>'

    alt_chips = "".join(
        f'<a class="swap-chip" href="{esc(t["alt_url"].format(id=item["id"]))}">'
        f'<span>{esc(item["proprietary"])}</span><sup>{len(item["alternatives"])}</sup></a>'
        for item in alts
    )
    alt_p = t["alt_p"].format(**fmt)
    open_word = '<span class="o"><i>Open</i></span>'

    return page_top(locale, title=t["title"], desc=t["desc"], og_title=t["og_title"], og_desc=t["og_desc"],
                    path="", ld=ld_json(entries, locale, updated)) + f"""  <main id="main" class="wrap">
    <section class="masthead">
      <div>
        <h1>{t["h1a"].format(open=open_word)}</h1>
        <p class="masthead-lead">{esc(t["lead"].format(**fmt))}</p>
      </div>
      <div class="masthead-meta">
        <div class="masthead-stats">
          <span><b>{esc(t["stat_projects"].format(**fmt))}</b></span>
          <span>{esc(t["stat_stars"].format(**fmt))}</span>
        </div>
        <span class="masthead-checked">{esc(t["stat_checked"].format(**fmt))}</span>
      </div>
    </section>

    <div class="spectrum-strip" aria-label="Domain distribution">
      <div class="spectrum-bar">{spectrum_segs}</div>
    </div>

    <section id="index" aria-label="{esc(t["find_label"])}">
      <div class="atlas-bar">
        {SEARCH_ICON}
        <div class="find">
          <label class="sr-only" for="q">{esc(t["find_label"])}</label>
          <input id="q" data-directory-search type="search" placeholder="{esc(t["find"])}" autocomplete="off" spellcheck="false">
          <button type="button" class="reset-btn" data-filter-reset>{esc(t["reset"])}</button>
          <span class="count" aria-live="polite"><b data-shown>{len(entries)}</b> / {len(entries)}</span>
          <kbd class="key-slash" aria-hidden="true">/</kbd>
        </div>
        <div class="view-switch" role="group" aria-label="Layout view">
          <button type="button" data-view-btn="grid" aria-pressed="true">{GRID_ICON}<span>{esc(t["view_grid"])}</span></button>
          <button type="button" data-view-btn="list" aria-pressed="false">{LIST_ICON}<span>{esc(t["view_list"])}</span></button>
        </div>
      </div>
      <div class="controls">
        <div class="tabs" role="toolbar" aria-label="{esc(t["cat_aria"])}">{tabs}</div>
        <div class="sorts" role="group" aria-label="{esc(t["sort"])}"><span>{esc(t["sort"])}</span>{sorts}</div>
      </div>
      <div class="lhead" aria-hidden="true"><span></span>{cols}<span></span><span></span><span></span></div>
      <ol class="ledger" data-ledger data-view="grid" data-sort="az">
{chr(10).join(rows)}
      </ol>
      <p class="none" data-empty data-empty-template="{esc(t["empty_tpl"])}" data-empty-cta="{esc(t["empty_cta"])}" data-saved-empty="{esc(t["saved_empty"])}" data-feedback-url="{base}feedback.html">{esc(t["empty"])}</p>
    </section>

    <section class="atlas-map-band" aria-label="{esc(t["orbit_aria"])}">
      <div class="atlas-map-grid">
        <div class="orbital-stage">
          <div class="orbital-canvas-wrap">
            <canvas data-constellation aria-label="{esc(t["orbit_aria"])}"></canvas>
            <div class="orbital-hud" data-orbital-hud aria-live="polite">
              <div class="orbital-hud-title" data-hud-title></div>
              <div class="orbital-hud-meta" data-hud-meta></div>
            </div>
          </div>
          <div class="orbital-legend">{legend_html}</div>
        </div>
        <div class="atlas-highlights">
          <h2>{esc(t["orbit_h"])}</h2>
          <p>{esc(t["orbit_p"])}</p>
          <div class="pulse-list">{pulse_rows}</div>
        </div>
      </div>
    </section>

    <section class="radar" id="radar">
      <div class="shead"><h2>{esc(t["radar_h"])}</h2><p>{esc(t["radar_p"])}</p></div>
      <ol>
{radar_body}
      </ol>
      <p class="directory-meta"><a class="card-link" href="{base}radar.html">{esc(t["radar_more"])}</a></p>
    </section>

    <section class="alts">
      <div class="shead"><h2>{esc(t["alt_h"])}</h2><p>{esc(alt_p)}</p></div>
      <div class="run-chips">{alt_chips}</div>
    </section>
  </main>

""" + page_bottom(locale)


def project_ld(entry: dict, locale: str, desc: str) -> str:
    url = f"https://xopen.io{BASE[locale]}p/{entry['id']}.html"
    about = {"@type": "SoftwareApplication" if entry.get("repo") else "Thing", "name": entry["name"], "description": desc,
             "url": entry["url"] if entry["url"].startswith("http") else f"https://xopen.io{entry['url']}"}
    if entry.get("repo"):
        about["codeRepository"] = f"https://github.com/{entry['repo']}"
    if entry.get("license") and entry["license"] != "NOASSERTION":
        about["license"] = f"https://spdx.org/licenses/{entry['license']}.html"
    payload = [
        {"@context": "https://schema.org", "@type": "WebPage", "name": entry["name"], "url": url, "description": desc,
         "isPartOf": {"@type": "WebSite", "name": "xopen", "url": "https://xopen.io/"}, "about": about},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "xopen", "item": HOME_URL[locale]},
            {"@type": "ListItem", "position": 2, "name": entry["name"], "item": url}]},
    ]
    return json.dumps(payload, ensure_ascii=False, indent=2).replace("</", "<\\/")


def render_project(entry: dict, entries: list[dict], alts: list[dict], locale: str, checked: str, today: dt.date) -> str:
    t = T[locale]
    base = BASE[locale]
    labels = t["p_labels"]
    text = localized(entry, locale)
    desc = AUTO_SUFFIX[locale].sub("", text.get("desc", ""))
    cat = t["cats"].get(entry["category"], entry["category"])
    try:
        checked_day = dt.date.fromisoformat(checked)
    except ValueError:
        checked_day = today
    url = entry["url"]
    attrs = "" if url.startswith("/") else ' target="_blank" rel="noopener"'
    warn = int(entry.get("fail_count", 0)) > 0
    origin = t["discovered"].format(src=entry.get("source", "GitHub")) if entry.get("auto") else t["curated"]

    facts = [(labels["cat"], esc(cat))]
    if entry.get("license"):
        facts.append((labels["licence"], esc(licence_fmt(entry["license"]))))
    if entry.get("stars"):
        facts.append((labels["stars"], f'{int(entry["stars"]):,}'))
    if entry.get("pushed"):
        facts.append((labels["pushed"], esc(entry["pushed"])))
    facts.append((labels["added"], esc(entry.get("added", "—"))))
    facts.append((labels["source"], esc(origin)))
    facts.append((labels["check"], esc((t["p_warn"] if warn else t["p_ok"]).format(checked=checked_day.isoformat()))))
    facts_html = "".join(f'<div><dt>{esc(k)}</dt><span class="ldr"></span><dd>{v}</dd></div>' for k, v in facts)

    tags = ""
    if is_new(entry, today):
        tags += f'<span class="t t-new">{esc(t["new"])}</span>'
    if entry.get("auto"):
        tags += f'<span class="t">{esc(t["auto"])}</span>'
    if entry.get("by_xopen"):
        tags += f'<span class="t">{esc(t["by"])}</span>'
    chips = "".join(f"<span>#{esc(c)}</span>" for c in text.get("chips", [])[:3])
    actions = f'<a class="button" href="{esc(url)}"{attrs}>{esc(t["visit"])}{ARROW}</a>'
    if entry.get("repo"):
        actions += (f'<a class="ghost" href="https://github.com/{esc(entry["repo"])}" target="_blank" rel="noopener">'
                    f'{esc(entry["repo"])} ↗</a>')
    actions += related_link(entry, locale, ' class="ghost"')
    actions += f'<a class="ghost" href="{base}#{esc(entry["id"])}">{esc(t["p_back"])}</a>'
    img_class = ' class="on-dark"' if entry.get("logo_bg") == "dark" else ""

    sections = ""
    replaces = [item for item in alts if any(alt.get("family") == entry["id"] for alt in item.get("alternatives", []))]
    if replaces:
        chips_rep = "".join(
            f'<a class="swap-chip" href="{esc(t["alt_url"].format(id=item["id"]))}">{esc(item["proprietary"])}</a>'
            for item in replaces
        )
        sections += (f'    <section class="band">\n      <div class="shead"><h2>{esc(t["p_replaces_h"])}</h2>'
                     f'<p>{esc(t["p_replaces_p"])}</p></div>\n      <div class="run-chips">{chips_rep}</div>\n    </section>\n\n')
    siblings = [other for other in entries if other["category"] == entry["category"] and other["id"] != entry["id"]]
    if siblings:
        cards = "".join(
            f'<a class="more-card" href="{base}p/{esc(other["id"])}.html">'
            f'<img{" class=\"on-dark\"" if other.get("logo_bg") == "dark" else ""} src="{esc(other.get("logo", ""))}" alt="" width="28" height="28" loading="lazy">'
            f'<span class="mc-name">{name_html(other["name"])}</span>'
            f'<span class="mc-star">{"★ " + stars_fmt(other.get("stars")) if other.get("stars") else ""}</span></a>'
            for other in siblings
        )
        sections += (f'    <section class="band">\n      <div class="shead"><h2>{esc(t["p_more_h"].format(cat=cat))}</h2>'
                     f'<p>{esc(t["p_more_p"])}</p></div>\n      <div class="more-grid">{cards}</div>\n    </section>\n\n')
    page_url = f"https://xopen.io{base}p/{entry['id']}.html"
    badge = f"[![Featured on xopen](https://xopen.io/assets/featured-on-xopen.svg)]({page_url})"
    sections += (f'    <section class="band">\n      <div class="shead"><h2>{esc(t["p_badge_h"])}</h2><p>{esc(t["p_badge_p"])}</p></div>\n'
                 f'      <p class="badge-preview"><img src="/assets/featured-on-xopen.svg?v={OG_VERSION}" alt="Featured on xopen" width="186" height="28"></p>\n'
                 f'      <div class="badge-code-wrap"><pre class="badge-code"><code>{esc(badge)}</code></pre>'
                 f'<button type="button" class="copy-code-btn" data-copy-code data-done="{esc(t["copied_code"])}">{esc(t["copy_code"])}</button></div>\n    </section>\n')

    title = esc(t["p_title"].format(name=entry["name"], cat=cat))
    return page_top(locale, title=title, desc=desc, og_title=title, og_desc=desc, path=f"p/{entry['id']}.html",
                    ld=project_ld(entry, locale, desc), current_nav=None) + f"""  <main id="main" class="wrap">
    <section class="mast proj">
      <div>
        <p class="proj-crumb"><span class="cat-dot" data-cat="{esc(entry["category"])}" aria-hidden="true"></span><a href="{base}">{esc(t["p_eyebrow"])}</a> / {esc(cat)}</p>
        <h1><img{img_class} src="{esc(entry.get("logo", ""))}" alt="" width="60" height="60">{name_html(entry["name"])}{tags}</h1>
        <p class="lead">{esc(desc)}</p>
        <div class="proj-tags">{chips}</div>
        <div class="action-row">{actions}</div>
      </div>
      <dl class="facts">{facts_html}</dl>
    </section>

{sections}  </main>

""" + page_bottom(locale)


def log_events(all_entries: list[dict], log: list[dict]) -> list[dict]:
    events = [{"date": e.get("added", ""), "type": "added", "id": e["id"], "name": e["name"],
               "note": e.get("source", "") if e.get("auto") else ""} for e in all_entries if e.get("added")]
    events += [dict(item) for item in log if item.get("type") in ("hidden", "restored")]
    events.sort(key=lambda item: (item["date"], item["type"] != "added", item["name"].lower()), reverse=True)
    return events[:LOG_ITEMS]


def render_radar_page(entries: list[dict], all_entries: list[dict], radar: list[dict], log: list[dict], locale: str) -> str:
    t = T[locale]
    base = BASE[locale]
    visible = {entry["id"] for entry in entries}
    if radar:
        radar_body = "\n".join(radar_html(item, locale) for item in radar)
    else:
        radar_body = f'        <li class="empty-note">{esc(t["radar_empty"])}</li>'
    rows = []
    for item in log_events(all_entries, log):
        name = name_html(item["name"])
        if item["id"] in visible:
            name = f'<a href="{base}p/{esc(item["id"])}.html">{name}</a>'
        note = f'<span class="note">{esc(t["discovered"].format(src=item["note"]))}</span>' if item.get("note") else ""
        rows.append(f'        <li><time>{esc(item["date"])}</time><span class="ev ev-{esc(item["type"])}">{esc(t["ev"][item["type"]])}</span>'
                    f'<span class="who">{name}</span>{note}</li>')
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": html.unescape(t["r_title"]),
                     "url": f"https://xopen.io{base}radar.html", "description": t["r_desc"],
                     "isPartOf": {"@type": "WebSite", "name": "xopen", "url": "https://xopen.io/"}},
                    ensure_ascii=False, indent=2).replace("</", "<\\/")
    return page_top(locale, title=t["r_title"], desc=t["r_desc"], og_title=t["r_title"], og_desc=t["r_desc"],
                    path="radar.html", ld=ld, current_nav=2) + f"""  <main id="main" class="wrap">
    <section class="page-hero">
      <h1>{esc(t["r_h1"])}</h1>
      <p class="lead">{esc(t["r_lead"])}</p>
    </section>

    <section class="radar" id="radar">
      <div class="shead"><h2>{esc(t["radar_h"])}</h2><p>{esc(t["radar_p"])}</p></div>
      <ol>
{radar_body}
      </ol>
    </section>

    <section class="band" id="log">
      <div class="shead"><h2>{esc(t["log_h"])}</h2><p>{esc(t["log_p"])}</p></div>
      <ol class="log">
{chr(10).join(rows)}
      </ol>
    </section>
  </main>

""" + page_bottom(locale)


def feed_items(entries: list[dict], radar: list[dict]) -> list[dict]:
    items = []
    for entry in entries:
        text = localized(entry, "en")
        url = entry["url"]
        items.append({
            "id": f"https://xopen.io/open-family.html#{entry['id']}",
            "title": entry["name"],
            "url": url if url.startswith("http") else f"https://xopen.io{url}",
            "date": entry.get("added", ""),
            "summary": text.get("desc", ""),
            "tag": "Directory",
        })
    for item in radar:
        items.append({
            "id": f"https://xopen.io/open-family.html#radar-{item.get('id', '')}",
            "title": f"{item['name']} (radar)",
            "url": item["url"],
            "date": item.get("found", ""),
            "summary": item.get("desc", ""),
            "tag": "Radar",
        })
    items.sort(key=lambda item: item["date"], reverse=True)
    return items[:FEED_ITEMS]


def rfc822(date_str: str) -> str:
    try:
        day = dt.date.fromisoformat(date_str)
    except ValueError:
        day = dt.date.today()
    return dt.datetime.combine(day, dt.time.min, tzinfo=dt.UTC).strftime("%a, %d %b %Y %H:%M:%S +0000")


def write_feeds(root: Path, items: list[dict], updated: str) -> list[str]:
    written = []
    rss_items = "\n".join(
        "    <item>\n"
        f"      <title>{esc(item['title'])}</title>\n"
        f"      <link>{esc(item['url'])}</link>\n"
        f"      <guid isPermaLink=\"false\">{esc(item['id'])}</guid>\n"
        f"      <category>{esc(item['tag'])}</category>\n"
        f"      <pubDate>{rfc822(item['date'])}</pubDate>\n"
        f"      <description>{esc(item['summary'])}</description>\n"
        "    </item>"
        for item in items
    )
    rss = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{FEED_TITLE}</title>\n"
        "    <link>https://xopen.io/</link>\n"
        f"    <description>{FEED_DESC}</description>\n"
        "    <language>en</language>\n"
        f"    <lastBuildDate>{rfc822(updated)}</lastBuildDate>\n"
        '    <atom:link href="https://xopen.io/feed.xml" rel="self" type="application/rss+xml"/>\n'
        f"{rss_items}\n"
        "  </channel>\n"
        "</rss>\n"
    )
    (root / "feed.xml").write_text(rss, encoding="utf-8")
    written.append("feed.xml")

    json_feed = {
        "version": "https://jsonfeed.org/version/1.1",
        "title": FEED_TITLE,
        "home_page_url": "https://xopen.io/",
        "feed_url": "https://xopen.io/feed.json",
        "description": FEED_DESC,
        "language": "en",
        "items": [
            {
                "id": item["id"],
                "url": item["url"],
                "title": item["title"],
                "content_text": item["summary"],
                "date_published": f"{item['date'] or updated}T00:00:00Z",
                "tags": [item["tag"]],
            }
            for item in items
        ],
    }
    (root / "feed.json").write_text(json.dumps(json_feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    written.append("feed.json")
    return written


def update_sitemap(root: Path, urls: list[str], date: str) -> int:
    path = root / "sitemap.xml"
    if not path.exists():
        return 0
    text = path.read_text(encoding="utf-8")
    changed = 0
    for url in urls:
        pattern = re.compile(rf"(<loc>{re.escape(url)}</loc>\s*<lastmod>)[^<]*(</lastmod>)")
        text, n = pattern.subn(rf"\g<1>{date}\g<2>", text)
        changed += n
    if changed:
        path.write_text(text, encoding="utf-8")
    return changed


SITEMAP_OPEN = "  <!-- projects:start (generated by build_open_family.py) -->\n"
SITEMAP_CLOSE = "  <!-- projects:end -->\n"


def sitemap_projects(root: Path, entries: list[dict], date: str) -> None:
    path = root / "sitemap.xml"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    block = SITEMAP_OPEN + "".join(
        f"  <url>\n    <loc>https://xopen.io{BASE[locale]}radar.html</loc>\n"
        f"    <lastmod>{date}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.7</priority>\n  </url>\n"
        for locale in LOCALES) + "".join(
        f"  <url>\n    <loc>https://xopen.io{BASE[locale]}p/{entry['id']}.html</loc>\n"
        f"    <lastmod>{date}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.6</priority>\n  </url>\n"
        for locale in LOCALES for entry in entries) + SITEMAP_CLOSE
    if SITEMAP_OPEN in text:
        start, end = text.index(SITEMAP_OPEN), text.index(SITEMAP_CLOSE) + len(SITEMAP_CLOSE)
        text = text[:start] + block + text[end:]
    else:
        text = text.replace("</urlset>", block + "</urlset>")
    path.write_text(text, encoding="utf-8")


def build(root: Path, data_path: Path | None = None, check: bool = False) -> int:
    data_path = data_path or root / "data" / "open-family.json"
    payload = json.loads(data_path.read_text(encoding="utf-8"))
    entries = sorted_entries([e for e in payload["entries"] if not e.get("hidden")])
    updated = payload.get("updated") or dt.date.today().isoformat()
    checked = payload.get("checked") or updated
    radar = payload.get("radar", [])
    alts_path = root / "data" / "alternatives.json"
    alts = json.loads(alts_path.read_text(encoding="utf-8")).get("items", []) if alts_path.exists() else []
    today = dt.date.today()

    stale = []
    for locale in LOCALES:
        rendered = render_index(entries, radar, alts, locale, updated, checked, today)
        for name in (HOME_PAGE_FOR[locale], PAGE_FOR[locale]):
            path = root / name
            if path.exists() and path.read_text(encoding="utf-8") == rendered:
                continue
            if check:
                stale.append(str(path))
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(rendered, encoding="utf-8")
                print(f"updated {path} ({len(entries)} rows)")

        radar_path = root / RADAR_PAGE_FOR[locale]
        radar_page = render_radar_page(entries, payload["entries"], radar, payload.get("log", []), locale)
        if not (radar_path.exists() and radar_path.read_text(encoding="utf-8") == radar_page):
            if check:
                stale.append(str(radar_path))
            else:
                radar_path.write_text(radar_page, encoding="utf-8")
                print(f"updated {radar_path}")

        project_dir = root / BASE[locale].strip("/") / "p"
        wanted = set()
        for entry in entries:
            path = project_dir / f"{entry['id']}.html"
            wanted.add(path.name)
            page = render_project(entry, entries, alts, locale, checked, today)
            if path.exists() and path.read_text(encoding="utf-8") == page:
                continue
            if check:
                stale.append(str(path))
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(page, encoding="utf-8")
        if project_dir.exists():
            for orphan in sorted(project_dir.glob("*.html")):
                if orphan.name in wanted:
                    continue
                if check:
                    stale.append(str(orphan))
                else:
                    orphan.unlink()
                    print(f"removed {orphan}")

    if not check:
        for name in write_feeds(root, feed_items(entries, radar), updated):
            print(f"updated {root / name}")
        print(f"project pages: {len(entries)} × {len(LOCALES)} locales")
        sitemap_projects(root, entries, updated)
        touched = update_sitemap(root, list(HOME_URL.values()), updated)
        if touched:
            print(f"sitemap: refreshed lastmod on {touched} urls")

    if check and stale:
        print("out of date: " + ", ".join(stale), file=sys.stderr)
        return 1
    return 0


def main_with_args(root: Path, data: Path | None = None, check: bool = False) -> int:
    return build(Path(root), Path(data) if data else None, check)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--data", default=None)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    return build(Path(args.root), Path(args.data) if args.data else None, args.check)


if __name__ == "__main__":
    raise SystemExit(main())
