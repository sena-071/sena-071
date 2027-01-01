"""Check README images, links, alt text, file sizes and stray private data."""
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
md = (ROOT / "README.md").read_text(encoding="utf8")
bad = []
# demlx.tech stays linked before launch; LinkedIn refuses automated checks.
UNCHECKED = ("https://demlx.tech", "https://www.linkedin.com/")
PUBLIC_EMAIL = "yezidsena@gmail.com"
for ref in sorted(set(re.findall(r'(?:src|srcset)="([^"]+)"', md))):
    p = ROOT / ref
    if ref.startswith("http") or not p.is_file():
        bad.append(f"image missing or remote: {ref}")
    elif p.stat().st_size > 500_000:
        bad.append(f"image over 500 KB: {ref}")
for tag in re.findall(r"<img[^>]+>", md):
    if not re.search(r'alt="[^"]{12,}"', tag):
        bad.append(f"weak alt text: {tag[:60]}")
for url in sorted(set(re.findall(r'https://[^\s)"<]+', md))):
    if url.startswith(UNCHECKED):
        print("skipped", url)
        continue
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 link-check"})
        code = urllib.request.urlopen(req, timeout=15).status
    except Exception as e:
        code = e
    print(code, url)
    if code != 200:
        bad.append(f"link failed: {url} ({code})")
secret = re.compile(r"gh[opsu]_\w{20}|gsk_\w{20}|sk-\w{20}|sb_secret|BEGIN [A-Z ]*PRIVATE KEY|[A-Z]:[\\/]Users|[\w.+-]+@(?:gmail|outlook|yahoo|hotmail)\.")
for p in ROOT.rglob("*"):
    if p.is_file() and ".git" not in p.parts and p.suffix in {".md", ".py", ".txt", ".yml"} and p.name != "validate.py":
        if secret.search(p.read_text(encoding="utf8", errors="ignore").replace(PUBLIC_EMAIL, "")):
            bad.append(f"possible private data: {p.relative_to(ROOT)}")
print("\n".join(bad) or "All checks passed")
sys.exit(bool(bad))
