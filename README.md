# Web2PDF

**Merge a list of web pages into one PDF with a linked table of contents — dead links are logged and marked, not fatal.**

Put URLs (one per line) in a text file and run `python web2pdf.py`: each reachable page becomes a temp PDF via `pdfkit`/`wkhtmltopdf`, unreachable or failed conversions are written to `error_log.txt` and marked ❌ in a generated Table of Contents, and everything merges into `combined_webpages_with_toc.pdf` (TOC first) with PyPDF2. Page titles for the TOC come from BeautifulSoup over `requests`. Three ready-made lists ship in-repo (`urls.txt` 97 URLs default, `urlsFRED.txt` 249, `urlsUP.txt` 1320) and any list/output can be passed as CLI arguments.

[![Lint](https://github.com/phuchungbhutia/web2pdf/actions/workflows/lint.yml/badge.svg)](https://github.com/phuchungbhutia/web2pdf/actions/workflows/lint.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Stars](https://img.shields.io/github/stars/phuchungbhutia/web2pdf?style=social)](https://github.com/phuchungbhutia/web2pdf/stargazers)

> No hosted demo — this is a local CLI tool (output PDFs are generated on your machine). See Quick Start; the full PDF pipeline additionally requires the external `wkhtmltopdf` binary (not a pip package).
> Repository: <https://github.com/phuchungbhutia/web2pdf>

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project File Structure](#project-file-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Deployment Workflow](#deployment-workflow)
- [Scripts Reference](#scripts-reference)
- [Git Commit Commands](#git-commit-commands)
- [Tutorials & Use Cases](#tutorials--use-cases)
- [Resources](#resources)
- [GitHub Stats](#github-stats)
- [Contributing](#contributing)
- [License](#license)
- [Contact & Support](#contact--support)
- [Acknowledgments](#acknowledgments)

## Overview

Research/bookmark workflows often end with dozens of tabs to archive. Web2PDF turns a URL list into a single printable PDF: it probes each URL for a title (dead links short-circuit into the log instead of aborting the run), renders live pages, prepends a TOC naming every entry (dead ones flagged), and merges. Temp files are cleaned up afterwards; only the merged PDF and `error_log.txt` remain.

| Piece | Role |
|---|---|
| `web2pdf.py` | CLI + logic: URL probing, TOC generation, per-page PDF rendering, PyPDF2 merge, cleanup |
| `urls.txt` / `urlsFRED.txt` / `urlsUP.txt` | Input lists (97 / 249 / 1320 URLs); copy or pass any of them as the first argument |
| `combined_webpages_with_toc.pdf`, `error_log.txt` | Outputs (gitignored) |
| `git-push-guide.md` | Repo-specific git push cheat-sheet kept alongside the code |


## Features

- **Dead-link tolerant pipeline (`generate_pdf_from_urls`)** - title probe failure or `pdfkit` conversion exception logs `[i] DEAD LINK/ERROR ...` to `error_log.txt`, marks the TOC entry ❌, and continues with the remaining URLs.
- **Generated TOC (`create_toc_html`)** - numbered list of escaped title + URL for every input line (live and dead), rendered to `toc.pdf` and merged first; titles/URLs are `html.escape`d so `&`/`<` in pages cannot break markup.
- **Title extraction (`get_title`)** - `requests.get(timeout=10)` + BeautifulSoup `get_text(strip=True)`; empty/missing `<title>` falls back to `Untitled`, network errors return `None` (dead).
- **Portable wkhtmltopdf resolution (`_resolve_wkhtmltopdf`)** - `$WKHTMLTOPDF` env var, then `PATH`, then the default Windows install path if present, else bare name; pdfkit config is created lazily (`_pdfkit_config`) so importing the module never requires the binary.
- **Merge + cleanup (PyPDF2 `PdfMerger`)** - per-page `page_<i>.pdf` files merged after the TOC, then temp PDFs and `toc.html` deleted.
- **Import-safe CLI (`main`)** - `python web2pdf.py [urls_file] [output_pdf]` with the original defaults; importing `web2pdf` has no side effects.

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3 (`web2pdf.py`, stdlib + pinned-floor deps) |
| PDF rendering | `pdfkit` driving the external `wkhtmltopdf` binary (system prerequisite, not pip) |
| Merge/parse | PyPDF2 `PdfMerger`, BeautifulSoup4, requests (`requirements.txt` with >= floors) |
| Inputs | Plain-text URL lists: `urls.txt` (default), `urlsFRED.txt`, `urlsUP.txt` |

## Project File Structure

```text
web2pdf/
├── web2pdf.py               # CLI pipeline (import-safe; see troubleshoot.md)
├── urls.txt                 # default list (97 URLs)
├── urlsFRED.txt             # alternate list (249 URLs)
├── urlsUP.txt               # alternate list (1320 URLs)
├── requirements.txt         # pdfkit/PyPDF2/beautifulsoup4/requests (floored)
├── scripts/check_contract.py
├── .github/workflows/lint.yml   # pip install + contract check (import test)
├── git-push-guide.md
├── LICENSE  README.md  troubleshoot.md
```

## Prerequisites

- Python 3.10+ and `pip install -r requirements.txt` (pdfkit, PyPDF2, beautifulsoup4, requests — floored versions).
- The `wkhtmltopdf` **binary** (not pip-installable): install from wkhtmltopdf.org / your OS package manager (`apt install wkhtmltopdf`, Homebrew, or the Windows installer), ensure it is on `PATH`, or set `WKHTMLTOPDF=/path/to/wkhtmltopdf`. Only PDF generation needs it — imports/title/TOC helpers work without it.
- Network access to the URLs being archived; PDF rendering fetches pages again via wkhtmltopdf, so both steps need reachability.
- Optional: a headless-friendly environment — wkhtmltopdf needs its patched-qt build for some headers/footers; plain conversion works with the standard build.
- See [troubleshoot.md](troubleshoot.md) for known environment traps before opening an issue.

## Quick Start

```console
# 1) Python deps + wkhtmltopdf binary (see Prerequisites)
pip install -r requirements.txt
# 2) default run (urls.txt -> combined_webpages_with_toc.pdf)
python web2pdf.py
# 3) alternate list / custom output:
python web2pdf.py urlsFRED.txt fred_pages.pdf
# smoke check (no binary or network needed):
python scripts/check_contract.py
```

## Deployment Workflow

1. Install deps (`pip install -r requirements.txt`) and the `wkhtmltopdf` binary (PATH or `WKHTMLTOPDF` env var).
2. Prepare the URL list (default `urls.txt`, or pass another file such as `urlsUP.txt`).
3. Run `python web2pdf.py [urls_file] [output_pdf]` from the repo root; outputs land next to the script's CWD.
4. Review `error_log.txt` for dead/failed URLs (also ❌-marked in the merged PDF's TOC) and delete/replace those lines before re-running.
5. Do not commit generated outputs (`*.pdf`, `toc.html`, `error_log.txt` are gitignored). Verify with `python scripts/check_contract.py`.

## Scripts Reference

| Script / command | Purpose |
|---|---|
| `python web2pdf.py` | Default: `urls.txt` -> `combined_webpages_with_toc.pdf` + `error_log.txt` |
| `python web2pdf.py <urls> <out.pdf>` | Use a specific list/output, e.g. `urlsUP.txt up_pages.pdf` |
| `web2pdf.py :: get_title / create_toc_html` | Importable helpers (title probe; escaped TOC HTML) — safe to import without wkhtmltopdf |
| `scripts/check_contract.py` | Static asserts (resolver, lazy config, floors, __main__ guard) + import test + URL-list sanity |
| `.github/workflows/lint.yml` | pip install -r requirements.txt + contract check on push/PR |

## Git Commit Commands

```console
git status
git add -A
git commit -m "feat: describe the change"
git push origin main
git log --oneline -10
```

Convention: Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`), imperative subject, ideally ≤72 characters. Keep commits small and push after each meaningful unit so CI failures are easy to bisect.

## Tutorials & Use Cases

1. **Archive a different list** - `python web2pdf.py urlsUP.txt up_archive.pdf` (1320 URLs in the shipped list - expect a long run and a large PDF; start with a small custom list to test).
2. **Repoint wkhtmltopdf** - `WKHTMLTOPDF=/opt/wkhtmltopdf/bin/wkhtmltopdf python web2pdf.py` or any PATH-visible binary; no code edit needed.
3. **Fix dead entries** - after a run, open `error_log.txt`; remove/replace those URLs in the list (they are ❌ in the TOC) and re-run for a clean archive.
4. **Extract URLs from a page first** - the old README's Chrome 'List All Links' extension workflow still applies: copy links one-per-line into your list file.

## Resources

- [wkhtmltopdf downloads](https://wkhtmltopdf.org/downloads.html)
- [python-pdfkit](https://github.com/JazzCore/python-pdfkit)
- [PyPDF2 PdfMerger](https://pypdf2.readthedocs.io/)
- [git-push-guide.md](git-push-guide.md)
- [Project troubleshooting](troubleshoot.md)
- [Repository issues](https://github.com/phuchungbhutia/web2pdf/issues)

## GitHub Stats

[![Stars](https://img.shields.io/github/stars/phuchungbhutia/web2pdf?style=social)](https://github.com/phuchungbhutia/web2pdf/stargazers)
[![Forks](https://img.shields.io/github/forks/phuchungbhutia/web2pdf?style=social)](https://github.com/phuchungbhutia/web2pdf/forks)
[![Issues](https://img.shields.io/github/issues/phuchungbhutia/web2pdf)](https://github.com/phuchungbhutia/web2pdf/issues)

Live charts: [commit activity](https://github.com/phuchungbhutia/web2pdf/graphs/commit-activity) · [contributors](https://github.com/phuchungbhutia/web2pdf/graphs/contributors) · [pulse](https://github.com/phuchungbhutia/web2pdf/pulse)

## Contributing

1. Fork the repository and create a feature branch (`git checkout -b feat/short-name`).
2. Follow the style of the surrounding code and keep changes focused; do not hand-edit generated files (lockfiles, generated indexes) — regenerate them with their scripts.
3. Quality gate: run the lint/check command from Quick Start (and the test suite if present) and make sure it passes with zero errors before opening a pull request.
4. Commit with Conventional Commits and push; CI (`lint` workflow) must be green.
5. Issues: check [troubleshoot.md](troubleshoot.md) first, then include your OS, runtime versions, the exact command, and the full error output.
6. Pull requests: small, described changes with before/after evidence for visual output where relevant.

## License

MIT — see [LICENSE](LICENSE). Third-party assets, if any, keep their own licenses noted in the files that use them.

## Contact & Support

- Maintainer: [@phuchungbhutia](https://github.com/phuchungbhutia)
- Bugs and feature requests: [Issues](https://github.com/phuchungbhutia/web2pdf/issues)
- Questions: open an Issue (Discussions are not enabled on this repository).
- Troubleshooting first: [troubleshoot.md](troubleshoot.md)

## Acknowledgments

- pdfkit/wkhtmltopdf, PyPDF2, BeautifulSoup and requests (see requirements.txt).
- wkhtmltopdf upstream project for the HTML->PDF engine.

---
<details>
<summary>README self-assessment (template QA)</summary>

- [x] All required template sections are present in order.
- [x] Commands are copied from the repository manifests/scripts listed in Scripts Reference.
- [x] File tree matches the committed tree at the time of writing; generated/ignored directories are marked.
- [x] Badges resolve: CI badge backs onto `.github/workflows/lint.yml`; license badge backs onto `LICENSE`.
- [x] Assumptions stated: license MIT (2026, phuchungbhutia); visibility PUBLIC; Discussions enabled per `gh repo view` at audit time: false; primary development OS Windows/PowerShell, with portable POSIX commands where the repo supports them.

</details>
