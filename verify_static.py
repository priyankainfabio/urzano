import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"

ATTR_RE = re.compile(r"""(?:src|href|poster|data-src|data-lazy-src|data-bg|data-slide)=["']([^"']+)["']""", re.I)
CSS_URL_RE = re.compile(r"""url\(([^)]+)\)""", re.I)

missing = []
external = []


def clean(raw):
    value = raw.strip().strip("'\"")
    if not value or value.startswith(("#", "data:", "mailto:", "tel:", "javascript:", "about:")):
        return None
    return value


def check_ref(source, raw):
    value = clean(raw)
    if not value:
        return
    if "http://" in value.lower() or "https://" in value.lower() or value.startswith("//"):
        external.append((source, value))
        return
    parsed = urlparse(value)
    path = parsed.path
    if not path or path.startswith("/"):
        target = DOCS / path.lstrip("/")
        if path.endswith("/") or not Path(path).suffix:
            target = target / "index.html"
    else:
        target = (source.parent / path).resolve()
    try:
        target.relative_to(DOCS.resolve())
    except ValueError:
        return
    if not target.exists():
        missing.append((source, value, target))


for path in DOCS.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in {".html", ".css", ".js"}:
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".js":
        if "http://" in text.lower() or "https://" in text.lower():
            external.append((path, "embedded http(s) URL"))
        continue
    for match in ATTR_RE.finditer(text):
        check_ref(path, match.group(1))
    if path.suffix.lower() == ".css":
        for match in CSS_URL_RE.finditer(text):
            check_ref(path, match.group(1))

if external or missing:
    for source, value in external:
        print(f"EXTERNAL {source.relative_to(ROOT)} -> {value}")
    for source, value, target in missing:
        print(f"MISSING {source.relative_to(ROOT)} -> {value} ({target})")
    sys.exit(1)

print("OK: no external runtime URLs or missing local asset references found.")
