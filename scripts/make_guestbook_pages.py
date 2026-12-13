#!/usr/bin/env python3
"""Generate the guestbook page for every locale from one template."""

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
  <link rel="alternate" hreflang="en" href="https://xopen.io/guestbook.html">
  <link rel="alternate" hreflang="zh-CN" href="https://xopen.io/zh/guestbook.html">
  <link rel="alternate" hreflang="ja-JP" href="https://xopen.io/ja/guestbook.html">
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
      <a class="nav-brand" href="{home}" aria-label="{brand_aria}">
        <span class="brand-mark" aria-hidden="true">{aperture}</span>
        <span class="nav-brand-text"><b>x</b><span class="word">open</span><span class="tld">.io</span></span>
      </a>
      <nav class="nav-links" aria-label="{nav_aria}">
        <a href="{home}">{nav_home}</a>
        <a href="{base}alternatives.html">{nav_alts}</a>
        <a href="{base}radar.html">{nav_radar}</a>
        <a href="{base}about.html">{nav_about}</a>
      </nav>
      <div class="nav-side">
        <button type="button" class="nav-cmd" data-cmd-open aria-label="{cmd_aria}">
          {search_svg}
          <span class="nav-cmd-label">{cmd_label}</span>
          <kbd>⌘K</kbd>
        </button>
        <span class="nav-lang">
          <a href="/guestbook.html"{en_current}>EN</a>
          <a href="/zh/guestbook.html"{zh_current}>中文</a>
          <a href="/ja/guestbook.html"{ja_current}>日本語</a>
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
      <div class="wrap guestbook"
           data-guestbook
           data-sending-message="{t_sending}"
           data-success-message="{t_success}"
           data-error-message="{t_error}"
           data-loading-message="{t_loading}"
           data-empty-message="{t_empty}"
           data-count-label="{t_count}"
           data-reply-label="{t_reply}"
           data-just-now-label="{t_just_now}">
        <div class="panel guestbook-compose">
          <h2>{compose_title}</h2>
          <p class="guestbook-note">{compose_note}</p>
          <form class="feedback-form" data-guestbook-form>
            <label>{f_name}
              <input name="name" type="text" maxlength="40" placeholder="{f_name_ph}" autocomplete="nickname">
            </label>
            <label>{f_link}
              <input name="link" type="text" maxlength="200" placeholder="{f_link_ph}" inputmode="url">
            </label>
            <label class="full">{f_message}
              <textarea name="message" maxlength="800" placeholder="{f_message_ph}" required></textarea>
            </label>
            <label class="hp-field" aria-hidden="true" tabindex="-1">Website
              <input name="website" type="text" tabindex="-1" autocomplete="off">
            </label>
            <div class="full action-row">
              <button class="button" type="submit">{f_submit}
                <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M7 17L17 7M7 7h10v10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
              </button>
              <a class="ghost" href="{base}feedback.html">{f_private}</a>
            </div>
            <div class="full status" data-guestbook-status aria-live="polite"></div>
          </form>
        </div>

        <div class="guestbook-wall">
          <div class="guestbook-wall-head">
            <h2>{wall_title}</h2>
            <span class="guestbook-count" data-guestbook-count></span>
          </div>
          <ul class="guestbook-list" data-guestbook-list aria-live="polite"></ul>
        </div>
      </div>
    </section>
  </main>
  <footer class="site-footer">
    <div class="footer-row">
      <span>{footer}</span>
      <div class="footer-links"><a href="{home}">{nav_home}</a><a href="{base}alternatives.html">{nav_alts}</a><a href="{base}guestbook.html">{nav_guestbook}</a><a href="{base}feedback.html">{nav_feedback}</a><a href="{base}about.html">{nav_about}</a><a href="{base}privacy.html">{nav_privacy}</a><a href="/feed.xml">RSS</a></div>
    </div>
  </footer>
</body>
</html>
"""

LOCALES = {
    "en": dict(
        out="guestbook.html", path="/guestbook.html", html_lang="en", base="/", home="/",
        title="Guestbook · xopen",
        description="Leave a note on xopen — say hello, share an open project you like, or tell us what the directory is missing.",
        skip="Skip to content", brand_aria="xopen home", nav_aria="Primary",
        nav_home="Index", nav_radar="Radar", nav_alts="Alternatives", nav_guestbook="Guestbook", nav_feedback="Feedback", nav_about="About", nav_privacy="Privacy",
        cta="Suggest", cmd_label="Search", cmd_aria="Open command palette", theme_aria="Toggle dark or light theme",
        eyebrow="Say hello",
        h1="Leave a note.",
        lead="This is the open wall of xopen. Say hi, share a project you love, disagree with a card in the directory — it all shows up here, publicly and immediately.",
        compose_title="Write something",
        compose_note="Name and link are optional. No account, no email needed. Messages appear right away; anything spammy gets removed.",
        f_name="Name", f_name_ph="Anonymous",
        f_link="Link", f_link_ph="your site or GitHub (optional)",
        f_message="Message", f_message_ph="What brought you here? What should xopen cover next?",
        f_submit="Post to the wall", f_private="Send something private instead",
        wall_title="The wall",
        t_sending="Posting…", t_success="Posted. Thanks for stopping by.",
        t_error="Could not post your message.", t_loading="Loading messages…",
        t_empty="No messages yet. Be the first one on the wall.",
        t_count="{n} messages", t_reply="xopen replied", t_just_now="just now",
        footer="© 2026 xopen · A curated map of the open ecosystem.",
    ),
    "zh": dict(
        out="zh/guestbook.html", path="/zh/guestbook.html", html_lang="zh-CN", base="/zh/", home="/zh/",
        title="留言板 · xopen 中文",
        description="在 xopen 留言：打个招呼、推荐你喜欢的开放项目，或者告诉我们目录里还缺什么。",
        skip="跳到内容", brand_aria="xopen 中文首页", nav_aria="主导航",
        nav_home="索引", nav_radar="雷达", nav_alts="开放替代", nav_guestbook="留言板", nav_feedback="反馈", nav_about="关于", nav_privacy="隐私",
        cta="提交项目", cmd_label="搜索", cmd_aria="打开命令面板", theme_aria="切换深色或浅色主题",
        eyebrow="打个招呼",
        h1="随便留句话。",
        lead="这是 xopen 的公开留言墙。打个招呼、安利一个开放项目、或者吐槽目录里某张卡片——写完立刻公开显示。",
        compose_title="写点什么",
        compose_note="昵称和链接都可以不填，不需要注册也不用邮箱。留言即时显示，垃圾内容会被清理。",
        f_name="昵称", f_name_ph="匿名",
        f_link="链接", f_link_ph="你的站点或 GitHub（选填）",
        f_message="留言", f_message_ph="你是怎么找到这里的？希望 xopen 接下来收录什么？",
        f_submit="发布到留言墙", f_private="改为私下反馈",
        wall_title="留言墙",
        t_sending="发布中…", t_success="已发布，谢谢你来过。",
        t_error="留言没能发布。", t_loading="正在加载留言…",
        t_empty="还没有留言，你可以是第一个。",
        t_count="{n} 条留言", t_reply="xopen 回复", t_just_now="刚刚",
        footer="© 2026 xopen · 开放生态的策展地图。",
    ),
    "ja": dict(
        out="ja/guestbook.html", path="/ja/guestbook.html", html_lang="ja", base="/ja/", home="/ja/",
        title="ゲストブック · xopen 日本語",
        description="xopen にひとこと残す。挨拶でも、好きな open プロジェクトの紹介でも、ディレクトリに足りないものの指摘でも。",
        skip="コンテンツへスキップ", brand_aria="xopen 日本語ホーム", nav_aria="メインナビ",
        nav_home="索引", nav_radar="レーダー", nav_alts="代替候補", nav_guestbook="ゲストブック", nav_feedback="フィードバック", nav_about="このサイト", nav_privacy="プライバシー",
        cta="提案する", cmd_label="検索", cmd_aria="コマンドパレットを開く", theme_aria="テーマ切り替え",
        eyebrow="ひとこと",
        h1="ひとこと残していく。",
        lead="xopen の公開ウォールです。挨拶でも、好きなプロジェクトの紹介でも、ディレクトリへの異論でも。投稿はすぐ公開されます。",
        compose_title="書いてみる",
        compose_note="名前とリンクは任意。アカウントもメールも不要です。投稿はすぐ表示され、スパムは削除されます。",
        f_name="名前", f_name_ph="匿名",
        f_link="リンク", f_link_ph="サイトや GitHub（任意）",
        f_message="メッセージ", f_message_ph="どこから来ましたか？次に何を扱ってほしいですか？",
        f_submit="ウォールに投稿", f_private="非公開で送る",
        wall_title="ウォール",
        t_sending="送信中…", t_success="投稿しました。ありがとう。",
        t_error="投稿できませんでした。", t_loading="読み込み中…",
        t_empty="まだ投稿がありません。最初の一人になってください。",
        t_count="{n} 件", t_reply="xopen より返信", t_just_now="たった今",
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
        page = TEMPLATE.format(**fields)
        out = ROOT / values["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
