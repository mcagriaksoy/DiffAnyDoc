"""Local HTTP API and web UI (FastAPI + static SPA).

The UI talks only to this API, so a React/Electron shell can replace the
frontend later without touching the engine.
"""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
import uuid
import zipfile
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .. import __version__
from ..core.adapters import AdapterError, supported_extensions
from ..core.diff import DiffOptions, change_rects, compare, file_sha256, preload_document
from ..core.diff.three_way import compare_three_way
from ..core.folder import compare_folders
from ..core.inspect_meta import compare_metadata_and_hidden
from ..core.model import DiffResult
from ..core.ocr import OcrError, available as ocr_available, installed_languages
from ..core.render import is_renderable_path, render_page_png
from ..core.report.docx_redline import render_redline_docx
from ..core.report.html import render_html
from ..core.report.json import result_to_dict
from ..core.report.pdf import render_pdf
from ..core.visual import render_xray_page_png
from ..i18n import available_languages, resolve_language, strings
from ..system import accent_color
from . import STATIC_DIR

# FastAPI is an optional extra (``pip install 'diffanydoc[web]'``). Importing
# this module without it raises ImportError, which the CLI turns into a hint.
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

MAX_COMPARISONS = 16


@dataclass
class Comparison:
    id: str
    directory: Path
    left: Path
    right: Path
    result: DiffResult
    payload: dict[str, Any]
    created: datetime = field(default_factory=datetime.now)


_COMPARISONS: "OrderedDict[str, Comparison]" = OrderedDict()
_XRAY_CACHE: "OrderedDict[tuple[str, int, int, int], bytes]" = OrderedDict()
_XRAY_CACHE_LIMIT = 64


# --------------------------------------------------------------------------- #
# Application factory
# --------------------------------------------------------------------------- #


def create_app() -> FastAPI:
    app = FastAPI(
        title="DiffAnyDoc",
        version=__version__,
        description="Compare documents side by side.",
    )
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        return HTMLResponse((STATIC_DIR / "index.html").read_text(encoding="utf-8"))

    @app.get("/tr", response_class=HTMLResponse)
    @app.get("/tr/", response_class=HTMLResponse)
    def index_tr() -> HTMLResponse:
        html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
        tr_title = "DiffAnyDoc — PDF, Word, Excel ve Metin Karşılaştırma Aracı"
        tr_desc = (
            "PDF, DOCX, XLSX ve metin belgelerini yan yana karşılaştırın. "
            "Tamamen bilgisayarınızda çalışır; hiçbir veri sunucuya yüklenmez."
        )
        html = html.replace('<html lang="en">', '<html lang="tr">', 1)
        html = html.replace("<title>DiffAnyDoc</title>", f"<title>{tr_title}</title>", 1)
        html = html.replace(
            'content="Compare PDF, DOCX, XLSX and text documents side by side. Runs entirely on your machine."',
            f'content="{tr_desc}"',
        )
        html = html.replace(
            'content="DiffAnyDoc — Compare Any Document Side by Side"',
            f'content="{tr_title}"',
            1,
        )
        html = html.replace(
            'data-i18n="upload.title">Compare two documents</h2>',
            'data-i18n="upload.title">İki belgeyi karşılaştırın</h2>',
            1,
        )
        html = html.replace(
            'data-i18n="upload.subtitle">Drag and drop your files, or click to choose. Everything runs on your machine; nothing is uploaded.</p>',
            'data-i18n="upload.subtitle">Dosyalarınızı sürükleyip bırakın veya seçmek için tıklayın. Her şey bilgisayarınızda çalışır; hiçbir şey yüklenmez.</p>',
            1,
        )
        return HTMLResponse(html)

    @app.get("/robots.txt", response_class=PlainTextResponse)
    def robots_txt(request: Request) -> PlainTextResponse:
        base = str(request.base_url).rstrip("/")
        return PlainTextResponse(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")

    @app.get("/sitemap.xml")
    def sitemap_xml(request: Request) -> Response:
        base = str(request.base_url).rstrip("/")
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
            ' xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            "  <url>\n"
            f"    <loc>{base}/</loc>\n"
            f'    <xhtml:link rel="alternate" hreflang="en" href="{base}/"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="tr" href="{base}/tr"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="x-default" href="{base}/"/>\n'
            "  </url>\n"
            "  <url>\n"
            f"    <loc>{base}/tr</loc>\n"
            f'    <xhtml:link rel="alternate" hreflang="en" href="{base}/"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="tr" href="{base}/tr"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="x-default" href="{base}/"/>\n'
            "  </url>\n"
            "</urlset>\n"
        )
        return Response(content=xml, media_type="application/xml")

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {"ok": True, "version": __version__}

    @app.get("/api/formats")
    def formats() -> dict[str, Any]:
        return {"extensions": supported_extensions()}

    @app.get("/api/updates")
    def updates() -> dict[str, Any]:
        from ..updates import check_for_updates

        return check_for_updates().as_dict()

    @app.get("/api/ocr/status")
    def ocr_status() -> dict[str, Any]:
        return {
            "available": ocr_available(),
            "languages": installed_languages(),
        }

    @app.get("/api/ai/status")
    def ai_status_endpoint() -> dict[str, Any]:
        from ..core.ai import get_status

        return get_status()

    @app.post("/api/ai/config")
    def ai_config_endpoint(body: dict[str, Any]) -> dict[str, Any]:
        from ..core.ai import get_status, load_config, save_config, stop_server
        from ..licensing import require_pro

        require_pro("local_ai")

        cfg = load_config()
        if "preset" in body:
            cfg.preset = str(body["preset"] or "qwen-0.5b-q2")
        if "domain" in body:
            from ..core.ai import DOMAIN_PROFILES

            dom = str(body["domain"] or "general").strip().lower()
            if dom in DOMAIN_PROFILES:
                cfg.domain = dom
        if "custom_endpoint" in body or "custom_endpoint_url" in body:
            cfg.custom_endpoint = str(
                body.get("custom_endpoint") or body.get("custom_endpoint_url") or ""
            ).strip()
        if "custom_model" in body or "custom_model_path" in body or "custom_model_name" in body:
            cfg.custom_model = str(
                body.get("custom_model")
                or body.get("custom_model_path")
                or body.get("custom_model_name")
                or ""
            ).strip()
        save_config(cfg)
        stop_server()
        return get_status()

    @app.post("/api/ai/download")
    def ai_download_endpoint(body: dict[str, Any]) -> dict[str, Any]:
        from ..core.ai import AiError, cancel_download, get_status, start_download
        from ..licensing import require_pro

        require_pro("local_ai")

        action = str(body.get("action") or "start")
        if action == "cancel":
            cancel_download()
            return get_status()
        preset = str(body.get("preset") or "qwen-0.5b-q2")
        try:
            start_download(preset=preset)
            return get_status()
        except AiError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/semantic/status")
    def semantic_status_endpoint() -> dict[str, Any]:
        from ..core.semantic import get_semantic_status

        return get_semantic_status()

    @app.post("/api/semantic/config")
    def semantic_config_endpoint(body: dict[str, Any]) -> dict[str, Any]:
        from ..core.semantic import get_semantic_status, save_semantic_config

        model_id = str(body.get("model_id") or "").strip() or None
        enabled = bool(body["enabled"]) if "enabled" in body else None
        try:
            save_semantic_config(model_id=model_id, enabled=enabled)
            return get_semantic_status()
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/semantic/download")
    def semantic_download_endpoint(body: dict[str, Any] | None = None) -> dict[str, Any]:
        from ..core.semantic import (
            cancel_semantic_download,
            get_semantic_status,
            start_semantic_download,
        )

        payload = body or {}
        action = str(payload.get("action") or "start")
        if action == "cancel":
            cancel_semantic_download()
            return get_semantic_status()
        model_id = str(payload.get("model_id") or "").strip() or None
        try:
            start_semantic_download(model_id=model_id)
            return get_semantic_status()
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/integrate/status")
    def integrate_status() -> dict[str, Any]:
        from .. import integrate

        pending = integrate.get_pending_selection()
        return {
            "supported": sys.platform in ("win32", "linux") or sys.platform.startswith("linux"),
            "installed": integrate.is_installed(),
            "pending": str(pending) if pending else None,
            "pending_name": pending.name if pending else None,
        }

    @app.post("/api/integrate")
    def integrate_action(body: dict[str, Any]) -> dict[str, Any]:
        from .. import integrate

        action = str(body.get("action", "install"))
        language = str(body.get("language", "en"))
        try:
            if action == "install":
                items = integrate.install(language)
            elif action == "clear_pending":
                integrate.clear_pending_selection(language)
                items = []
            else:
                items = integrate.uninstall(language)
            pending = integrate.get_pending_selection()
            return {
                "success": True,
                "action": action,
                "installed": integrate.is_installed(),
                "items": items,
                "pending": str(pending) if pending else None,
                "pending_name": pending.name if pending else None,
            }
        except Exception as exc:
            return {"success": False, "error": str(exc), "installed": integrate.is_installed()}

    @app.post("/api/checksum")
    def checksum_paths(body: dict[str, Any]) -> JSONResponse:
        left_path = Path(str(body.get("left", ""))).expanduser()
        right_path = Path(str(body.get("right", ""))).expanduser()
        if not left_path.is_file() or not right_path.is_file():
            raise HTTPException(status_code=400, detail="both files must exist")
        left_hash = file_sha256(left_path)
        right_hash = file_sha256(right_path)
        return JSONResponse(
            {
                "left_sha256": left_hash,
                "right_sha256": right_hash,
                "byte_identical": left_hash == right_hash,
            }
        )

    @app.post("/api/preload-path")
    def preload_path_endpoint(body: dict[str, Any]) -> JSONResponse:
        path = Path(str(body.get("path", ""))).expanduser()
        if not path.is_file():
            raise HTTPException(status_code=400, detail="file must exist")
        other_sha = str(body.get("other_sha256") or "")
        digest = file_sha256(path)
        if other_sha and digest == other_sha:
            return JSONResponse(
                {
                    "sha256": digest,
                    "byte_identical": True,
                    "skipped_parse": True,
                }
            )
        ocr = bool(body.get("ocr", True))
        ocr_lang = str(body.get("ocr_language") or "tur+eng")
        digest, doc, _ = preload_document(path, ocr=ocr, ocr_language=ocr_lang)
        return JSONResponse(
            {
                "sha256": digest,
                "kind": doc.kind,
                "pages": len(doc.pages),
                "byte_identical": False,
                "skipped_parse": False,
            }
        )

    @app.post("/api/preload")
    def preload_upload_endpoint(
        file: UploadFile = File(...),
        other_sha256: str = Form(""),
        ocr: bool = Form(True),
        ocr_language: str = Form("tur+eng"),
        numeric_tolerance: float | None = Form(None),
        ignore_headers_footers: bool = Form(False),
        compare_mode: str = Form("strict"),
        semantic_match: bool = Form(True),
    ) -> JSONResponse:
        directory = Path(tempfile.mkdtemp(prefix="diffanydoc-pre-"))
        try:
            stored = _store_upload(file, directory, "preload")
            digest = file_sha256(stored)
            if other_sha256 and digest == other_sha256:
                return JSONResponse(
                    {
                        "sha256": digest,
                        "byte_identical": True,
                        "skipped_parse": True,
                    }
                )
            digest, doc, _ = preload_document(stored, ocr=ocr, ocr_language=ocr_language)
            return JSONResponse(
                {
                    "sha256": digest,
                    "kind": doc.kind,
                    "pages": len(doc.pages),
                    "byte_identical": False,
                    "skipped_parse": False,
                }
            )
        finally:
            shutil.rmtree(directory, ignore_errors=True)

    @app.get("/api/history")
    def history_list() -> dict[str, Any]:
        from .. import history

        return {"entries": history.load()}

    @app.post("/api/history")
    def history_add(body: dict[str, Any]) -> dict[str, Any]:
        from .. import history

        sim = body.get("similarity")
        entries = history.add(
            str(body.get("left_name") or ""),
            str(body.get("right_name") or ""),
            body.get("left_path"),
            body.get("right_path"),
            float(sim) if isinstance(sim, (int, float)) else None,
        )
        return {"entries": entries}

    @app.delete("/api/history")
    def history_clear() -> dict[str, Any]:
        from .. import history

        return {"entries": history.clear()}

    @app.delete("/api/history/{entry_id}")
    def history_remove(entry_id: str) -> dict[str, Any]:
        from .. import history

        return {"entries": history.remove(entry_id)}

    @app.get("/api/license/status")
    def license_status() -> dict[str, Any]:
        from ..licensing import get_license_status

        return get_license_status()

    @app.post("/api/license/activate")
    def license_activate(body: dict[str, Any]) -> JSONResponse:
        from ..licensing import get_license_manager

        raw = str(body.get("key") or body.get("path") or "").strip()
        ok, msg, info = get_license_manager().activate(raw)
        if not ok:
            return JSONResponse({"ok": False, "message": msg, "status": info}, status_code=400)
        return JSONResponse({"ok": True, "message": msg, "status": info})

    @app.delete("/api/license")
    def license_deactivate() -> dict[str, Any]:
        from ..licensing import get_license_manager

        return {"ok": True, "status": get_license_manager().deactivate()}

    @app.get("/api/system/theme")
    def system_theme() -> dict[str, Any]:
        return {"accent": accent_color(), "platform": sys.platform}

    @app.get("/api/i18n/languages")
    def languages() -> dict[str, Any]:
        return {
            "languages": available_languages(),
            "default": resolve_language(None),
        }

    @app.get("/api/i18n/{language}")
    def i18n_catalog(language: str) -> dict[str, Any]:
        lang = resolve_language(language)
        return {"language": lang, "strings": strings(lang)}

    @app.post("/api/compare")
    def compare_uploads(
        left: UploadFile | None = File(None),
        right: UploadFile | None = File(None),
        left_path: str | None = Form(None),
        right_path: str | None = Form(None),
        context: int = Form(3),
        case_sensitive: bool = Form(True),
        collapse_whitespace: bool = Form(True),
        compare_formatting: bool = Form(False),
        fold_equal: bool = Form(False),
        visual: bool = Form(True),
        ocr: bool = Form(True),
        ocr_language: str = Form("tur+eng"),
        numeric_tolerance: float | None = Form(None),
        ignore_headers_footers: bool = Form(False),
        compare_mode: str = Form("strict"),
        semantic_match: bool = Form(True),
    ) -> JSONResponse:
        directory = Path(tempfile.mkdtemp(prefix="diffanydoc-"))
        try:
            if left_path and Path(left_path).is_file():
                resolved_left = Path(left_path).resolve()
            elif left is not None:
                resolved_left = _store_upload(left, directory, "left")
            else:
                raise HTTPException(status_code=400, detail="left file or left_path required")

            if right_path and Path(right_path).is_file():
                resolved_right = Path(right_path).resolve()
            elif right is not None:
                resolved_right = _store_upload(right, directory, "right")
            else:
                raise HTTPException(status_code=400, detail="right file or right_path required")

            comparison = _run_compare(
                resolved_left,
                resolved_right,
                directory,
                context,
                case_sensitive,
                fold_equal,
                collapse_whitespace,
                visual,
                ocr,
                ocr_language,
                compare_formatting,
                numeric_tolerance,
                ignore_headers_footers,
                compare_mode,
                semantic_match=semantic_match,
            )
        except Exception:
            shutil.rmtree(directory, ignore_errors=True)
            raise
        return JSONResponse(_summary(comparison))

    @app.post("/api/compare-paths")
    def compare_paths(body: dict[str, Any]) -> JSONResponse:
        left_path = Path(str(body.get("left", ""))).expanduser()
        right_path = Path(str(body.get("right", ""))).expanduser()
        if not left_path.is_file() or not right_path.is_file():
            raise HTTPException(status_code=400, detail="both files must exist")
        comparison = _run_compare(
            left_path,
            right_path,
            None,
            int(body.get("context", 3)),
            bool(body.get("case_sensitive", True)),
            bool(body.get("fold_equal", False)),
            bool(body.get("collapse_whitespace", True)),
            bool(body.get("visual", True)),
            bool(body.get("ocr", True)),
            str(body.get("ocr_language") or "tur+eng"),
            bool(body.get("compare_formatting", False)),
            float(body["numeric_tolerance"]) if body.get("numeric_tolerance") is not None else None,
            bool(body.get("ignore_headers_footers", False)),
            str(body.get("compare_mode", "strict")),
            semantic_match=bool(body.get("semantic_match", True)),
        )
        return JSONResponse(_summary(comparison))

    @app.post("/api/compare-directories")
    def compare_directories_endpoint(body: dict[str, Any]) -> JSONResponse:
        left = str(body.get("left", "")).strip()
        right = str(body.get("right", "")).strip()
        if not left or not right:
            raise HTTPException(status_code=400, detail="both left and right directory paths required")
        l_path = Path(left).expanduser().resolve()
        r_path = Path(right).expanduser().resolve()
        if not l_path.is_dir() or not r_path.is_dir():
            raise HTTPException(status_code=400, detail="both paths must be existing directories")
        try:
            diff_res = compare_folders(l_path, r_path)
            return JSONResponse(diff_res.as_dict())
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc))

    @app.post("/api/compare-directories/csv")
    def compare_directories_csv_endpoint(body: dict[str, Any]) -> Response:
        import csv
        import io
        from ..licensing import require_pro

        require_pro("folder_csv")

        left = str(body.get("left", "")).strip()
        right = str(body.get("right", "")).strip()
        if not left or not right:
            raise HTTPException(status_code=400, detail="both left and right directory paths required")
        l_path = Path(left).expanduser().resolve()
        r_path = Path(right).expanduser().resolve()
        if not l_path.is_dir() or not r_path.is_dir():
            raise HTTPException(status_code=400, detail="both paths must be existing directories")
        diff_res = compare_folders(l_path, r_path)
        detailed = bool(body.get("detailed", False))
        buf = io.StringIO()
        writer = csv.writer(buf)
        if detailed:
            writer.writerow(
                ["status", "rel_path", "similarity_pct", "added", "removed", "changed", "left_size", "right_size"]
            )
            for item in diff_res.items:
                sim, add, rem, chg = "", "", "", ""
                if item.status == "identical":
                    sim, add, rem, chg = "100.0", "0", "0", "0"
                elif item.status == "modified":
                    try:
                        res = compare(l_path / item.rel_path, r_path / item.rel_path)
                        sim = f"{res.stats.similarity * 100:.1f}"
                        add = str(res.stats.added)
                        rem = str(res.stats.removed)
                        chg = str(res.stats.changed)
                    except Exception:
                        pass
                writer.writerow(
                    [
                        item.status,
                        item.rel_path,
                        sim,
                        add,
                        rem,
                        chg,
                        item.left_size or "",
                        item.right_size or "",
                    ]
                )
        else:
            writer.writerow(["status", "rel_path", "left_size", "right_size"])
            for item in diff_res.items:
                writer.writerow([item.status, item.rel_path, item.left_size or "", item.right_size or ""])
        return Response(
            content=buf.getvalue().encode("utf-8"),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="folder-diff.csv"'},
        )

    @app.get("/api/compare/{comparison_id}")
    def get_comparison(comparison_id: str) -> JSONResponse:
        return JSONResponse(_get(comparison_id).payload)

    @app.post("/api/compare/{comparison_id}/recompare")
    def recompare_existing(comparison_id: str, body: dict[str, Any]) -> JSONResponse:
        existing = _get(comparison_id)
        if not existing.left.is_file() or not existing.right.is_file():
            raise HTTPException(status_code=404, detail="source files no longer available")
        prev_opts = existing.result.options or {}
        tol_raw = body.get("numeric_tolerance", prev_opts.get("numeric_tolerance"))
        numeric_tolerance = float(tol_raw) if tol_raw is not None else None
        updated = _run_compare(
            existing.left,
            existing.right,
            None,
            int(body.get("context", prev_opts.get("context", 3))),
            bool(body.get("case_sensitive", prev_opts.get("case_sensitive", True))),
            bool(body.get("fold_equal", prev_opts.get("fold_equal", False))),
            bool(body.get("collapse_whitespace", prev_opts.get("collapse_whitespace", True))),
            bool(body.get("visual", prev_opts.get("visual", True))),
            bool(body.get("ocr", prev_opts.get("ocr", True))),
            str(body.get("ocr_language") or prev_opts.get("ocr_language") or "tur+eng"),
            bool(body.get("compare_formatting", prev_opts.get("compare_formatting", False))),
            numeric_tolerance,
            bool(body.get("ignore_headers_footers", prev_opts.get("ignore_headers_footers", False))),
            str(body.get("compare_mode", prev_opts.get("compare_mode", "strict"))),
            semantic_match=bool(body.get("semantic_match", prev_opts.get("semantic_match", True))),
            existing_id=existing.id,
            existing_dir=existing.directory,
        )
        return JSONResponse(_summary(updated))

    @app.post("/api/compare/{comparison_id}/ai")
    def analyze_with_ai(comparison_id: str, body: dict[str, Any] | None = None) -> JSONResponse:
        from ..core.ai import AiError, analyze_comparison
        from ..licensing import require_pro

        require_pro("local_ai")

        comparison = _get(comparison_id)
        lang = str((body or {}).get("language") or (body or {}).get("lang") or "tr")
        try:
            analysis = analyze_comparison(comparison.result, language=lang)
        except AiError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        comparison.result.ai_analysis = analysis.as_dict()
        return JSONResponse(analysis.as_dict())

    @app.post("/api/compare/{comparison_id}/ai/row")
    def explain_row_ai_endpoint(
        comparison_id: str, body: dict[str, Any]
    ) -> JSONResponse:
        from ..core.ai import AiError, explain_row_with_ai
        from ..licensing import require_pro

        require_pro("local_ai")

        comparison = _get(comparison_id)
        row_index = int(body.get("row_index", -1))
        lang = str(body.get("language") or body.get("lang") or "tr")
        try:
            finding = explain_row_with_ai(comparison.result, row_index=row_index, language=lang)
        except AiError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return JSONResponse(finding.as_dict())

    @app.get("/api/compare/{comparison_id}/report", response_class=HTMLResponse)
    def get_report(comparison_id: str, lang: str | None = None) -> HTMLResponse:
        return HTMLResponse(render_html(_get(comparison_id).result, language=lang))

    @app.get("/api/compare/{comparison_id}/report.pdf")
    def get_pdf_report(
        comparison_id: str,
        lang: str | None = None,
        diff_only: bool = False,
    ) -> Response:
        from ..licensing import require_pro

        require_pro("pdf_report")
        comparison = _get(comparison_id)
        pdf_bytes = render_pdf(comparison.result, language=lang, diff_only=diff_only)
        filename = f"diffanydoc-report-{comparison_id[:8]}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'inline; filename="{filename}"'},
        )

    @app.get("/api/compare/{comparison_id}/export/{side}")
    def export_merged(comparison_id: str, side: str) -> Response:
        comparison = _get(comparison_id)
        if side not in ("left", "right"):
            raise HTTPException(status_code=404, detail="invalid side")
        rows = comparison.payload.get("rows") or []
        lines: list[str] = []
        for row in rows:
            cell = row.get(side)
            if cell and cell.get("text") is not None:
                lines.append(str(cell["text"]))
        content = "\n".join(lines) + ("\n" if lines else "")
        source_name = (
            comparison.payload.get(side, {}).get("name")
            or f"merged-{side}.txt"
        )
        stem = re.sub(r'["\\\r\n]', "_", Path(source_name).stem or f"merged-{side}")
        suffix = Path(source_name).suffix.lower()
        ext = suffix if suffix in (".txt", ".md", ".csv", ".tsv", ".json", ".py", ".js", ".html", ".css", ".xml", ".yaml", ".yml") else ".txt"
        filename = f"{stem}-merged{ext}"
        return Response(
            content=content.encode("utf-8"),
            media_type="text/plain; charset=utf-8",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
            },
        )

    @app.post("/api/compare/{comparison_id}/save/{side}")
    def save_merged(comparison_id: str, side: str, body: dict[str, Any]) -> dict[str, Any]:
        from ..core.report.save import write_merged_document

        comparison = _get(comparison_id)
        if side not in ("left", "right"):
            raise HTTPException(status_code=404, detail="invalid side")
        target = comparison.left if side == "left" else comparison.right
        sys_tmp = Path(tempfile.gettempdir()).resolve()
        try:
            comp_dir = comparison.directory.resolve()
            is_temp_upload = comp_dir != sys_tmp and target.resolve().is_relative_to(comp_dir)
        except Exception:
            is_temp_upload = False
        if target is None or is_temp_upload:
            raise HTTPException(
                status_code=400,
                detail="Original file path is not writable directly; use Save As instead.",
            )
        content = str(body.get("content") or "")
        edits = body.get("edits") if isinstance(body.get("edits"), list) else None
        dest = write_merged_document(target, content, source_path=target, edits=edits)
        return {"ok": True, "path": str(dest), "name": dest.name}

    @app.post("/api/compare/{comparison_id}/save-as/{side}")
    def save_as_merged(comparison_id: str, side: str, body: dict[str, Any]) -> Response:
        from ..core.report.save import patch_docx_bytes

        comparison = _get(comparison_id)
        if side not in ("left", "right"):
            raise HTTPException(status_code=404, detail="invalid side")
        source = comparison.left if side == "left" else comparison.right
        source_name = (
            comparison.payload.get(side, {}).get("name")
            or (source.name if source else f"merged-{side}.txt")
        )
        stem = re.sub(r'["\\\r\n]', "_", Path(source_name).stem or f"merged-{side}")
        suffix = Path(source_name).suffix.lower()
        content = str(body.get("content") or "")
        edits = body.get("edits") if isinstance(body.get("edits"), list) else None

        if suffix == ".docx" and source is not None and source.is_file() and edits:
            data = patch_docx_bytes(source, edits)
            filename = f"{stem}-merged.docx"
            return Response(
                content=data,
                media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                headers={"Content-Disposition": f'attachment; filename="{filename}"'},
            )

        ext = suffix if suffix in (".txt", ".md", ".csv", ".tsv", ".json", ".py", ".js", ".html", ".css", ".xml", ".yaml", ".yml") else ".txt"
        filename = f"{stem}-merged{ext}"
        text = content + ("\n" if content and not content.endswith("\n") else "")
        return Response(
            content=text.encode("utf-8"),
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    @app.get("/api/compare/{comparison_id}/page/{side}/{index}.png")
    def get_page(comparison_id: str, side: str, index: int, dpi: int = 110) -> Response:
        comparison = _get(comparison_id)
        if side not in ("left", "right"):
            raise HTTPException(status_code=404, detail="invalid side")
        path = comparison.left if side == "left" else comparison.right
        if not is_renderable_path(path):
            raise HTTPException(status_code=404, detail="this file cannot be rendered as pages")
        try:
            data = render_page_png(path, index, max(60, min(dpi, 300)))
        except (IndexError, ValueError) as exc:
            raise HTTPException(status_code=422, detail=f"invalid page or render input: {exc}") from exc
        except Exception as exc:  # pragma: no cover - renderer specific
            raise HTTPException(status_code=500, detail=f"render failed: {exc}") from exc
        return Response(
            content=data,
            media_type="image/png",
            headers={"Cache-Control": "private, max-age=3600"},
        )

    @app.get("/api/compare/{comparison_id}/xray/{left_index}/{right_index}.png")
    def get_xray_page(
        comparison_id: str, left_index: int, right_index: int, dpi: int = 110
    ) -> Response:
        from ..licensing import require_pro

        require_pro("xray")
        comparison = _get(comparison_id)
        if not (is_renderable_path(comparison.left) and is_renderable_path(comparison.right)):
            raise HTTPException(
                status_code=404, detail="both files must be renderable for X-Ray view"
            )
        target_dpi = max(60, min(dpi, 300))
        cache_key = (comparison_id, left_index, right_index, target_dpi)
        if cache_key in _XRAY_CACHE:
            _XRAY_CACHE.move_to_end(cache_key)
            return Response(
                content=_XRAY_CACHE[cache_key],
                media_type="image/png",
                headers={"Cache-Control": "private, max-age=3600"},
            )
        try:
            data = render_xray_page_png(
                comparison.left,
                left_index,
                comparison.right,
                right_index,
                dpi=target_dpi,
            )
            _XRAY_CACHE[cache_key] = data
            if len(_XRAY_CACHE) > _XRAY_CACHE_LIMIT:
                _XRAY_CACHE.popitem(last=False)
        except (IndexError, ValueError) as exc:
            raise HTTPException(status_code=422, detail=f"invalid page or xray input: {exc}") from exc
        except Exception as exc:  # pragma: no cover - renderer specific
            raise HTTPException(status_code=500, detail=f"xray render failed: {exc}") from exc
        return Response(
            content=data,
            media_type="image/png",
            headers={"Cache-Control": "private, max-age=3600"},
        )

    @app.get("/api/compare/{comparison_id}/metadata")
    def get_comparison_metadata(comparison_id: str) -> JSONResponse:
        comparison = _get(comparison_id)
        left_text = "\n".join(r.left.text for r in comparison.result.rows if r.left is not None)
        right_text = "\n".join(r.right.text for r in comparison.result.rows if r.right is not None)
        return JSONResponse(
            compare_metadata_and_hidden(comparison.left, comparison.right, left_text, right_text)
        )

    @app.get("/api/compare/{comparison_id}/export-redline")
    def export_redline_docx(comparison_id: str) -> Response:
        from ..licensing import require_pro

        require_pro("docx_redline")
        comparison = _get(comparison_id)
        payload = render_redline_docx(comparison.result)
        return Response(
            content=payload,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": 'attachment; filename="redline.docx"'},
        )

    @app.post("/api/compare-three-way")
    def compare_three_way_endpoint(body: dict[str, Any]) -> JSONResponse:
        from ..licensing import require_pro

        require_pro("three_way")
        base_path = Path(str(body.get("base", ""))).expanduser()
        left_path = Path(str(body.get("left", ""))).expanduser()
        right_path = Path(str(body.get("right", ""))).expanduser()
        if not (base_path.is_file() and left_path.is_file() and right_path.is_file()):
            raise HTTPException(status_code=400, detail="base, left, and right files must exist")
        res = compare_three_way(
            base_path,
            left_path,
            right_path,
            case_sensitive=bool(body.get("case_sensitive", True)),
            collapse_whitespace=bool(body.get("collapse_whitespace", True)),
            ocr=bool(body.get("ocr", False)),
            ocr_language=str(body.get("ocr_language") or "tur+eng"),
        )
        return JSONResponse(res.as_dict())

    @app.exception_handler(OcrError)
    async def _ocr_error(_request: Any, exc: OcrError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    from ..licensing import ProRequiredError

    @app.exception_handler(ProRequiredError)
    async def _pro_required_error(_request: Any, exc: ProRequiredError) -> JSONResponse:
        return JSONResponse(
            {"detail": str(exc), "code": "pro_required", "feature": exc.feature},
            status_code=402,
        )

    @app.exception_handler(AdapterError)
    async def _adapter_error(_request: Any, exc: AdapterError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=422)

    @app.exception_handler(zipfile.BadZipFile)
    async def _bad_zip_error(_request: Any, exc: zipfile.BadZipFile) -> JSONResponse:
        return JSONResponse({"detail": f"Corrupt Office/ZIP file: {exc}"}, status_code=422)

    @app.exception_handler(UnicodeDecodeError)
    async def _unicode_error(_request: Any, exc: UnicodeDecodeError) -> JSONResponse:
        return JSONResponse({"detail": f"Unsupported text encoding: {exc}"}, status_code=422)

    @app.exception_handler(ValueError)
    async def _value_error(_request: Any, exc: ValueError) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @app.exception_handler(PermissionError)
    async def _perm_error(_request: Any, exc: PermissionError) -> JSONResponse:
        return JSONResponse({"detail": f"Permission denied: {exc}"}, status_code=403)

    @app.exception_handler(OSError)
    async def _os_error(_request: Any, exc: OSError) -> JSONResponse:
        return JSONResponse({"detail": f"File access error: {exc}"}, status_code=400)

    return app


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #


def _store_upload(upload: Any, directory: Path, fallback: str) -> Path:
    name = Path(upload.filename or fallback).name or fallback
    target = directory / name
    if target.exists():
        target = directory / f"{fallback}-{name}"
    with target.open("wb") as handle:
        shutil.copyfileobj(upload.file, handle)
    return target


def _run_compare(
    left_path: Path,
    right_path: Path,
    directory: Path | None,
    context: int,
    case_sensitive: bool,
    fold_equal: bool,
    collapse_whitespace: bool = True,
    visual: bool = True,
    ocr: bool = False,
    ocr_language: str = "eng",
    compare_formatting: bool = False,
    numeric_tolerance: float | None = None,
    ignore_headers_footers: bool = False,
    compare_mode: str = "strict",
    semantic_match: bool = False,
    existing_id: str | None = None,
    existing_dir: Path | None = None,
) -> Comparison:
    effective_ocr = bool(ocr and ocr_available())
    options = DiffOptions(
        context=context,
        case_sensitive=case_sensitive,
        fold_equal=fold_equal,
        collapse_whitespace=collapse_whitespace,
        compare_formatting=compare_formatting,
        visual=visual,
        ocr=effective_ocr,
        ocr_language=ocr_language,
        numeric_tolerance=numeric_tolerance,
        ignore_headers_footers=ignore_headers_footers,
        compare_mode=compare_mode,
        semantic_match=semantic_match,
    )
    try:
        result = compare(left_path, right_path, options)
    except OcrError:
        options = DiffOptions(
            context=context,
            case_sensitive=case_sensitive,
            fold_equal=fold_equal,
            collapse_whitespace=collapse_whitespace,
            compare_formatting=compare_formatting,
            visual=visual,
            ocr=False,
            ocr_language=ocr_language,
            numeric_tolerance=numeric_tolerance,
            ignore_headers_footers=ignore_headers_footers,
            compare_mode=compare_mode,
            semantic_match=semantic_match,
        )
        result = compare(left_path, right_path, options)

    payload = result_to_dict(result)
    payload["id"] = uuid.uuid4().hex if directory else None
    payload["pages"] = {
        "left": [{"width": w, "height": h} for w, h in result.left_pages],
        "right": [{"width": w, "height": h} for w, h in result.right_pages],
    }
    payload["renderable"] = {
        "left": is_renderable_path(left_path) if left_path else True,
        "right": is_renderable_path(right_path) if right_path else True,
    }
    payload["rects"] = change_rects(result)
    from ..core.semantic import is_semantic_available

    sem_matches = sum(
        1
        for r in result.rows
        if (r.right and r.right.style and r.right.style.get("semantic_match"))
        or (r.left and r.left.style and r.left.style.get("semantic_match"))
    )
    payload["semantic"] = {
        "active": bool(semantic_match and is_semantic_available()),
        "matches": sem_matches,
    }

    comp_dir = existing_dir or directory or Path(tempfile.gettempdir())
    sys_tmp = Path(tempfile.gettempdir()).resolve()

    def _is_writable_path(p: Path | None) -> bool:
        if p is None or not p.is_file():
            return False
        try:
            c_dir = comp_dir.resolve()
            if c_dir != sys_tmp and p.resolve().is_relative_to(c_dir):
                return False
        except Exception:
            return False
        return True

    if isinstance(payload.get("left"), dict):
        payload["left"]["writable"] = _is_writable_path(left_path)
    if isinstance(payload.get("right"), dict):
        payload["right"]["writable"] = _is_writable_path(right_path)

    comp_id = existing_id or (uuid.uuid4().hex if directory else uuid.uuid4().hex)
    comparison = Comparison(
        id=comp_id,
        directory=comp_dir,
        left=left_path,
        right=right_path,
        result=result,
        payload=payload,
    )
    payload["id"] = comparison.id
    # Path comparisons (desktop shell) are remembered too, so the report link
    # and the PDF page images keep working for the lifetime of the server.
    _remember(comparison)
    return comparison


def _rects(result: DiffResult) -> dict[str, dict[str, list[dict[str, Any]]]]:
    """Per-page rectangles of changed lines, for the PDF overlay."""
    rects: dict[str, dict[str, list[dict[str, Any]]]] = {"left": {}, "right": {}}
    for row in result.rows:
        if row.kind == "equal":
            continue
        for side in ("left", "right"):
            line = row.left if side == "left" else row.right
            if line is None or line.bbox is None:
                continue
            rects[side].setdefault(str(line.page), []).append(
                {
                    "x0": line.bbox[0],
                    "top": line.bbox[1],
                    "x1": line.bbox[2],
                    "bottom": line.bbox[3],
                    "kind": row.kind,
                    "text": line.text,
                }
            )
    return rects


def _remember(comparison: Comparison) -> None:
    _COMPARISONS[comparison.id] = comparison
    _COMPARISONS.move_to_end(comparison.id)
    while len(_COMPARISONS) > MAX_COMPARISONS:
        _, expired = _COMPARISONS.popitem(last=False)
        if expired.directory.name.startswith("diffanydoc-"):
            shutil.rmtree(expired.directory, ignore_errors=True)


def _get(comparison_id: str) -> Comparison:
    comparison = _COMPARISONS.get(comparison_id)
    if comparison is None:
        raise HTTPException(status_code=404, detail="comparison not found")
    return comparison


def _summary(comparison: Comparison) -> dict[str, Any]:
    return comparison.payload


# --------------------------------------------------------------------------- #
# Entry points
# --------------------------------------------------------------------------- #


def run(host: str = "127.0.0.1", port: int = 8765, reload: bool = False) -> None:
    import uvicorn

    if reload:
        uvicorn.run(
            "diffanydoc.web.server:app", host=host, port=port, reload=True, ws="none"
        )
    else:
        uvicorn.run(create_app(), host=host, port=port, ws="none")


app = create_app()
