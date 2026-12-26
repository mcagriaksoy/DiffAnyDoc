<div align="center">
  <img src="src/diffanydoc/web/static/icon.png" alt="DiffAnyDoc Icon" width="84" height="84" />

  <h1>DiffAnyDoc</h1>

  <p><strong>Compare any document side by side — 100% offline.</strong><br />
  PDF · Word · Excel · Scans · Images · Code</p>

  <p>
    <a href="https://github.com/mcagriaksoy/DiffAnyDoc/actions/workflows/release.yml">
      <img src="https://github.com/mcagriaksoy/DiffAnyDoc/actions/workflows/release.yml/badge.svg" alt="Release CI" />
    </a>
    <a href="https://github.com/mcagriaksoy/DiffAnyDoc/releases/latest">
      <img src="https://img.shields.io/github/v/release/mcagriaksoy/DiffAnyDoc?label=release" alt="Latest Release" />
    </a>
    <a href="https://pypi.org/project/diffanydoc/">
      <img src="https://img.shields.io/pypi/v/diffanydoc?label=pypi" alt="PyPI" />
    </a>
    <a href="https://github.com/mcagriaksoy/DiffAnyDoc/stargazers">
      <img src="https://img.shields.io/github/stars/mcagriaksoy/DiffAnyDoc?style=flat" alt="GitHub Stars" />
    </a>
    <img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-blue" alt="Platforms" />
    <img src="https://img.shields.io/badge/privacy-100%25%20offline-success" alt="100% Offline" />
  </p>

  <p>
    <a href="https://diffanydoc.com">Website</a> ·
    <a href="https://github.com/mcagriaksoy/DiffAnyDoc/releases/latest">Download</a> ·
    <a href="https://diffanydoc.com/#pricing">Pro Pricing</a> ·
    <a href="CHANGELOG.md">Changelog</a> ·
    <a href="https://github.com/mcagriaksoy/DiffAnyDoc/issues">Issues</a>
  </p>
</div>

---

![DiffAnyDoc UI](site/assets/textview.png)

## Why DiffAnyDoc?

- **100% Offline & Private** — Zero uploads, zero telemetry, zero accounts. Everything runs on your machine.
- **Cross-Format Comparison** — Compare PDF, `.docx`, `.doc`, `.odt`, `.rtf`, `.xlsx`, `.csv`, scanned images, and code directly (even mixed formats like Word vs. PDF).
- **Unified Pages & Diff View** — Side-by-side rendered pages, thumbnails, word-level inline highlights, and interactive merge arrows (`→` / `←`).
- **Built-In OCR** — Automatic embedded RapidOCR for scanned PDFs and images with SHA-256 disk caching.
- **X-Ray & Local AI (Pro)** — Pixel-registered scan overlay (`±4 pt` shift alignment), PDF SHA-256 audit reports, Word Track Changes (`.docx`), 3-way diff, and offline CPU AI summaries.

## Download & Install

### Desktop App (Windows · Linux · macOS)
Download the latest installer or portable build from **[GitHub Releases](https://github.com/mcagriaksoy/DiffAnyDoc/releases/latest)**:
- **Windows:** Installer (`.exe`) & Portable (`.zip`)
- **Linux:** AppImage & `.tar.gz`
- **macOS:** `.dmg`

### Python / CLI (Free Edition)
```bash
pip install diffanydoc
```
> The PyPI package ships the Free edition (core comparison, CLI, HTML report, and basic OCR). Pro features are included in the desktop app via an offline Ed25519 license key (`https://diffanydoc.com/#pricing`).

## Quick Usage

```bash
diffanydoc desktop                       # Open the desktop app
diffanydoc desktop old.pdf new.pdf       # Compare two files on launch
diffanydoc diff old.docx new.docx        # Print diff in terminal
diffanydoc serve --port 8765             # Run local web UI in browser
```

## Free vs. Pro

| Feature | Free (`$0`) | Pro (`$29/yr` or `$49 lifetime`) |
| --- | :---: | :---: |
| PDF, Word, Excel, CSV, Text & Code diff | ✅ | ✅ |
| Unified Pages & Diff + inline merge | ✅ | ✅ |
| HTML report & basic OCR | ✅ | ✅ |
| X-Ray visual overlay & unlimited OCR | — | ✅ |
| PDF audit report (SHA-256) | — | ✅ |
| Word Track Changes (`.docx`) export | — | ✅ |
| 3-Way diff & Folder CSV export | — | ✅ |
| Offline Local AI analysis | — | ✅ |

## Screenshots

| Pages View (PDF & Tables) | X-Ray Visual Overlay |
| :---: | :---: |
| ![Pages view](site/assets/pageview.png) | ![X-Ray overlay](site/assets/xray.png) |

| Table Cell Comparison | Offline Audit Report |
| :---: | :---: |
| ![Table view](site/assets/pageview-table.png) | ![Report](site/assets/report.png) |

## Languages

English (default) and Turkish (`--lang tr` or in **Settings → Language**).

## Documentation & License

- **License:** Proprietary / Commercial — see [`LICENSE`](LICENSE) and [`EULA.md`](EULA.md)
- **Privacy:** [`PRIVACY.md`](PRIVACY.md) · **Third-Party Notices:** [`NOTICE`](NOTICE)
- **Contributors / AI Agents:** See [`AGENTS.md`](AGENTS.md) and [`docs/DESIGN.md`](docs/DESIGN.md)
