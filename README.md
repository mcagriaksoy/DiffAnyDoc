# DiffAnyDoc

**Read, align, and understand every change across your documents — 100% offline.**

DiffAnyDoc is a local-first desktop and CLI document intelligence tool for PDF, DOCX, XLSX, scanned pages, images, and source code. It automatically OCRs image-only PDFs, connects moved blocks across pages with numbered arrows, overlays scans in X-Ray mode, and summarizes changes with offline CPU AI models.

Website: **[diffanydoc.com](https://diffanydoc.com)** · Releases: **[GitHub Releases](https://github.com/mcagriaksoy/DiffAnyDoc/releases)**

![DiffAnyDoc v0.7.3 Text & Shift-Arrow View](site/assets/textview.png)

## Features

- **Cross-Format Semantic & Table Diff**: PDF, DOCX, DOC/ODT/RTF, XLSX/XLSM, CSV/TSV, images (PNG/JPG/TIFF/WEBP/BMP), and plain text / source code — parsed into a unified `Document -> Page -> Block` model without lossy format conversion
- **Fast SHA-256 Checksum & Preloading**: Byte-identical files short-circuit in `0 ms`; speculative preloading parses File A in the background while you pick File B
- **Numbered Layout Shift Matching (`#1, #2, #3…`)**: Reordered or shifted text blocks across pages/columns are paired sequentially with position-shift badges (`⇄ Δx/Δy`) and connecting vector arrows instead of false delete/insert pairs, plus a one-click **Ignore layout shifts (Text only)** switch
- **Local AI Document Inspection (`✨ AI`)**: 100% offline CPU semantic analysis powered by **llamafile** and Apache-2.0 GGUF models (**Qwen2.5-0.5B Q2_K · ~215 MB** default, **SmolLM2-135M / 360M / 1.7B**, **Qwen3-0.6B / 1.7B / 4B**, **Qwen2.5-1.5B**, or any custom `.gguf` / OpenAI-compatible local URL) — separates pure layout shifts from real wording/value edits and explains individual rows inline
- **Page & Visual (Pixel) Diff**: Side-by-side rendered pages with a 3-way overlay switch (`Off | Show boxes | Show lines`), pixel-registered bounding boxes, and changed-region navigation
- **X-Ray Vision Overlay**: Pixel-registered composite overlay (`±4 pt` scanner shift compensation) highlighting removed ink in red and added ink in green, plus interactive bounding-box annotations (`Mark on page`)
- **Zero-Config Embedded OCR**: Automatic OCR for image-only/scanned PDFs and images via **RapidOCR** (`rapidocr-onnxruntime`, Apache-2.0) with SHA-256 disk caching
- **Folder Diff & Offline Reports**: Recursive directory tree comparison, side-to-side line/document merging (`→` / `←`), and offline HTML / printable PDF audit reports (including AI semantic summaries)
- **Native Desktop & CLI**: Native desktop window (`pywebview` / GTK / Edge WebView2), file manager context menu integration, and `diff`, `info`, `formats`, `serve`, `desktop`, `select`, `integrate` commands

## Screenshots

### Text & Inline Diff View (`#1, #2` Shift Badges & Merge Arrows)
Side-by-side text and cell-aware comparison with word-level inline highlights, shift badges (`Δy`), per-line merge arrows (`→` / `←`), and a diff minimap scrollbar.

![Text and inline diff view](site/assets/textview.png)

### Pages View (PDF Shift Arrows & Table Cells)
Side-by-side rendered pages with numbered shift badges, connecting dashed arrows across pages, and cell-level spreadsheet/table highlighting.

![PDF pages view with shift arrows](site/assets/pageview.png)

![Spreadsheet and table pages view with cell boxes](site/assets/pageview-table.png)

### X-Ray Vision Overlay
Pixel-registered composite overlay highlighting removed ink in red and added ink in green.

![X-Ray Vision composite overlay](site/assets/xray.png)

### Offline Verification Report
Self-contained HTML/PDF verification report with SHA-256 checksums, page mappings, visual match percentage, and side-by-side differences.

![Offline verification report](site/assets/report.png)

> **For AI Coding Agents (Claude Code, OpenCode, Cursor, etc.):** Read [`AGENTS.md`](AGENTS.md) and [`docs/DESIGN.md`](docs/DESIGN.md) before making changes.

English is the default for the app, CLI messages and reports. Turkish ships as a
second locale and can be selected in the app, or with `--lang tr` /
`DIFFANYDOC_LANG=tr`; the system locale is not used to pick a language.

## Installation

System dependencies (Linux, for the native window):

```bash
sudo apt install python3-gi gir1.2-webkit2-4.1 libgtk-3-0
# optional, for --ocr on scanned PDFs
sudo apt install tesseract-ocr tesseract-ocr-eng
```

Python side — the virtualenv must see system packages so it can load the GTK
bindings:

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -e ".[dev,web,desktop]"
```

> `--system-site-packages` is only needed for the desktop shell on Linux;
> `PyGObject` cannot be built with pip, so the system `python3-gi` is used.
> Server and CLI usage do not need it.

> **Standalone builds.** `python tools/build.py` makes a PyInstaller bundle:
> a portable `.zip` and an Inno Setup installer on Windows (needs `ISCC`), a
> `.tar.gz` and an AppImage on Linux (needs `appimagetool`). Pushing a `v*` tag
> builds all of them plus the sdist/wheel in GitHub Actions. From a source
> checkout, `diffanydoc` is a console script inside the virtualenv.

## Usage

### Desktop

```bash
diffanydoc desktop                                # empty window
diffanydoc desktop old.pdf new.pdf                # compare on launch
diffanydoc desktop old.pdf new.pdf --debug        # webview developer tools
```

### App menu

The **⋯** button in the top right opens the overflow menu. Besides the
comparison actions (report, new comparison) it holds:

- **About DiffAnyDoc** — icon, version and a one-line summary
- **License Agreement** — the full license text in a scrollable dialog
- **Help** (`F1`) — quick start, views, merging, marks and keyboard shortcuts
- **Check for Updates** — asks GitHub for the latest release only when you open
  it, and shows release notes and a download link

These open as in-app modal dialogs rather than a classic menu bar; there is one
toolbar per window, matching the GNOME/libadwaita pattern.

### App icon

`tools/make_icon.py` generates the icon (one document between back/forward
arrows, with a red/green diff line) into SVG, PNG and ICO:

```bash
.venv/bin/python tools/make_icon.py
```

Output goes to `src/diffanydoc/web/static/icon.svg`, `icon.png`,
`icon-32.png` and `icon.ico`. The SVG is the favicon and in-app brand mark, the
PNG is the GTK window icon, and the ICO is used by the Windows build.

### File-manager integration (left/right context menu)

```bash
diffanydoc integrate install      # add "Select as left/right file" entries
diffanydoc integrate uninstall    # remove them
```

The entries hand the chosen file to the running window, or open one if needed:

1. Right-click a file → **Select as left file (DiffAnyDoc)**
2. Right-click another file → **Select as right file (DiffAnyDoc)**

The two files are compared automatically. On Windows this uses per-user registry
entries (no administrator rights); on Windows 11 the entries may appear under
**Show more options**. On Linux the installer writes Nautilus scripts, Nemo
(Cinnamon) actions and a Dolphin/KDE service menu, because there is no
cross-desktop context-menu API. Menu labels follow `--lang`, e.g.
`diffanydoc --lang tr integrate install`.

Restart the file manager once after installing or changing the language:

```bash
nautilus -q        # GNOME Files
nemo -q            # Cinnamon / Nemo, then open a folder again
```

If the entries use a virtualenv Python, keep that virtualenv where it is:
the generated commands point at `<venv>/bin/python`. Re-run
`diffanydoc integrate install` after moving the checkout or the environment.

### Browser (local server / on-prem team use)

```bash
diffanydoc serve --port 8765
# http://127.0.0.1:8765
```

Drop files on either box, or anywhere on the page: two files fill the left
and right side at once, one file goes to the first empty side. After a
comparison the toolbar keeps both files, so:

- **Reload** re-reads both files and re-runs the comparison. In the desktop
  window it picks up changes saved on disk; in a browser the original upload
  is resent, because a web page cannot read the file again.
- **Copy** copies all changes, the left text, the right text, or both sides
  side by side. Changed rows also get a small arrow next to the line number:
  `→` on the left copies that line for the right side, `←` on the right copies
  it for the left side (to the clipboard).

Whitespace-only edits are highlighted in blue instead of the red/green used for
real content changes.

### Command line

```bash
diffanydoc diff a.pdf b.pdf                       # summary in the terminal
diffanydoc diff a.pdf b.pdf --visual              # also compare rendered pixels
diffanydoc diff a.pdf b.pdf --compare-mode text_only  # ignore layout/position shifts
diffanydoc diff a.pdf b.pdf --ai                  # include offline Local AI semantic summary
diffanydoc diff scan_a.pdf scan_b.pdf --ocr       # OCR pages without text
diffanydoc diff scan_a.pdf scan_b.pdf --ocr --ocr-lang tur+eng
diffanydoc diff a.pdf b.pdf -o report.html        # HTML report
diffanydoc diff a.txt b.txt --format json         # machine-readable output
diffanydoc diff a.pdf b.pdf --fail-on-diff        # exit code 1 when different
diffanydoc info document.pdf
diffanydoc formats
diffanydoc select left a.pdf                      # hand a file to the running window
```

`--fail-on-diff` is designed for CI:

```bash
git config diff.diffanydoc.command 'diffanydoc diff --fail-on-diff $2 $5'
```

## Architecture

```
file ──> [adapter] ──> Document IR ──> [diff engine] ──> DiffResult ──> CLI / HTML / API / UI
```

The one rule: **formats are converted into a shared model, not into each other.**
That way a PDF and a DOCX can be compared by the same engine; adding a format
means writing an adapter, not a new diff algorithm.

```
src/diffanydoc/
  core/
    model.py          # Document / Page / Block + DiffResult / Row
    normalize.py      # NFKC, typography, soft hyphen, whitespace normalisation
    ai.py             # Local AI semantic analysis (llamafile + GGUF model manager)
    adapters/         # base.py (registry), pdf.py, docx.py, doc.py, xlsx.py, image.py, text.py,
                      # ooxml.py (shared ZIP/XML helpers, no third-party parser)
    diff/             # align.py (pages), lines.py (lines + inline), engine.py, geometry.py
    render.py         # pdfium & sheet page rasterisation (shared, cached, locked)
    ocr.py            # Embedded RapidOCR + Tesseract fallback + on-disk cache
    visual.py         # pixel comparison, registration, region boxes, X-Ray overlay
    report/           # html.py, pdf.py, json.py
  cli.py              # reference consumer of every feature
  web/                # FastAPI + build-free SPA
  desktop/            # pywebview shell (local API + native window)
```

The engine under `core/` knows nothing about Qt or HTTP, so the CLI, API and
desktop share the same code and the engine is tested separately.

### Diff layers

| Layer | Status | Note |
|---|---|---|
| Byte (sha256) | **done** | fast path for identical files (skips parsing) |
| Structure (docx/xlsx XML, table cells) | **done** | M3, stdlib `zipfile` + `ElementTree` + merged cells |
| Text (line + word) | **done** | M0 |
| Layout Shift Matching (`#1, #2…`) | **done** | Reordered/shifted block pairing, `Δx/Δy` badges & connecting vector arrows |
| Local AI Semantic (`✨ AI`) | **done** | Offline CPU inference (`llamafile` + `Qwen2.5-0.5B Q2_K` default) |
| Page mapping | **done** | LCS + similarity for leftover pages |
| Visual (pixel) | **done** | M2, opt-in in the engine, on by default in the UI (PDF + image) |
| OCR layer | **done** | M4, opt-in, scanned/hybrid PDFs and images |

The visual layer is enabled with `--visual` on the CLI, or by the API
(`"visual": true`, the default). It renders both PDFs at 96 dpi, searches a
±4 pt registration offset, ignores per-pixel differences below 24/255 and
reports changed regions in PDF points. It only runs when both files are PDFs;
`visual.stats` carries `similarity`, `changed_pages`, `changed_pixels` and the
region count, and `visual.pages` carries the boxes for each page.

The OCR layer uses embedded **RapidOCR** (`rapidocr-onnxruntime`, Apache-2.0) by
default (with optional Tesseract fallback via `--ocr-lang` / `DIFFANYDOC_TESSERACT`).
Pages whose extracted text is shorter than 8 non-whitespace characters are rendered
at 300 dpi and passed to OCR; recognised words become normal text blocks with
bounding boxes, so the diff, the viewer rectangles and the HTML report all work
the same way. Results are cached per file hash, page, language and DPI under the
user cache directory (`~/.cache/diffanydoc/ocr` on Linux,
`%LOCALAPPDATA%\DiffAnyDoc\cache\ocr` on Windows,
`~/Library/Caches/DiffAnyDoc/ocr` on macOS). `DIFFANYDOC_CACHE_DIR` changes the
base directory.

## Licensing strategy

Because DiffAnyDoc is distributed as a commercial product, all third-party
dependencies are chosen strictly from **permissive** open-source licences:

| Package | Licence | Use |
|---|---|---|
| `pdfplumber` / `pdfminer.six` | MIT | PDF text + coordinates |
| `pypdfium2` | Apache-2.0 / BSD-3 | PDF rendering & PDF report output |
| `Pillow` | MIT-CMU | images, pixel diff & X-Ray overlay |
| `rapidocr-onnxruntime` | Apache-2.0 | Embedded ONNX OCR engine |
| `llamafile` / `llama.cpp` | Apache-2.0 / MIT | On-demand portable local LLM runtime |
| `Qwen2.5` / `Qwen3` / `SmolLM2` (GGUF) | Apache-2.0 | Optional downloadable local AI models |
| `fastapi` / `uvicorn` | MIT / BSD-3 | Local API server |
| `pywebview` | BSD-3 | Native desktop shell |
| GTK / WebKit2GTK / WebView2 | LGPL / System | OS-provided webview (dynamic linking) |

Deliberately **not used**: PyMuPDF (AGPL), PyQt6 (GPL), Ghostscript (AGPL), or
copyleft wrappers. These would require extra licensing for a closed-source
commercial release.

> **Commercial License**: DiffAnyDoc is Copyright (c) 2026 Mehmet Cagri Aksoy (`mcagriaksoy`) and distributed under a proprietary Commercial End User License Agreement (EULA). All bundled or optionally downloaded third-party components use approved permissive open-source licenses (MIT, Apache-2.0, BSD-3, ISC, PSF). See [`LICENSE`](LICENSE), [`EULA.md`](EULA.md), [`PRIVACY.md`](PRIVACY.md), [`NOTICE`](NOTICE), and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Roadmap

- **M0 — engine + CLI** ✅ IR, PDF/text adapters, line + inline diff, HTML/JSON report
- **M1 — viewer** ✅ web UI + native window, change boxes on PDF pages
- **M2 — visual diff** ✅ page-render comparison, tolerance, registration, X-Ray overlay
- **M3 — DOCX/XLSX/Legacy** ✅ structural diff, table-cell alignment, `.doc`/`.odt`/`.rtf`
- **M4 — OCR & Local AI** ✅ embedded RapidOCR + offline Local AI semantic analysis (`llamafile` + GGUF)
- **M5 — distribution & commercial readiness** ✅ PyInstaller builds (Windows `.zip` + installer, Linux `.tar.gz` + AppImage), update check, Commercial EULA, Privacy Policy, and Third-Party Notices

## Tests

```bash
pytest
```

Test fixtures generate the documents at runtime (`tests/pdfgen.py`,
`tests/docxgen.py`, `tests/xlsxgen.py`); no binaries are kept in the repository.
Files under `samples/` are there for manual testing.

## Known limitations

- DOCX/XLSX are read without layout information: page breaks come from explicit
  breaks only, merged cells keep their top-left value, and comments, tracked
  change markup and embedded objects are ignored.
- Scanned PDFs and images are OCR'd automatically via embedded RapidOCR,
  though OCR accuracy still depends on scan quality and handwriting is not
  supported.
- Line-based alignment can be noisy when paragraphs are reflowed.
- Borderless (whitespace-aligned) PDF tables are read as lines of text; ruled PDF,
  DOCX and XLSX tables get full row and cell alignment.
