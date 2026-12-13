#!/usr/bin/env python3
"""Generate the About page in all three locales."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET_VERSION = "20261129a"
OG_VERSION = "20261126"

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

TEMPLATE = """<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  {theme_boot}
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#f6f7f9">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://xopen.io{path}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="https://xopen.io/assets/og-default.png?v={og_version}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:image" content="https://xopen.io/assets/og-default.png?v={og_version}">
  <link rel="canonical" href="https://xopen.io{path}">
  <link rel="alternate" hreflang="en" href="https://xopen.io/about.html">
  <link rel="alternate" hreflang="zh-CN" href="https://xopen.io/zh/about.html">
  <link rel="alternate" hreflang="ja-JP" href="https://xopen.io/ja/about.html">
  <link rel="icon" type="image/png" href="/assets/favicon-logo.png?v=20260511a">
  <link rel="apple-touch-icon" href="/assets/xopen-logo-192.png?v=20260511a">
  <link rel="alternate" type="application/rss+xml" title="xopen · Open Family" href="/feed.xml">
  <link rel="alternate" type="application/feed+json" title="xopen · Open Family" href="/feed.json">
  <link rel="preload" href="/assets/fonts/newsreader-latin-roman.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/newsreader-latin-italic.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/xopen-ledger.css?v={version}">
  <script src="/assets/xopen-site.js?v={version}" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">{skip}</a>
  <header class="nav">
    <div class="nav-inner">
      <a class="nav-brand" href="{base}" aria-label="{brand_aria}">
        <span class="brand-mark" aria-hidden="true">{aperture}</span>
        <span class="nav-brand-text"><b>x</b><span class="word">open</span><span class="tld">.io</span></span>
      </a>
      <nav class="nav-links" aria-label="{nav_aria}">
        <a href="{base}">{nav_home}</a>
        <a href="{base}alternatives.html">{nav_alts}</a>
        <a href="{base}radar.html">{nav_radar}</a>
        <a href="{base}about.html" aria-current="page">{nav_about}</a>
      </nav>
      <div class="nav-side">
        <button type="button" class="nav-cmd" data-cmd-open aria-label="{cmd_aria}">
          {search_svg}
          <span class="nav-cmd-label">{cmd_label}</span>
          <kbd>⌘K</kbd>
        </button>
        <span class="nav-lang">
          <a href="/about.html"{en_current}>EN</a>
          <a href="/zh/about.html"{zh_current}>中文</a>
          <a href="/ja/about.html"{ja_current}>日本語</a>
        </span>
        <button type="button" class="theme-toggle" data-theme-toggle aria-label="{theme_aria}" aria-pressed="false">
          {theme_icons}
        </button>
        <a class="nav-cta" href="{base}feedback.html">{cta}
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M7 17L17 7M7 7h10v10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </a>
      </div>
    </div>
  </header>
  <main id="main">
    <section class="page-hero">
      <div class="wrap">
        <h1>{h1}</h1>
        <p class="lead">{lead}</p>
      </div>
    </section>

    <section class="section alt">
      <div class="wrap grid-2">
        <article class="panel">
          <div class="panel-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="2"/><path d="M5 20a7 7 0 0 1 14 0" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></div>
          <h3>{s1_h}</h3>
          <p>{s1_p}</p>
        </article>
        <article class="panel">
          <div class="panel-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><path d="M9 12l2 2 4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="2"/></svg></div>
          <h3>{s2_h}</h3>
          <p>{s2_p}</p>
        </article>
        <article class="panel">
          <div class="panel-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><path d="M12 9v4M12 17h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M10.3 3.6L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.6a2 2 0 0 0-3.4 0z" stroke="currentColor" stroke-width="2"/></svg></div>
          <h3>{s3_h}</h3>
          <p>{s3_p}</p>
        </article>
        <article class="panel">
          <div class="panel-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><path d="M21 12a9 9 0 1 1-3.2-6.9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M21 3v5h-5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
          <h3>{s4_h}</h3>
          <p>{s4_p}</p>
        </article>
      </div>
    </section>

    <section class="section">
      <div class="wrap" style="max-width:860px">
        <div class="panel badge-panel">
          <h3>{badge_h}</h3>
          <p>{badge_p}</p>
          <img class="badge-preview" src="/assets/featured-on-xopen.svg?v={og_version}" alt="Featured on xopen" width="186" height="28">
          <p class="badge-label">Markdown</p>
          <div class="badge-code-wrap">
            <pre class="badge-code"><code>[![Featured on xopen](https://xopen.io/assets/featured-on-xopen.svg)](https://xopen.io/open-family.html)</code></pre>
            <button type="button" class="copy-code-btn" data-copy-code data-done="{copied_code}">{copy_code}</button>
          </div>
          <p class="badge-label">HTML</p>
          <div class="badge-code-wrap">
            <pre class="badge-code"><code>&lt;a href="https://xopen.io/open-family.html"&gt;&lt;img src="https://xopen.io/assets/featured-on-xopen.svg" alt="Featured on xopen" width="186" height="28"&gt;&lt;/a&gt;</code></pre>
            <button type="button" class="copy-code-btn" data-copy-code data-done="{copied_code}">{copy_code}</button>
          </div>
          <p class="badge-note">{badge_note}</p>
        </div>
        <div class="panel" style="margin-top:18px">
          <h3>{disc_h}</h3>
          <p>{disc_p}</p>
        </div>
        <div class="panel" style="margin-top:18px">
          <h3>{contact_h}</h3>
          <p>{contact_p}</p>
        </div>
      </div>
    </section>
  </main>
  <footer class="site-footer">
    <div class="footer-row">
      <span>{footer}</span>
      <div class="footer-links"><a href="{base}">{nav_home}</a><a href="{base}alternatives.html">{nav_alts}</a><a href="{base}guestbook.html">{nav_guestbook}</a><a href="{base}feedback.html">{nav_feedback}</a><a href="{base}about.html">{nav_about}</a><a href="{base}privacy.html">{nav_privacy}</a><a href="/feed.xml">RSS</a></div>
    </div>
  </footer>
</body>
</html>
"""

LOCALES = {
    "en": dict(
        out="about.html", path="/about.html", html_lang="en", base="/",
        title="About & editorial policy · xopen",
        description="Who maintains xopen, what gets into the Open Family directory, what gets removed, and how often every entry is re-checked.",
        skip="Skip to content", brand_aria="xopen home", nav_aria="Primary",
        nav_home="Index", nav_radar="Radar", nav_alts="Alternatives", nav_guestbook="Guestbook",
        nav_feedback="Feedback", nav_about="About", nav_privacy="Privacy", cta="Suggest",
        cmd_label="Search", cmd_aria="Open command palette", theme_aria="Toggle dark or light theme",
        copy_code="Copy", copied_code="Copied ✓",
        eyebrow="How this is made",
        h1="What gets in, and why.",
        lead="A directory is only worth as much as its editorial judgement. So here is the whole policy: what qualifies, what gets pulled, how often things are re-checked, and where xopen has a stake.",
        s1_h="Who runs this",
        s1_p="xopen is maintained by one person, not a company or a sponsored listing service. Nobody pays to be listed, and no entry has ever been sold. If that ever changes, it will be stated on this page before it happens.",
        s2_h="What qualifies",
        s2_p="An entry has to be genuinely useful, actively maintained, and open in a way that matters — an open licence, an open protocol, or open data. It also has to be something a real person would reach for while building. Popularity alone is not enough, and neither is having &ldquo;open&rdquo; in the name.",
        s3_h="What gets pulled",
        s3_p="Every link in the directory is re-checked automatically every 3 days. An entry that stays unreachable for three consecutive checks is hidden, and comes back on its own if the project returns. Projects that go closed-source, get abandoned, or turn out to be misleading are removed by hand.",
        s4_h="How it stays current",
        s4_p="A crawler reads public sources — GitHub and Hacker News — every 3 days. Only projects with real traction (800+ stars and a reachable homepage) are published into the directory unattended; everything else lands on the public Radar strip, clearly labelled as raw and unreviewed, and only moves up after a human look.",
        badge_h="Featured on xopen",
        badge_p="If your project is in the directory, you are welcome to use this badge. No permission needed, no strings attached.",
        badge_note="Link it to your own entry with an anchor — for example https://xopen.io/open-family.html#opencut — and that row opens when someone lands there.",
        disc_h="Disclosure",
        disc_p="xopen has no stake in any project listed here: every entry is independent, and no listing is paid. If xopen ever lists a project of its own, it will carry a <b>by xopen</b> badge wherever it appears.",
        contact_h="Corrections and suggestions",
        contact_p="Something wrong, missing, or out of date? Say so on the <a href=\"/guestbook.html\">guestbook</a>, send it through <a href=\"/feedback.html\">feedback</a>, or email <a href=\"mailto:i@xopen.io\">i@xopen.io</a>. Corrections get priority over additions.",
        footer="© 2026 xopen · A curated map of the open ecosystem.",
    ),
    "zh": dict(
        out="zh/about.html", path="/zh/about.html", html_lang="zh-CN", base="/zh/",
        title="关于与收录标准 · xopen 中文",
        description="谁在维护 xopen、什么样的项目会被收录、什么情况下会被下架，以及每个条目多久巡检一次。",
        skip="跳到内容", brand_aria="xopen 中文首页", nav_aria="主导航",
        nav_home="索引", nav_radar="雷达", nav_alts="开放替代", nav_guestbook="留言板",
        nav_feedback="反馈", nav_about="关于", nav_privacy="隐私", cta="提交项目",
        cmd_label="搜索", cmd_aria="打开命令面板", theme_aria="切换深色或浅色主题",
        copy_code="复制", copied_code="已复制 ✓",
        eyebrow="这个站是怎么做的",
        h1="什么会被收录，为什么。",
        lead="一个目录站的价值，全在于编辑判断是否可信。所以这里把规则完整写出来：什么够格、什么会被下架、多久复查一次、以及哪些条目和 xopen 有利益关系。",
        s1_h="谁在维护",
        s1_p="xopen 由一个人维护，不是公司，也不是付费收录服务。没有人靠付钱进入目录，也从没有卖过任何位置。如果哪天这一点变了，会先写在这一页上。",
        s2_h="什么够格被收录",
        s2_p="条目必须真的有用、在持续维护，并且在某种要紧的意义上是开放的——开放许可证、开放协议，或开放数据。它还得是真人做东西时会去用的工具。光是流行不够，名字里带 open 更不够。",
        s3_h="什么会被下架",
        s3_p="目录里每条链接每 3 天自动复查一次。连续三次不可达的条目会被隐藏，项目恢复后会自动放回。转为闭源、明显停止维护，或者被发现名不副实的项目，由人工移除。",
        s4_h="怎么保持更新",
        s4_p="抓取任务每 3 天读一次公开来源（GitHub 与 Hacker News）。只有真正有分量的项目（800+ star 且主页可达）才会被自动收进目录；其余全部落到公开的「雷达」区，明确标注为未经审核的原始信号，要人工看过才可能升上来。",
        badge_h="Featured on xopen 徽章",
        badge_p="如果你的项目已经被收录，欢迎直接使用这个徽章。不需要申请，也没有附加条件。",
        badge_note="可以把链接换成你自己条目的锚点，比如 https://xopen.io/open-family.html#opencut ——访客点进来时对应条目会自动展开。",
        disc_h="利益披露",
        disc_p="目录里没有 xopen 自己的项目：所有条目均为独立收录，没有任何付费位置。今后如果收录自家项目，它出现的地方都会带 <b>by xopen</b> 标记。",
        contact_h="纠错与推荐",
        contact_p="发现错误、遗漏或过期信息？可以在<a href=\"/zh/guestbook.html\">留言板</a>直接说，走<a href=\"/zh/feedback.html\">反馈</a>提交，或发邮件到 <a href=\"mailto:i@xopen.io\">i@xopen.io</a>。纠错的优先级高于新增。",
        footer="© 2026 xopen · 开放生态的策展地图。",
    ),
    "ja": dict(
        out="ja/about.html", path="/ja/about.html", html_lang="ja", base="/ja/",
        title="このサイトと収録基準 · xopen 日本語",
        description="xopen を運営しているのは誰か、何が Open Family に収録されるのか、何が外されるのか、どれくらいの頻度で再確認しているのか。",
        skip="コンテンツへスキップ", brand_aria="xopen 日本語ホーム", nav_aria="メインナビ",
        nav_home="索引", nav_radar="レーダー", nav_alts="代替候補", nav_guestbook="ゲストブック",
        nav_feedback="フィードバック", nav_about="このサイト", nav_privacy="プライバシー", cta="提案する",
        cmd_label="検索", cmd_aria="コマンドパレットを開く", theme_aria="テーマ切り替え",
        copy_code="コピー", copied_code="コピー済み ✓",
        eyebrow="つくり方",
        h1="何を、なぜ収録するか。",
        lead="ディレクトリの価値は編集判断が信頼できるかどうかで決まります。だから基準をすべて書きます。何が対象で、何が外され、どの頻度で再確認され、どこに xopen 自身の利害があるのか。",
        s1_h="運営者",
        s1_p="xopen は個人が運営しています。企業でも、有料掲載サービスでもありません。掲載料を払って載った項目はひとつもなく、枠を売ったこともありません。方針が変わる場合は、変わる前にこのページに書きます。",
        s2_h="収録の基準",
        s2_p="実際に役立ち、現在も維持され、意味のある形でオープンであること（オープンライセンス、オープンプロトコル、オープンデータ）。そして実際に手が伸びる道具であること。人気だけでは不十分で、名前に open が付いているだけではなおさらです。",
        s3_h="外される条件",
        s3_p="全リンクを 3 日ごとに自動で再確認します。3 回連続で到達できない項目は非表示になり、復旧すれば自動で戻ります。クローズドソース化・開発停止・実態と説明の食い違いが判明した場合は手動で削除します。",
        s4_h="更新の仕組み",
        s4_p="クローラーが 3 日ごとに公開ソース（GitHub と Hacker News）を確認します。無人で本編に収録されるのは実績のあるプロジェクト（800+ stars かつ到達可能なホームページ）だけ。それ以外は未レビューの生データとして公開の Radar に並び、人の目を通してから昇格します。",
        badge_h="Featured on xopen バッジ",
        badge_p="プロジェクトが収録されていれば、このバッジを自由に使えます。申請も条件もありません。",
        badge_note="リンクは自分のエントリのアンカー（例：https://xopen.io/open-family.html#opencut）に変えられます。開くと該当の行が展開されます。",
        disc_h="利害の開示",
        disc_p="このディレクトリに xopen 自身のプロジェクトはありません。すべての項目は独立した収録で、有料掲載もありません。今後、xopen 自身のプロジェクトを収録する場合は、必ず <b>by xopen</b> のバッジを付けます。",
        contact_h="訂正と提案",
        contact_p="誤り・不足・情報の古さに気づいたら、<a href=\"/ja/guestbook.html\">ゲストブック</a>、<a href=\"/ja/feedback.html\">フィードバック</a>、または <a href=\"mailto:i@xopen.io\">i@xopen.io</a> までどうぞ。追加より訂正を優先します。",
        footer="© 2026 xopen · open エコシステムのキュレーテッドマップ。",
    ),
}


def main() -> None:
    for code, values in LOCALES.items():
        fields = dict(values)
        fields["version"] = ASSET_VERSION
        fields["og_version"] = OG_VERSION
        fields["aperture"] = APERTURE_MARK
        fields["search_svg"] = SEARCH_SVG
        fields["theme_icons"] = THEME_ICONS
        fields["theme_boot"] = THEME_BOOT_SCRIPT
        for other in ("en", "zh", "ja"):
            fields[f"{other}_current"] = ' aria-current="true"' if other == code else ""
        out = ROOT / values["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(TEMPLATE.format(**fields), encoding="utf-8")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
