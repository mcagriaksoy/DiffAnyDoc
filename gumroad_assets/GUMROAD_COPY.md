# DiffAnyDoc — Gumroad Product Copy & Setup Checklist

## Product Name
**DiffAnyDoc Pro — 100% Offline Document Comparison**

## Short Summary (Tagline)
Compare PDF, Word (.docx), Excel (.xlsx), scanned documents, and code side by side — 100% offline with zero uploads, X-Ray visual diff, Word Track Changes export, and optional local AI.

## Suggested Tiers (Gumroad Variants or Separate Products)
| Variant / Slug | Price | Notes |
| --- | --- | --- |
| `annual` (Pro Annual) | **$29 / year** | Personal or business use; anchors Lifetime |
| `lifetime` (Pro Lifetime) | **$49 one-time** | Recommended "Best Value" — personal or business use, pay once, own forever |

> Keep Gumroad's built-in "License key" toggle **OFF**. Your Cloudflare Worker (`DiffAnyDoc_Keys/cloudflare-worker/worker.js`) listens to Gumroad Ping and emails a signed offline `DADC-...` Ed25519 key automatically via Resend.

## Product Description (Copy & Paste)

Stop uploading confidential contracts, invoices, and specs to cloud diff tools.

**DiffAnyDoc** compares any combination of **PDF, DOCX, DOC, ODT, RTF, XLSX, CSV, scanned images, and source code** directly on your computer — **100% offline, zero telemetry, zero accounts**.

### What You Unlock with Pro
- **X-Ray Visual Overlay**: Pixel-registered scan diffing highlights removed ink in red and added ink in green, compensating for scanner shift.
- **Unlimited Built-In OCR**: Powered by embedded RapidOCR (ONNX) — reads scanned PDFs automatically with no Tesseract setup.
- **PDF Audit Reports (SHA-256)**: Printable, tamper-evident executive reports ready for legal, compliance, and finance review.
- **Word Track Changes (`.docx`) Redline**: Export native `<w:del>` / `<w:ins>` revisions directly into Word and LibreOffice.
- **3-Way Comparison**: Merge Left and Right against a common Base document with conflict detection.
- **Folder Diff CSV Export**: Batch-compare directories with similarity percentages and risk summaries.
- **Offline Local AI Analysis**: Optional on-device semantic summaries and paragraph matching via llamafile + Apache-2.0 GGUF models.

### How Activation Works (100% Offline)
1. After purchase, you immediately receive an email with your signed **`DADC-...`** license key.
2. Open DiffAnyDoc and press **`Ctrl + ,`** (Menu → **Settings**).
3. Paste your key under **License** and click **Activate**. No internet check or login ever happens.

### Platforms
- Windows 10/11 (x64 Installer + Portable `.exe`/`.zip`)
- Linux x86_64 (AppImage + `.tar.gz`)
- macOS (`.dmg` via release pipeline)

### License Notes
- Personal & commercial use permitted under the DiffAnyDoc EULA.
- Questions, invoices, or volume licensing? Email **contact@diffanydoc.com**.

## Suggested Gumroad Tags
`pdf compare`, `document diff`, `offline`, `privacy`, `docx redline`, `legal tech`, `accounting`, `windows`, `linux`, `productivity`

## Visual Assets in This Folder
- `cover.png` — Gumroad 16:9 product cover
- `thumbnail.png` — Gumroad 1:1 square thumbnail
