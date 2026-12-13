# Contributing to xopen

Thank you for helping grow **xopen**! Because `xopen` is a single-source-of-truth static atlas, all directory updates flow through structured JSON files and deterministic Python builders.

## Ways to Contribute

1. **Suggest an `Open*` project** for the Open Family directory (`data/open-family.json`).
2. **Add or refine an open-source alternative** in the Alternatives matrix (`data/alternatives.json`).
3. **Improve translations** across English (`en`), Simplified Chinese (`zh`), and Japanese (`ja`).
4. **Enhance the Python builders, discovery heuristics, or ledger UI** (`scripts/`, `assets/`).

---

## Adding an Open Family Entry

Edit `data/open-family.json` and append an entry to `"entries"`:

```json
{
  "id": "openexample",
  "name": "OpenExample",
  "url": "https://openexample.org",
  "repo": "org/openexample",
  "logo": "/assets/brands/openexample.svg",
  "logo_bg": "dark",
  "category": "devtools",
  "source": "curated",
  "auto": false,
  "added": "2026-12-13",
  "i18n": {
    "en": {
      "desc": "Concise, neutral one-sentence description of what it does.",
      "chips": ["cli", "automation"]
    },
    "zh": {
      "desc": "简洁中立的一句话说明它解决什么问题。",
      "chips": ["命令行", "自动化"]
    },
    "ja": {
      "desc": "プロジェクトの役割を簡潔かつ中立に説明する一文。",
      "chips": ["CLI", "自動化"]
    }
  }
}
```

### Field Notes

- `id`: Lowercase alphanumeric slug (`[a-z0-9-]+`), unique across `entries`.
- `category`: Must be one of `ai`, `devtools`, `infra`, `security`, `observability`, `knowledge`.
- `repo`: Optional `owner/name` on GitHub. Used by `open_family_auto_update.py` to refresh licence, stars, and last push date.
- `logo_bg`: Set `"dark"` if the brand mark is light/white and needs a dark tile to stay legible in light mode.
- `i18n`: Always provide `en` and `zh` (and `ja` when possible; Japanese falls back gracefully if omitted, though full parity is preferred).
- **Editorial tone**: Keep descriptions informative, concise, and non-judgmental. `xopen` is a collection platform for discovery, not a gatekeeper.

---

## Adding an Open Alternative

Edit `data/alternatives.json` and add or update an item under `"items"`:

```json
{
  "id": "example-saas",
  "proprietary": "Example SaaS",
  "category": "devtools",
  "intent": {
    "en": "what job the proprietary tool does",
    "zh": "这款闭源工具的核心用途",
    "ja": "商用ツールの主な用途"
  },
  "why": {
    "en": "Why teams look for an open-source replacement.",
    "zh": "团队选择开源替代方案的典型原因。"
  },
  "alternatives": [
    {
      "name": "OpenReplacement",
      "url": "https://openreplacement.dev",
      "license": "MIT",
      "self_host": true,
      "note": {
        "en": "What makes this replacement stand out.",
        "zh": "这款开源替代方案的核心特点。"
      }
    }
  ]
}
```

---

## Local Verification (Required Before Opening a PR)

Never hand-edit generated HTML files (`index.html`, `open-family.html`, `radar.html`, `p/*.html`, `alternatives.html`, `alternatives/*.html`, `about.html`, `guestbook.html`, or their `zh/` and `ja/` counterparts). Instead, edit JSON or generator scripts and rebuild:

```bash
python3 scripts/build_open_family.py
python3 scripts/build_alternatives.py
python3 scripts/make_about_pages.py
python3 scripts/make_guestbook_pages.py

# Must exit 0 before committing
python3 scripts/build_open_family.py --check
```

GitHub Actions CI runs the same `--check` verification and JSON schema validation on every pull request.
