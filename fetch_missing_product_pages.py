import subprocess
import sys
from pathlib import Path

import mirror_urzano

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
TMP = ROOT / ".tmp_missing_pages"
BASE = "https://urzano.com"

ROUTES = [
    "/store/urzano-osteo-ciss/",
    "/store/urzano-vigor-x/",
    "/store/urzano-dura-max/",
    "/store/urzano-biotin-hair-plus/",
    "/store/urzano-renew-forte/",
    "/store/urzano-x-carb/",
    "/store/urzano-ashwagandha-extract-vigor-vitality-naturals-super-food/",
    "/store/keto-slim/",
]


def output_for_route(route):
    clean = route.strip("/")
    return DOCS / clean / "index.html"


TMP.mkdir(exist_ok=True)

for route in ROUTES:
    target = output_for_route(route)
    tmp_file = TMP / (route.strip("/").replace("/", "__") + ".html")
    url = BASE + route
    if not tmp_file.exists():
        subprocess.run(
            ["curl.exe", "-L", "--compressed", "-o", str(tmp_file), url],
            check=True,
        )
    html = tmp_file.read_text(encoding="utf-8", errors="replace")
    if not html.lstrip().lower().startswith("<!doctype html"):
        print(f"Failed to fetch decoded HTML for {route}", file=sys.stderr)
        sys.exit(1)

    target.parent.mkdir(parents=True, exist_ok=True)
    rewritten = mirror_urzano.rewrite_html(html, route.rstrip("/"), target)
    target.write_text(rewritten, encoding="utf-8")
    print(f"Wrote {target.relative_to(ROOT)}")
