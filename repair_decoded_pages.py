from pathlib import Path

import mirror_urzano as m

ROOT = Path(__file__).resolve().parent

PAGES = {
    "tmp_home.html": ("index.html", "/"),
    "tmp_about.html": ("about-us/index.html", "/about-us"),
    "tmp_contact.html": ("contact-us/index.html", "/contact-us"),
}

for source_name, (target_name, route) in PAGES.items():
    source = ROOT / source_name
    if not source.exists():
        continue
    target = m.DOCS / target_name
    target.parent.mkdir(parents=True, exist_ok=True)
    html = source.read_text(encoding="utf-8", errors="replace")
    rewritten = m.rewrite_html(html, route, target)
    target.write_text(rewritten, encoding="utf-8", newline="\n")

print("Repaired decoded pages:", ", ".join(target for _, (target, _) in PAGES.items()))
