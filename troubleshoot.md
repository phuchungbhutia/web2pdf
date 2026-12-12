# Troubleshooting — Web2PDF

Every problem hit while building/running Web2PDF, with cause and the fix that shipped. Read this before debugging — most traps are environment-specific and repeat.

---

## 2. Dependencies

### 2.1 Hard-coded Windows wkhtmltopdf path broke every other machine (and plain import)
- **Problem:** `WKHTMLTOPDF_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"` at module top level, consumed by `pdfkit.configuration(...)` during import — on Linux/macOS (or Windows without that exact install) even `import web2pdf` died with `OSError: No wkhtmltopdf executable found` (pdfkit eagerly opens the binary in `configuration()`).
- **Cause:** Path was set for one Windows machine and evaluated at import time; there was no fallback to PATH.
- **Fix:** Portable `_resolve_wkhtmltopdf()`: `$WKHTMLTOPDF` -> `shutil.which` -> default Windows path only if it exists -> bare name. Config creation moved into lazy `_pdfkit_config()` called at PDF-generation time, so helpers/import work without the binary. Verified: import + title probe + TOC generation pass with no wkhtmltopdf installed.

### 2.2 Unpinned requirements
- **Problem:** `requirements.txt` listed bare `pdfkit`/`PyPDF2`/`beautifulsoup4`/`requests` with no floors, so installs floated to whatever was current.
- **Cause:** Dependencies were listed from memory without versions.
- **Fix:** Floors added (`pdfkit>=1.0.0`, `PyPDF2>=3.0.0`, `beautifulsoup4>=4.12.0`, `requests>=2.31.0`); contract check asserts each line carries a floor.

## 4. Runtime

### 4.1 Script executed the whole pipeline on import
- **Problem:** `generate_pdf_from_urls("urls.txt", ...)` ran at module top level - importing any helper started a network/PDF job, and there was no way to choose another list/output.
- **Cause:** Script-style code with no `main()` guard.
- **Fix:** Wrapped in `main(argv)` + `if __name__ == "__main__"`: optional `[urls_file] [output_pdf]` args, original defaults preserved.

### 4.2 Pages with nested/empty `<title>` were misclassified
- **Problem:** `soup.title.string` is `None` when the title element has child nodes, raising `AttributeError` swallowed by the broad `except` -> live pages logged as DEAD LINK; empty titles also slipped through as `""`.
- **Cause:** `.string` only works for a single text child; the fallback was unreachable for the empty case.
- **Fix:** `get_text(strip=True)` with `or "Untitled"`; network exceptions still return `None` (dead). Verified against a local HTTP fixture (`Smoke & Title` extracted correctly).

### 4.3 TOC HTML injected raw titles/URLs
- **Problem:** A page title containing `&` or `<...>` (or a URL with `&`) produced broken TOC markup in the merged PDF's first pages.
- **Cause:** `create_toc_html` interpolated title/URL directly into an f-string.
- **Fix:** Both fields now pass through `html.escape` (dead ❌ marker unchanged); covered by a fixture assertion.

### 4.4 Full PDF generation still needs the external binary (not covered by CI)
- **Problem:** CI and documentation smoke tests exercise import/title/TOC logic only; `pdfkit.from_url` requires a working `wkhtmltopdf` install and network reachability to each target URL.
- **Cause:** wkhtmltopdf is a system binary outside pip; the audit machine had none installed (`where wkhtmltopdf` empty).
- **Fix:** Install wkhtmltopdf per Prerequisites (or set `WKHTMLTOPDF`). Treat the first real run on a new machine as the binary smoke test; library-level behaviour is contract-checked in CI.

## 7. Publishing & repo

### 7.1 Generated outputs could be committed by accident
- **Problem:** Runs leave `combined_webpages_with_toc.pdf`, `page_<i>.pdf`, `toc.html`, `error_log.txt` in the repo root; `*.pdf`/`toc.html` were already ignored but `error_log.txt` was not.
- **Cause:** Template .gitignore covered PDFs but not the log file name.
- **Fix:** Added `error_log.txt` to `.gitignore`; outputs are regenerated per run by design.

---
*Last updated 2026-12-12 alongside the githubfixer audit pass. Add an entry whenever a problem costs more than 15 minutes to diagnose.*
