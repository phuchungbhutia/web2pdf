import pathlib, re, sys, subprocess
root = pathlib.Path(__file__).resolve().parent.parent
errors = []
for must in ["web2pdf.py", "requirements.txt", "LICENSE", "README.md", "troubleshoot.md",
             "urls.txt", "scripts/check_contract.py", ".github/workflows/lint.yml"]:
    if not (root / must).exists():
        errors.append(f"missing {must}")
src = (root / "web2pdf.py").read_text(encoding="utf-8", errors="ignore") if (root / "web2pdf.py").exists() else ""
for token in ["def _resolve_wkhtmltopdf", "shutil.which", "WKHTMLTOPDF",
              "def _pdfkit_config", "config = _pdfkit_config()", "def read_urls", "def get_title",
              "def create_toc_html", "def generate_pdf_from_urls", "def main(", '__name__ == "__main__"',
              "html.escape", "get_text(strip=True)"]:
    if token not in src:
        errors.append(f"web2pdf.py missing {token}")
if re.search(r"^config = pdfkit\.configuration", src, re.M):
    errors.append("top-level pdfkit.configuration eager-open still present (must be lazy)")
if 'WKHTMLTOPDF_PATH = r"C:\\Program Files' in src:
    errors.append("hardcoded Windows-only WKHTMLTOPDF_PATH still present")
try:
    compile(src, "web2pdf.py", "exec")
except SyntaxError as ex:
    errors.append(f"syntax error: {ex}")
req_lines = [l.strip() for l in (root / "requirements.txt").read_text(encoding="utf-8").splitlines() if l.strip()] if (root / "requirements.txt").exists() else []
for dep in ["pdfkit", "PyPDF2", "beautifulsoup4", "requests"]:
    if not any(l.lower().startswith(dep.lower()) and ">=" in l for l in req_lines):
        errors.append(f"requirements.txt missing floored {dep}")
for f in ["urls.txt", "urlsFRED.txt", "urlsUP.txt"]:
    p = root / f
    if p.exists():
        n = len([l for l in p.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()])
        if n == 0:
            errors.append(f"{f} is empty")
r = subprocess.run([sys.executable, "-c", "import web2pdf; print('import-ok')"], cwd=root, capture_output=True, text=True, timeout=60)
if r.returncode != 0 or "import-ok" not in r.stdout:
    errors.append(f"import web2pdf failed (must not run pipeline or require binary): {(r.stderr or r.stdout).strip()[:300]}")
if errors:
    print("FAIL"); [print(" -", e) for e in errors]; sys.exit(1)
n_urls = len([l for l in (root / "urls.txt").read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()])
print(f"OK: web2pdf contract check passed (import-safe, {n_urls} urls in urls.txt)")
