#!/usr/bin/env python3
"""Build the "open alternative to X" matrix from data/alternatives.json."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET_VERSION = "20261129a"
OG_VERSION = "20261126"
LOCALES = ("en", "zh", "ja")
BASE = {"en": "/", "zh": "/zh/", "ja": "/ja/"}
OUT = {"en": "alternatives.html", "zh": "zh/alternatives.html", "ja": "ja/alternatives.html"}

ARROW = ('<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M7 17L17 7M7 7h10v10" '
         'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')

APERTURE_MARK = (
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<path d="M6 6L18 18M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>'
    '<circle cx="12" cy="12" r="2.6" fill="var(--accent)"/>'
    '</svg>'
)

SEARCH_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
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

THEME_BOOT_SCRIPT = (
    '<script>(function(){try{var t=localStorage.getItem("xopen-theme")||"light";'
    'document.documentElement.dataset.theme=t;}catch(e){document.documentElement.dataset.theme="light";}})()</script>'
)

CAT_LABELS = {
    "en": {
        "ai": "AI", "analytics": "Analytics", "automation": "Automation", "backend": "Backend",
        "bi": "BI", "chat": "Chat", "creative": "Creative", "crm": "CRM", "data": "Data",
        "design": "Design", "devtools": "Devtools", "docs": "Docs", "infra": "Infra",
        "marketing": "Marketing", "observability": "Observability", "security": "Security",
        "storage": "Storage", "support": "Support",
    },
    "zh": {
        "ai": "AI", "analytics": "统计分析", "automation": "自动化", "backend": "后端",
        "bi": "商业智能", "chat": "即时通讯", "creative": "创意媒体", "crm": "CRM", "data": "数据表",
        "design": "设计", "devtools": "开发工具", "docs": "文档知识库", "infra": "基础设施",
        "marketing": "营销", "observability": "可观测性", "security": "安全",
        "storage": "云存储", "support": "客服工单",
    },
    "ja": {
        "ai": "AI", "analytics": "分析", "automation": "自動化", "backend": "バックエンド",
        "bi": "BI", "chat": "チャット", "creative": "クリエイティブ", "crm": "CRM", "data": "データ",
        "design": "デザイン", "devtools": "開発ツール", "docs": "ドキュメント", "infra": "インフラ",
        "marketing": "マーケ", "observability": "可観測性", "security": "セキュリティ",
        "storage": "ストレージ", "support": "サポート",
    },
}

T = {
    "en": dict(
        lang="en", title="Open alternatives · xopen",
        description="For each proprietary tool, the open source alternatives worth trying — with licence, self-hosting, and why people switch.",
        skip="Skip to content", nav_aria="Primary", brand_aria="xopen home",
        home="Index", radar="Radar", family="Open Family", alts="Alternatives", guestbook="Guestbook",
        feedback="Feedback", about="About", privacy="Privacy", cta="Suggest",
        cmd_label="Search", cmd_aria="Open command palette", theme_aria="Toggle dark or light theme",
        eyebrow="Swap it out", h1="Open alternatives.",
        lead="Start from the tool you already pay for. Each card lists the open projects that actually replace it, what licence they carry, and whether you can run them yourself.",
        meta="{n} proprietary tools · {m} open alternatives · updated {date}",
        search_ph="Filter by paid tool, open alternative, or licence…",
        all="All", replacing="Replacing", options="{n} open",
        why_label="Why people switch", self_host="self-hostable", unavailable="link unavailable",
        detail_link="Compare all {name} alternatives",
        in_family="In the Open Family",
        empty="No matching tool or alternative. Try another keyword.",
        detail_title="Open source alternatives to {name}",
        detail_desc="The open source alternatives to {name} worth trying in 2026 — licences, self-hosting, and what each one is actually good at.",
        detail_intro="{name} covers {intent}. These open projects do the same job without the lock-in.",
        back="All alternatives",
        footer="© 2026 xopen · A curated map of the open ecosystem.",
        suggest="Know a better open alternative? Tell us.",
    ),
    "zh": dict(
        lang="zh-CN", title="开放替代品 · xopen 中文",
        description="从你正在付费的闭源工具出发，列出真正能替代它的开源项目：许可证、是否可自托管，以及大家为什么换。",
        skip="跳到内容", nav_aria="主导航", brand_aria="xopen 中文首页",
        home="索引", radar="雷达", family="Open Family", alts="开放替代", guestbook="留言板",
        feedback="反馈", about="关于", privacy="隐私", cta="提交项目",
        cmd_label="搜索", cmd_aria="打开命令面板", theme_aria="切换深色或浅色主题",
        eyebrow="换掉它", h1="开放替代品。",
        lead="从你已经在付费的工具开始。每张卡片列出真正能顶替它的开源项目、许可证，以及能不能自己部署。",
        meta="{n} 个闭源工具 · {m} 个开放替代 · 更新于 {date}",
        search_ph="搜索付费工具、开源替代品或许可证…",
        all="全部", replacing="替代对象", options="{n} 个开源",
        why_label="为什么要换", self_host="可自托管", unavailable="链接暂不可用",
        detail_link="查看 {name} 的完整替代方案（英文）",
        in_family="已收录于 Open Family",
        empty="没有匹配的替代卡片，换个关键词试试。",
        detail_title="Open source alternatives to {name}",
        detail_desc="",
        detail_intro="",
        back="返回全部替代品",
        footer="© 2026 xopen · 开放生态的策展地图。",
        suggest="知道更好的开放替代？告诉我们。",
    ),
    "ja": dict(
        lang="ja", title="オープンな代替 · xopen 日本語",
        description="有償ツールごとに、実際に置き換えられるオープンソースの選択肢を。ライセンス、セルフホスト可否、乗り換える理由つき。",
        skip="コンテンツへスキップ", nav_aria="メインナビ", brand_aria="xopen 日本語ホーム",
        home="索引", radar="レーダー", family="Open Family", alts="代替候補", guestbook="ゲストブック",
        feedback="フィードバック", about="このサイト", privacy="プライバシー", cta="提案する",
        cmd_label="検索", cmd_aria="コマンドパレットを開く", theme_aria="テーマ切り替え",
        eyebrow="置き換える", h1="オープンな代替。",
        lead="いま使っているツールから出発します。各カードには、実際に置き換えられる open プロジェクト、ライセンス、セルフホストの可否をまとめています。",
        meta="{n} のツール · {m} のオープンな代替 · 更新 {date}",
        search_ph="ツール名・代替プロジェクト・ライセンスで絞り込む…",
        all="すべて", replacing="代替対象", options="{n} 件",
        why_label="乗り換える理由", self_host="セルフホスト可", unavailable="リンク不通",
        detail_link="{name} の代替をすべて見る（English）",
        in_family="Open Family 収録",
        empty="一致するツールがありません。別の語をお試しください。",
        detail_title="Open source alternatives to {name}",
        detail_desc="",
        detail_intro="",
        back="すべての代替へ",
        footer="© 2026 xopen · open エコシステムのキュレーテッドマップ。",
        suggest="もっと良い代替をご存じですか？教えてください。",
    ),
}


def esc(value: str) -> str:
    return html.escape(str(value or ""), quote=True)


def note_for(alt: dict, locale: str) -> str:
    note = alt.get("note", {})
    return note.get(locale) or note.get("en") or ""


def head(locale: str, path: str, title: str, description: str, canonical_alts: bool = True) -> str:
    t = T[locale]
    hreflang = ""
    if canonical_alts:
        hreflang = (
            '  <link rel="alternate" hreflang="en" href="https://xopen.io/alternatives.html">\n'
            '  <link rel="alternate" hreflang="zh-CN" href="https://xopen.io/zh/alternatives.html">\n'
            '  <link rel="alternate" hreflang="ja-JP" href="https://xopen.io/ja/alternatives.html">\n'
        )
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  {THEME_BOOT_SCRIPT}
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="theme-color" content="#f6f7f9">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://xopen.io{path}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="https://xopen.io/assets/og-alternatives.png?v={OG_VERSION}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:image" content="https://xopen.io/assets/og-alternatives.png?v={OG_VERSION}">
  <link rel="canonical" href="https://xopen.io{path}">
{hreflang}  <link rel="icon" type="image/png" href="/assets/favicon-logo.png?v=20260511a">
  <link rel="apple-touch-icon" href="/assets/xopen-logo-192.png?v=20260511a">
  <link rel="alternate" type="application/rss+xml" title="xopen · Open Family" href="/feed.xml">
  <link rel="alternate" type="application/feed+json" title="xopen · Open Family" href="/feed.json">
  <link rel="preload" href="/assets/fonts/newsreader-latin-roman.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/newsreader-latin-italic.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/xopen-ledger.css?v={ASSET_VERSION}">
  <script src="/assets/xopen-site.js?v={ASSET_VERSION}" defer></script>
"""


def nav(locale: str, current: str) -> str:
    t = T[locale]
    b = BASE[locale]
    def mark(name: str) -> str:
        return ' aria-current="page"' if name == current else ""
    return f"""</head>
<body>
  <a class="skip-link" href="#main">{esc(t['skip'])}</a>
  <header class="nav">
    <div class="nav-inner">
      <a class="nav-brand" href="{b}" aria-label="{esc(t['brand_aria'])}">
        <span class="brand-mark" aria-hidden="true">{APERTURE_MARK}</span>
        <span class="nav-brand-text"><b>x</b><span class="word">open</span><span class="tld">.io</span></span>
      </a>
      <nav class="nav-links" aria-label="{esc(t['nav_aria'])}">
        <a href="{b}">{esc(t['home'])}</a>
        <a href="{b}alternatives.html"{mark('alts')}>{esc(t['alts'])}</a>
        <a href="{b}radar.html">{esc(t['radar'])}</a>
        <a href="{b}about.html">{esc(t['about'])}</a>
      </nav>
      <div class="nav-side">
        <button type="button" class="nav-cmd" data-cmd-open aria-label="{esc(t['cmd_aria'])}">
          {SEARCH_SVG}
          <span class="nav-cmd-label">{esc(t['cmd_label'])}</span>
          <kbd>⌘K</kbd>
        </button>
        <span class="nav-lang">
          <a href="/alternatives.html"{' aria-current="true"' if locale == 'en' else ''}>EN</a>
          <a href="/zh/alternatives.html"{' aria-current="true"' if locale == 'zh' else ''}>中文</a>
          <a href="/ja/alternatives.html"{' aria-current="true"' if locale == 'ja' else ''}>日本語</a>
        </span>
        <button type="button" class="theme-toggle" data-theme-toggle aria-label="{esc(t['theme_aria'])}" aria-pressed="false">
          {THEME_ICONS}
        </button>
        <a class="nav-cta" href="{b}feedback.html">{esc(t['cta'])}{ARROW}</a>
      </div>
    </div>
  </header>
"""


def footer(locale: str) -> str:
    t = T[locale]
    b = BASE[locale]
    return f"""  <footer class="site-footer">
    <div class="footer-row">
      <span>{esc(t['footer'])}</span>
      <div class="footer-links"><a href="{b}">{esc(t['home'])}</a><a href="{b}alternatives.html">{esc(t['alts'])}</a><a href="{b}guestbook.html">{esc(t['guestbook'])}</a><a href="{b}feedback.html">{esc(t['feedback'])}</a><a href="{b}about.html">{esc(t['about'])}</a><a href="{b}privacy.html">{esc(t['privacy'])}</a><a href="/feed.xml">RSS</a></div>
    </div>
  </footer>
</body>
</html>
"""


def alt_row(alt: dict, locale: str) -> str:
    t = T[locale]
    badges = f'<span class="chip">{esc(alt.get("license", ""))}</span>'
    if alt.get("self_host"):
        badges += f'<span class="chip chip-host">{esc(t["self_host"])}</span>'
    if alt.get("unavailable"):
        badges += f'<span class="chip chip-warn">{esc(t["unavailable"])}</span>'
    if alt.get("family"):
        badges += f'<a class="chip chip-link" href="{BASE[locale]}open-family.html?q={esc(alt["name"])}">{esc(t["in_family"])} ↗</a>'
    return (
        '            <li class="alt-row">\n'
        f'              <a class="alt-name" href="{esc(alt["url"])}" target="_blank" rel="noopener">{esc(alt["name"])}</a>\n'
        f'              <p>{esc(note_for(alt, locale))}</p>\n'
        f'              <div class="chip-row">{badges}</div>\n'
        '            </li>'
    )


def index_page(data: dict, locale: str) -> str:
    t = T[locale]
    b = BASE[locale]
    items = data["items"]
    total_alts = sum(len(item["alternatives"]) for item in items)

    cats_seen = []
    for item in items:
        c = item.get("category", "")
        if c and c not in cats_seen:
            cats_seen.append(c)

    cat_pills = f'<button type="button" data-alt-filter="all" aria-pressed="true">{esc(t["all"])}<sup>{len(items)}</sup></button>'
    for c in cats_seen:
        cnt = sum(1 for i in items if i.get("category") == c)
        label = CAT_LABELS[locale].get(c, c.title())
        cat_pills += f'<button type="button" data-alt-filter="{esc(c)}" aria-pressed="false">{esc(label)}<sup>{cnt}</sup></button>'

    cards = []
    for item in items:
        intent = item["intent"].get(locale) or item["intent"]["en"]
        why = item.get("why", {}).get(locale) or item.get("why", {}).get("en", "")
        rows = "\n".join(alt_row(alt, locale) for alt in item["alternatives"])
        detail = (
            f'          <a class="card-link" href="/alternatives/{esc(item["id"])}.html">'
            f'{esc(t["detail_link"].format(name=item["proprietary"]))}</a>\n'
        )
        cards.append(
            f'        <article class="alt-card" id="{esc(item["id"])}" data-category="{esc(item.get("category", ""))}">\n'
            f'          <div class="alt-head">\n'
            f'            <div>\n'
            f'              <h2>{esc(item["proprietary"])}</h2>\n'
            f'              <p class="alt-intent">{esc(intent)}</p>\n'
            f'            </div>\n'
            f'            <span class="alt-count-pill">{esc(t["options"].format(n=len(item["alternatives"])))}</span>\n'
            f'          </div>\n'
            + (f'          <p class="alt-why"><b>{esc(t["why_label"])}:</b> {esc(why)}</p>\n' if why else "")
            + f'          <ul class="alt-list">\n{rows}\n          </ul>\n'
            + detail
            + '        </article>'
        )

    body = "\n\n".join(cards)
    path = "/alternatives.html" if locale == "en" else f"/{locale}/alternatives.html"
    return (
        head(locale, path, t["title"], t["description"])
        + nav(locale, "alts")
        + f"""  <main id="main">
    <section class="page-hero">
      <div class="wrap">
        <h1>{esc(t['h1'])}</h1>
        <p class="lead">{esc(t['lead'])}</p>
        <p class="directory-meta">{esc(t['meta'].format(n=len(items), m=total_alts, date=data['updated']))}</p>
      </div>
    </section>

    <section class="section alt">
      <div class="wrap">
        <div class="alt-controls">
          <div class="atlas-bar">
            {SEARCH_SVG.replace('<svg ', '<svg class="atlas-search-icon" ')}
            <div class="find">
              <label class="sr-only" for="alt-q">{esc(t['search_ph'])}</label>
              <input id="alt-q" data-alt-search type="search" placeholder="{esc(t['search_ph'])}" autocomplete="off" spellcheck="false">
              <span class="count" aria-live="polite"><b data-alt-shown>{len(items)}</b> / {len(items)}</span>
            </div>
          </div>
          <div class="controls">
            <div class="tabs" role="toolbar" aria-label="Categories">{cat_pills}</div>
          </div>
        </div>
        <div class="alt-grid" data-alt-grid>
{body}
        </div>
        <p class="none" data-alt-empty>{esc(t['empty'])}</p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="panel">
          <h3>{esc(t['suggest'])}</h3>
          <p><a class="card-link" href="{b}feedback.html">{esc(t['feedback'])}</a></p>
        </div>
      </div>
    </section>
  </main>
"""
        + footer(locale)
    )


def detail_page(item: dict, data: dict) -> str:
    t = T["en"]
    name = item["proprietary"]
    intent = item["intent"]["en"]
    why = item.get("why", {}).get("en", "")
    title = t["detail_title"].format(name=name)
    description = t["detail_desc"].format(name=name)
    rows = "\n".join(alt_row(alt, "en") for alt in item["alternatives"])
    others = [other for other in data["items"] if other["id"] != item["id"]][:6]
    related = "".join(
        f'<a class="chip chip-link" href="/alternatives/{esc(other["id"])}.html">{esc(other["proprietary"])}</a>'
        for other in others
    )
    ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": title,
        "description": description,
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index + 1,
                "url": alt["url"],
                "name": alt["name"],
                "description": note_for(alt, "en"),
            }
            for index, alt in enumerate(item["alternatives"])
        ],
    }
    return (
        head("en", f"/alternatives/{item['id']}.html", title, description, canonical_alts=False)
        + "  <script type=\"application/ld+json\">\n  "
        + json.dumps(ld, ensure_ascii=False, indent=2).replace("\n", "\n  ")
        + "\n  </script>\n"
        + nav("en", "alts")
        + f"""  <main id="main">
    <section class="page-hero">
      <div class="wrap">
        <h1>{esc(title)}</h1>
        <p class="lead">{esc(t['detail_intro'].format(name=name, intent=intent))}</p>
      </div>
    </section>

    <section class="section alt">
      <div class="wrap" style="max-width:860px">
        <article class="alt-card">
          {f'<p class="alt-why"><b>{esc(t["why_label"])}:</b> {esc(why)}</p>' if why else ''}
          <ul class="alt-list">
{rows}
          </ul>
        </article>
        <p class="directory-meta"><a class="card-link" href="/alternatives.html">{esc(t['back'])}</a></p>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="panel">
          <h3>Other tools people replace</h3>
          <div class="chip-row">{related}</div>
        </div>
      </div>
    </section>
  </main>
"""
        + footer("en")
    )


def main() -> None:
    data = json.loads((ROOT / "data" / "alternatives.json").read_text(encoding="utf-8"))
    for locale in LOCALES:
        out = ROOT / OUT[locale]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(index_page(data, locale), encoding="utf-8")
        print(f"wrote {out}")

    detail_dir = ROOT / "alternatives"
    detail_dir.mkdir(exist_ok=True)
    for item in data["items"]:
        target = detail_dir / f"{item['id']}.html"
        target.write_text(detail_page(item, data), encoding="utf-8")
    print(f"wrote {len(data['items'])} detail pages in {detail_dir}")


if __name__ == "__main__":
    main()
