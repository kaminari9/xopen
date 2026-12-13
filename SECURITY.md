# Security Policy

## Scope

This repository contains the open-source datasets, Python static-site generators, automated discovery/health-check scripts, and frontend assets for [xopen.io](https://xopen.io).

Security issues in scope include:

- HTML / XSS injection vectors in static-site generators (`scripts/build_*.py`, `scripts/make_*.py`) or frontend scripts (`assets/xopen-site.js`)
- Unsafe URL handling or SSRF/redirect issues in `scripts/open_family_auto_update.py`
- Malicious, hijacked, or phishing links listed in `data/open-family.json` or `data/alternatives.json`
- Supply-chain or workflow permission issues in `.github/workflows/`

## Reporting a Vulnerability

Please **do not** open a public issue for security vulnerabilities.

Instead, report privately via **GitHub Security Advisories** ("Report a vulnerability" under the Security tab of `kaminari9/xopen`) or email [i@xopen.io](mailto:i@xopen.io).

We aim to acknowledge reports within **72 hours** and publish a fix promptly once verified.
