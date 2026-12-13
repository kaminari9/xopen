<div align="center">

<img src="assets/og-default.png" alt="xopen — Everything open, in one atlas." width="760">

# xopen

**Everything open, in one atlas.**  
A curated, trilingual (EN · 中文 · 日本語) directory of the open ecosystem and open-source alternatives — built as a zero-dependency static-site engine with automated discovery and link health checks.

[![Live Site](https://img.shields.io/badge/Live-xopen.io-16140f?style=flat-square)](https://xopen.io)
[![CI](https://github.com/kaminari9/xopen/actions/workflows/ci.yml/badge.svg)](https://github.com/kaminari9/xopen/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Languages](https://img.shields.io/badge/i18n-EN%20%7C%20%E4%B8%AD%E6%96%87%20%7C%20%E6%97%A5%E6%9C%AC%E8%AA%9E-6b5b47?style=flat-square)](https://xopen.io/zh/)

[Live Site](https://xopen.io) · [中文版 README](README.zh-CN.md) · [Open Alternatives](https://xopen.io/alternatives.html) · [Radar](https://xopen.io/radar.html) · [RSS Feed](https://xopen.io/feed.xml) · [Contributing](CONTRIBUTING.md)

</div>

---

## What is xopen?

**xopen** is an open-source collection platform that gathers `Open*` ecosystem projects and practical open-source alternatives in one calm, searchable place — designed to be browsed like a paper-and-ink ledger rather than a noisy feed.

- **Open Family Atlas** (`data/open-family.json`): **45 visible curated projects** (representing **1.66M+ combined GitHub stars**) across 6 domains — `AI`, `Devtools`, `Infra`, `Security`, `Observability`, and `Knowledge` — each with licence, stars, last push activity, and dedicated trilingual project dossiers (`p/<id>.html`).
- **Open Alternatives Matrix** (`data/alternatives.json`): **22 proprietary tools** mapped to **57 open-source replacements**, listing licence, self-hostability, and concise reasons people switch, with dedicated comparison pages (`alternatives/<id>.html`).
- **Public Radar & Health Log**: Automated discovery from GitHub and Hacker News surfaces emerging `Open*` projects into a transparent **Radar** strip (`radar.html`) while checking existing links every 3 days and logging status changes.
- **Strict Trilingual Parity**: Every generated page renders in **English**, **Simplified Chinese (`zh/`)**, and **Japanese (`ja/`)** from the same JSON single source of truth — preventing locale drift by construction.
- **Zero-Dependency Python Engine**: Pure Python 3 standard library (`scripts/`) powers site generation, automated discovery, link health checks, RSS/JSON feeds, and three-way editorial/live data sync.

---

## Architecture

```text
data/
├── open-family.json          # Single source of truth: Open Family entries, Radar queue & health log
└── alternatives.json         # Proprietary-to-open-source replacement matrix

scripts/
├── build_open_family.py      # Renders EN/ZH/JA index, project dossiers (p/), radar, sitemap, RSS & JSON feeds
├── build_alternatives.py     # Renders EN/ZH/JA alternatives index + per-tool comparison pages (alternatives/)
├── open_family_auto_update.py# Keyless GitHub/HN discovery, scoring, link reachability checks & radar promotion
├── sync_open_family.py       # Field-ownership three-way merge (editorial fields vs. automated live stats)
├── make_about_pages.py       # Renders trilingual About / editorial criteria pages
├── make_guestbook_pages.py   # Renders trilingual Guestbook pages
├── make_share_images.py      # Generates Open Graph cards with live counts
└── optimize_brand_logos.py   # Brand logo normalization helper

assets/
├── xopen-ledger.css          # Paper-and-ink design system (light & dark themes)
├── xopen-site.js             # Filtering, shortlist bookmarks, ecosystem map, ⌘K command palette
├── fonts/                    # Self-hosted Newsreader Latin webfonts
├── brands/                   # Curated project marks (98 SVG/PNG assets)
└── featured-on-xopen.svg     # Embeddable README badge for listed projects
```

### How Data Ownership & Automation Work

`xopen` separates **automated ecosystem signals** from **human editorial curation** so unattended updates never clobber hand-edited copy:

1. **Automated Discovery & Health Check** (`scripts/open_family_auto_update.py`):
   - Fetches candidate `Open*` repositories from public GitHub & Hacker News endpoints (supports optional `GITHUB_TOKEN` for higher rate limits).
   - High-signal GitHub repositories (single-word `Open*` name, score ≥ 75, stars ≥ 800, reachable homepage) qualify for the directory; emerging projects land in the public **Radar** queue (up to 8 entries, 60-day window).
   - Checks existing entries for reachability; hides links only after 3 consecutive failures and restores them automatically when reachable again.
   - Refreshes `stars`, `license`, and `pushed` metadata from GitHub.
2. **Three-Way Field Sync** (`scripts/sync_open_family.py`):
   - Merges live-owned operational fields (`radar`, `log`, `hidden`, `fail_count`, `stars`, `license`, `pushed`) with locally maintained editorial fields (`name`, `url`, `logo`, `category`, `i18n`, `repo`).
3. **Deterministic Static Build** (`scripts/build_open_family.py --check`):
   - CI validates JSON integrity and guarantees generated trilingual HTML, `sitemap.xml`, `feed.xml`, and `feed.json` match the data files byte-for-byte.

---

## Quick Start

Requires **Python 3.10+** (no third-party packages required for building the site).

```bash
# 1. Clone the repository
git clone https://github.com/kaminari9/xopen.git
cd xopen

# 2. Verify data & generated pages are in sync
python3 scripts/build_open_family.py --check

# 3. Rebuild all generated pages locally
python3 scripts/build_open_family.py
python3 scripts/build_alternatives.py
python3 scripts/make_about_pages.py
python3 scripts/make_guestbook_pages.py

# 4. Preview locally
python3 -m http.server 8000
# Open http://127.0.0.1:8000/
```

### Dry-Run Automated Discovery

```bash
# Inspect candidate Open* projects without modifying data/open-family.json
python3 scripts/open_family_auto_update.py --root . --dry-run
```

---

## Featured on xopen Badge

If your project is listed in the Open Family directory, you are welcome to embed the badge in your README:

<p>
  <a href="https://xopen.io/"><img src="assets/featured-on-xopen.svg" alt="Featured on xopen" height="36"></a>
</p>

```markdown
[![Featured on xopen](https://xopen.io/assets/featured-on-xopen.svg)](https://xopen.io/open-family.html?q=YourProject)
```

---

## Contributing

Contributions are warmly welcomed — whether you want to suggest a missing `Open*` project, add an open-source alternative, improve Chinese/Japanese translations, or refine the static-site generators.

- **Suggest a project or alternative**: Open an [Issue](https://github.com/kaminari9/xopen/issues/new/choose) using the structured forms.
- **Submit a Pull Request**: Edit `data/open-family.json` or `data/alternatives.json`, rebuild with `scripts/build_*.py`, verify `python3 scripts/build_open_family.py --check`, and open a PR.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for the exact JSON schemas and editorial guidelines.

For maintainer inquiries, corrections, or collaboration, reach out at [i@xopen.io](mailto:i@xopen.io).

---

## License

Released under the [MIT License](LICENSE).  
Third-party project names, trademarks, and brand logos in `assets/brands/` remain the property of their respective owners and are used solely for identification within the directory.
