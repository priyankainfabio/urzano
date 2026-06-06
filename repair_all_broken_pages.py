import subprocess
from pathlib import Path

import mirror_urzano as m

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"


def route_from_index(index_file):
    rel = index_file.relative_to(DOCS).as_posix()
    if rel == "index.html":
        return "/"
    return "/" + rel.removesuffix("/index.html")


def fetch_decoded(route):
    url = "https://urzano.com/" if route == "/" else "https://urzano.com" + route
    result = subprocess.run(
        ["curl.exe", "-L", "--compressed", "--max-time", "30", "-sS", url],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0 or not result.stdout:
        print(f"SKIP {route}: {result.stderr.decode(errors='replace').strip()}")
        return None
    text = result.stdout.decode("utf-8", errors="replace")
    if not text.lstrip().lower().startswith("<!doctype html"):
        print(f"SKIP {route}: decoded response was not HTML")
        return None
    return text


repaired = []
for index_file in DOCS.rglob("index.html"):
    first = index_file.read_text(encoding="utf-8", errors="replace")[:64].lstrip().lower()
    if first.startswith("<!doctype html"):
        continue
    route = route_from_index(index_file)
    html = fetch_decoded(route)
    if html is None:
        continue
    rewritten = m.rewrite_html(html, route, index_file)
    index_file.write_text(rewritten, encoding="utf-8", newline="\n")
    repaired.append(route)

print(f"Repaired {len(repaired)} pages")
for route in repaired:
    print(route)
