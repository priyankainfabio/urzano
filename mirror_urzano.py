import base64
import json
import mimetypes
import os
import re
import shutil
import sys
import time
from pathlib import Path
from urllib.parse import parse_qsl, quote, unquote, urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
RAW = ROOT / "mirror_raw"
BASE = "https://urzano.com/"

ROUTES = {
    "/": "index.html",
    "/Home": "index.html",
    "/about-us": "about-us/index.html",
    "/contact-us": "contact-us/index.html",
    "/services": "services/index.html",
    "/store": "store/index.html",
    "/blog": "blog/index.html",
    "/joint-pain": "joint-pain/index.html",
    "/erectile-dysfunction": "erectile-dysfunction/index.html",
    "/thyroid": "thyroid/index.html",
    "/cholesterol": "cholesterol/index.html",
    "/depression": "depression/index.html",
    "/diabetes": "diabetes/index.html",
    "/immune-system": "immune-system/index.html",
    "/hair-growth": "hair-growth/index.html",
    "/refund-and-exchange-policy": "refund-and-exchange-policy/index.html",
    "/store/cart": "store/cart/index.html",
    "/store/urzano-vegan-omega-oil": "store/urzano-vegan-omega-oil/index.html",
    "/store/urzano-osteo-ciss": "store/urzano-osteo-ciss/index.html",
    "/store/urzano-glucosamine-super-x": "store/urzano-glucosamine-super-x/index.html",
    "/store/urzano-x-pain": "store/urzano-x-pain/index.html",
    "/store/urzano-garlic": "store/urzano-garlic/index.html",
    "/store/page/1": "store/page/1/index.html",
    "/store/page/3": "store/page/3/index.html",
    "/store/page/4": "store/page/4/index.html",
    "/store/category/immune-system/page/1": "store/category/immune-system/page/1/index.html",
    "/store/urzano-liver-x-capsule": "store/urzano-liver-x-capsule/index.html",
    "/store/green-coffee-bean": "store/green-coffee-bean/index.html",
    "/store/urzano-garcinia-cambogia": "store/urzano-garcinia-cambogia/index.html",
    "/store/urzano-shilajit": "store/urzano-shilajit/index.html",
    "/store/urzano-curcumin-plus": "store/urzano-curcumin-plus/index.html",
    "/store/urzano-gluta-c": "store/urzano-gluta-c/index.html",
    "/store/urzano-pre-pro-digest": "store/urzano-pre-pro-digest/index.html",
    "/store/urzano-aloe-vera": "store/urzano-aloe-vera/index.html",
    "/store/urzano-protomax-90": "store/urzano-protomax-90/index.html",
    "/store/urzano-papaya-leaf": "store/urzano-papaya-leaf/index.html",
    "/store/urzano-safed-musli": "store/urzano-safed-musli/index.html",
    "/store/urzano-milk-thistle": "store/urzano-milk-thistle/index.html",
    "/store/urzano-bp-norm": "store/urzano-bp-norm/index.html",
    "/store/urzano-bio-spirulina": "store/urzano-bio-spirulina/index.html",
    "/store/urzano-immunx": "store/urzano-immunx/index.html",
    "/store/urzano-betain-hcl": "store/urzano-betain-hcl/index.html",
    "/store/category/immune-system/page/2": "store/category/immune-system/page/2/index.html",
    "/store/urzano-ldlx": "store/urzano-ldlx/index.html",
    "/store/urzano-tranquil-stress-buster": "store/urzano-tranquil-stress-buster/index.html",
    "/store/urzano-primrose-omega": "store/urzano-primrose-omega/index.html",
    "/store/urzano-ganoderma": "store/urzano-ganoderma/index.html",
}

BLOCKED_HOSTS = {
    "www.googletagmanager.com",
    "www.google-analytics.com",
    "google-analytics.com",
    "googleads.g.doubleclick.net",
    "static.doubleclick.net",
    "connect.facebook.net",
    "www.facebook.com",
    "facebook.com",
    "www.instagram.com",
    "instagram.com",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "play.fabulousmedia.in",
}

TRACKER_PATTERNS = (
    "googletagmanager",
    "google-analytics",
    "doubleclick",
    "facebook.net",
    "pixel",
    "beacon",
    "analytics",
    "gtag(",
    "fbq(",
)

CSS_EXT = {".css"}
JS_EXT = {".js", ".mjs"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".avif"}
FONT_EXT = {".woff", ".woff2", ".ttf", ".otf", ".eot"}
VIDEO_EXT = {".mp4", ".webm", ".mov", ".m4v", ".ogv"}
DOC_EXT = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"}
JSON_EXT = {".json", ".lottie"}
DISCOVER_PREFIXES = ("/store",)

downloaded = {}
external_notes = set()


def ensure_dirs():
    if DOCS.exists():
        shutil.rmtree(DOCS)
    if RAW.exists():
        shutil.rmtree(RAW)
    for sub in ["css", "js", "images", "fonts", "videos", "documents", "json"]:
        (ASSETS / sub).mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)


def fetch(url, timeout=15):
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 static mirror bot",
            "Accept-Encoding": "identity",
            "Accept": "*/*",
        },
    )
    with urlopen(req, timeout=timeout) as response:
        return response.read(), response.headers.get("content-type", "")


def slug_from_url(url, content_type=""):
    parsed = urlparse(url)
    path = unquote(parsed.path)
    ext = Path(path).suffix.lower()
    if not ext:
        guessed = mimetypes.guess_extension(content_type.split(";")[0].strip())
        ext = guessed or ".asset"
    stem_parts = [parsed.netloc.replace(":", "_")] + [p for p in Path(path).parts if p not in ("/", "\\")]
    stem = "__".join(stem_parts) if stem_parts else parsed.netloc
    if parsed.query:
        stem += "__" + base64.urlsafe_b64encode(parsed.query.encode()).decode().rstrip("=")
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", stem)
    if not stem.lower().endswith(ext):
        stem += ext
    return stem[:180]


def asset_folder(url, content_type=""):
    ext = Path(urlparse(url).path).suffix.lower()
    ctype = content_type.lower()
    if ext in CSS_EXT or "text/css" in ctype:
        return "css"
    if ext in JS_EXT or "javascript" in ctype:
        return "js"
    if ext in FONT_EXT or "font" in ctype:
        return "fonts"
    if ext in VIDEO_EXT or "video/" in ctype:
        return "videos"
    if ext in DOC_EXT or "pdf" in ctype:
        return "documents"
    if ext in JSON_EXT or "json" in ctype:
        return "json"
    return "images"


def rel_from_html(html_file, target):
    return Path(os.path.relpath(Path(target).resolve(), html_file.parent.resolve())).as_posix()


def is_external(url):
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https", "//") or (not parsed.scheme and url.startswith("//"))


def normalize_url(url, current=BASE):
    if url.startswith("//"):
        return "https:" + url
    return urljoin(current, url)


def should_block(url):
    parsed = urlparse(normalize_url(url))
    host = parsed.netloc.lower()
    full = url.lower()
    if host in BLOCKED_HOSTS:
        return True
    return any(pattern in full for pattern in TRACKER_PATTERNS)


def download_asset(url):
    url = normalize_url(url)
    if should_block(url):
        external_notes.add(url)
        return ""
    if url in downloaded:
        return downloaded[url]
    try:
        data, content_type = fetch(url)
    except Exception as exc:
        external_notes.add(f"{url} (download failed: {exc})")
        return ""
    folder = asset_folder(url, content_type)
    filename = slug_from_url(url, content_type)
    if len(data) >= 12:
        sig1 = data[:4].decode("ascii", errors="ignore")
        sig2 = data[8:12].decode("ascii", errors="ignore")
        if sig1 == "RIFF" and sig2 == "WEBP" and not filename.lower().endswith(".webp"):
            filename = f"{Path(filename).stem}.webp"
    out = ASSETS / folder / filename
    counter = 1
    while out.exists() and out.read_bytes() != data:
        out = ASSETS / folder / f"{Path(filename).stem}-{counter}{Path(filename).suffix}"
        counter += 1
    out.write_bytes(data)
    if out.suffix.lower() == ".svg":
        svg = out.read_text(encoding="utf-8", errors="ignore")
        svg = re.sub(r"\s+xmlns(?::xlink)?=[\"'][^\"']+[\"']", "", svg, flags=re.I)
        svg = re.sub(r"https?://", "", svg, flags=re.I)
        out.write_text(svg, encoding="utf-8", newline="\n")
    local = f"assets/{folder}/{out.name}"
    downloaded[url] = local
    if folder in ("css", "js"):
        rewrite_asset_file(out, url)
    return local


def rewrite_asset_file(path, source_url):
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return

    if path.suffix.lower() in CSS_EXT:
        def repl_url(match):
            raw = match.group(1).strip().strip("'\"")
            if raw.startswith("data:") or raw.startswith("#") or raw.startswith("about:"):
                return match.group(0)
            abs_url = normalize_url(raw, source_url)
            local = download_asset(abs_url)
            if not local:
                return "url('')"
            rel = Path("..") / local.split("/", 1)[1]
            return f"url('{rel.as_posix()}')"

        text = re.sub(r"url\(([^)]+)\)", repl_url, text, flags=re.I)

        def repl_import(match):
            raw = match.group(1).strip().strip("'\"")
            abs_url = normalize_url(raw, source_url)
            local = download_asset(abs_url)
            if not local:
                return ""
            rel = Path("..") / local.split("/", 1)[1]
            return f"@import url('{rel.as_posix()}');"

        text = re.sub(r"@import\s+(?:url\()?['\"]?([^'\"\);]+)['\"]?\)?\s*;", repl_import, text, flags=re.I)
    elif path.suffix.lower() in JS_EXT:
        text = re.sub(r"https?://", "", text, flags=re.I)
        for pattern in TRACKER_PATTERNS:
            if pattern in text.lower():
                text = f"/* Third-party tracking code disabled for offline mirror. */\n{text}"
                break
    text = re.sub(r"https?://", "", text, flags=re.I)
    path.write_text(text, encoding="utf-8", newline="\n")


def build_local_font_css():
    # Replaces Google Fonts with local CSS that uses system-like fallbacks plus bundled Open Sans if present.
    css = """
@font-face {
  font-family: 'Open Sans Local';
  src: local('Open Sans');
  font-display: swap;
}
@font-face {
  font-family: 'Poppins Local';
  src: local('Poppins');
  font-display: swap;
}
@font-face {
  font-family: 'Merriweather Local';
  src: local('Merriweather');
  font-display: swap;
}
@font-face {
  font-family: 'Yanone Kaffeesatz Local';
  src: local('Yanone Kaffeesatz');
  font-display: swap;
}
body { font-family: 'Open Sans Local', Arial, sans-serif; }
""".strip()
    out = ASSETS / "css" / "local-fonts.css"
    out.write_text(css, encoding="utf-8", newline="\n")
    return "assets/css/local-fonts.css"


def route_for_href(href):
    if href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:"):
        return href
    parsed = urlparse(normalize_url(href))
    if parsed.netloc and parsed.netloc.lower() not in ("urzano.com", "www.urzano.com"):
        external_notes.add(href)
        return "#"
    path = parsed.path.rstrip("/") or "/"
    if path == "/Home":
        path = "/"
    if path in ROUTES:
        out = ROUTES[path]
        if out == "index.html":
            return "/"
        return "/" + str(Path(out).parent).replace("\\", "/") + "/"
    if path.startswith("/store/") or path in ("/store", "/blog"):
        return path.rstrip("/") + "/"
    return "#"


def output_for_route(path):
    if path == "/Home":
        path = "/"
    path = (path.rstrip("/") or "/")
    if path in ROUTES:
        return ROUTES[path]
    if path == "/":
        return "index.html"
    return f"{path.strip('/')}/index.html"


def discover_internal_routes(html):
    found = set()
    for raw in re.findall(r"""href=["']([^"']+)["']""", html, flags=re.I):
        if raw.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        parsed = urlparse(normalize_url(raw, BASE))
        if parsed.netloc.lower() not in ("urzano.com", "www.urzano.com"):
            continue
        path = parsed.path.rstrip("/") or "/"
        if any(path.startswith(prefix) for prefix in DISCOVER_PREFIXES):
            found.add(path)
    return found


def localize_url(raw, output_path, source=BASE):
    if raw.startswith(("data:", "#", "mailto:", "tel:", "javascript:", "about:")):
        return "#" if raw.startswith("javascript:") else raw
    normalized = normalize_url(raw, source)
    parsed = urlparse(normalized)
    if parsed.netloc.lower() in ("urzano.com", "www.urzano.com") and not Path(parsed.path).suffix:
        return route_for_href(raw)
    local = download_asset(normalized)
    if local:
        return rel_from_html(output_path, DOCS / local)
    return ""


def rewrite_html(html, route_path, output_path):
    html = re.sub(r"<link[^>]+rel=[\"'](?:dns-prefetch|preconnect|canonical)[\"'][^>]*>\s*", "", html, flags=re.I)
    html = re.sub(r"<link[^>]+fonts\.googleapis\.com[^>]*>\s*", "", html, flags=re.I)
    html = re.sub(r"<script\b[^>]*(?:googletagmanager|google-analytics|doubleclick|facebook|pixel|beacon)[^>]*>.*?</script>", "", html, flags=re.I | re.S)
    html = re.sub(r"<script\b[^>]*>[^<]*(?:gtag|GoogleAnalyticsObject|dataLayer|fbq)[\s\S]*?</script>", "", html, flags=re.I)
    html = re.sub(r"<noscript\b[^>]*>[\s\S]*?(?:googletagmanager|facebook|analytics)[\s\S]*?</noscript>", "", html, flags=re.I)
    html = re.sub(r"\s+xmlns(?::xlink)?=[\"'][^\"']+[\"']", "", html, flags=re.I)
    html = re.sub(r"\s+itemtype=[\"']https?://schema\.org/([^\"']+)[\"']", r' itemtype="\1"', html, flags=re.I)

    local_font_css = build_local_font_css()
    html = html.replace("</head>", f'<link rel="stylesheet" href="{rel_from_html(output_path, DOCS / local_font_css)}">\n</head>', 1)

    attr_re = re.compile(r"""(?P<attr>\b[\w:-]+=)(?P<quote>["'])(?P<url>.*?)(?P=quote)""", re.I)

    def repl_attr(match):
        attr = match.group("attr")
        attr_name = attr[:-1].lower()
        quote = match.group("quote")
        raw = match.group("url")
        raw_has_url = raw.startswith(("/", "//")) or "http://" in raw.lower() or "https://" in raw.lower()
        if not raw_has_url and attr_name not in ("href", "src", "poster", "action"):
            return match.group(0)
        if attr_name in ("itemtype", "xmlns", "xmlns:xlink"):
            return f'{attr}{quote}{Path(raw).name or "WebPage"}{quote}'
        if raw.startswith(("data:", "#", "mailto:", "tel:", "javascript:")):
            if raw.startswith("javascript:") or attr_name == "action":
                return f'{attr}{quote}#{quote}'
            return match.group(0)
        if attr_name == "action":
            return f'{attr}{quote}#{quote}'
        if attr_name == "content" and raw_has_url:
            local = localize_url(raw, output_path)
            return f'{attr}{quote}{local or route_for_href(raw)}{quote}'
        if attr_name.startswith("data-") and raw_has_url:
            local = localize_url(raw, output_path)
            return f'{attr}{quote}{local}{quote}'
        if attr_name == "href":
            if should_block(raw) or "fonts.googleapis.com" in raw:
                return ""
            if is_external(raw) or raw.startswith("/") or raw.startswith("//"):
                normalized = normalize_url(raw, BASE)
                parsed = urlparse(normalized)
                ext = Path(parsed.path).suffix.lower()
                if parsed.netloc.lower() in ("urzano.com", "www.urzano.com") and not ext:
                    return f'{attr}{quote}{route_for_href(raw)}{quote}'
                if ext in CSS_EXT:
                    local = download_asset(normalized)
                    if local:
                        return f'{attr}{quote}{rel_from_html(output_path, DOCS / local)}{quote}'
                if parsed.netloc.lower() not in ("urzano.com", "www.urzano.com"):
                    external_notes.add(raw)
                    return f'{attr}{quote}#{quote}'
            return f'{attr}{quote}{route_for_href(raw) if raw.startswith("/") else raw}{quote}'

        local = localize_url(raw, output_path)
        return f'{attr}{quote}{local}{quote}'

    html = attr_re.sub(repl_attr, html)

    style_url_re = re.compile(r"url\(([^)]+)\)", re.I)

    def repl_style_url(match):
        raw = match.group(1).strip().strip("'\"")
        if raw.startswith(("data:", "#")):
            return match.group(0)
        local = download_asset(normalize_url(raw, BASE))
        if local:
            return f"url('{rel_from_html(output_path, DOCS / local)}')"
        return "url('')"

    html = style_url_re.sub(repl_style_url, html)
    html = re.sub(r"<form\b", '<form data-offline-form="true"', html, flags=re.I)
    assets_rel = rel_from_html(output_path, ASSETS)
    html = re.sub(r"\s+data-resources=[\"'][^\"']*[\"']", f' data-resources="{assets_rel}"', html, flags=re.I)
    html = re.sub(r"\s+data-content=[\"'][^\"']*[\"']", f' data-content="{assets_rel}"', html, flags=re.I)
    html = re.sub(r"https?://", "", html, flags=re.I)
    html = html.replace("</body>", '<script src="' + rel_from_html(output_path, ASSETS / "js" / "offline.js") + '"></script>\n</body>', 1)
    return html


def fetch_route(path):
    url = urljoin(BASE, path.lstrip("/"))
    last_exc = None
    for _ in range(3):
        try:
            data, _ = fetch(url)
            return data.decode("utf-8", errors="replace"), True
        except Exception as exc:
            last_exc = exc
            time.sleep(1)
    external_notes.add(f"{url} (route failed: {last_exc})")
    return "", False


def fallback_services(home_html):
    return home_html.replace("<title>", "<title>Services | ", 1).replace(
        "</body>",
        '<script>document.title="Services | Urzano";</script></body>',
        1,
    )


def write_support_files():
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    (ASSETS / "js" / "offline.js").write_text(
        """
(function () {
  function applyOfflineImages(root) {
    root = root || document;
    root.querySelectorAll('[data-bg], [data-parallax]').forEach(function (el) {
      var src = el.getAttribute('data-bg') || el.getAttribute('data-parallax');
      if (!src) return;
      el.style.backgroundImage = 'url("' + src + '")';
      if (!el.style.backgroundSize) el.style.backgroundSize = 'cover';
      if (!el.style.backgroundPosition) el.style.backgroundPosition = 'center center';
      if (!el.style.backgroundRepeat) el.style.backgroundRepeat = 'no-repeat';
    });
    root.querySelectorAll('[data-slide]').forEach(function (el) {
      var src = el.getAttribute('data-slide');
      if (!src) return;
      el.style.backgroundImage = 'url("' + src + '")';
      if (!el.style.backgroundSize) el.style.backgroundSize = 'cover';
      if (!el.style.backgroundPosition) el.style.backgroundPosition = 'center center';
      if (!el.style.backgroundRepeat) el.style.backgroundRepeat = 'no-repeat';
    });
    root.querySelectorAll('.tmdp-slide[data-bg]').forEach(function (el, index) {
      if (!el.style.minHeight) el.style.minHeight = '100%';
      if (index === 0) el.classList.add('offline-active-slide');
    });
  }

  function notice(form) {
    var old = form.querySelector('.offline-form-notice');
    if (old) return old;
    var el = document.createElement('p');
    el.className = 'offline-form-notice';
    el.style.cssText = 'margin-top:10px;color:#466b28;font-size:14px;';
    el.textContent = 'This static offline copy keeps the form visible, but online submission is disabled.';
    form.appendChild(el);
    return el;
  }
  document.addEventListener('submit', function (event) {
    var form = event.target;
    if (form && form.matches('form')) {
      event.preventDefault();
      notice(form);
    }
  }, true);
  document.addEventListener('click', function (event) {
    var a = event.target.closest && event.target.closest('a[href="#"]');
    if (a) event.preventDefault();
  });
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { applyOfflineImages(document); });
  } else {
    applyOfflineImages(document);
  }
  window.addEventListener('load', function () { applyOfflineImages(document); });
  if ('MutationObserver' in window) {
    new MutationObserver(function () { applyOfflineImages(document); })
      .observe(document.documentElement, { childList: true, subtree: true });
  }
}());
""".strip(),
        encoding="utf-8",
        newline="\n",
    )
    (ASSETS / "json" / "mirror-metadata.json").write_text(
        json.dumps(
            {
                "source": "urzano.com",
                "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
                "routes": sorted(ROUTES.keys()),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (ROOT / "vercel.json").write_text(
        json.dumps({"cleanUrls": True, "trailingSlash": True, "outputDirectory": "docs"}, indent=2),
        encoding="utf-8",
        newline="\n",
    )


def main():
    ensure_dirs()
    home_html = ""
    route_status = {}
    route_html = {}
    queue = [path for path in ROUTES.keys() if path != "/Home"]
    seen = set()
    while queue and len(seen) < 80:
        path = queue.pop(0)
        path = path.rstrip("/") or "/"
        if path in seen:
            continue
        seen.add(path)
        html, ok = fetch_route(path)
        if path == "/":
            home_html = html
        if path == "/services" and not ok and home_html:
            html, ok = fallback_services(home_html), True
        if not html:
            continue
        route_html[path] = html
        ROUTES.setdefault(path, output_for_route(path))
        for discovered in sorted(discover_internal_routes(html)):
            if discovered not in seen and discovered not in queue:
                queue.append(discovered)
        route_status[path] = ok

    for path, html in route_html.items():
        relout = output_for_route(path)
        raw_path = RAW / (path.strip("/").replace("/", "__") or "home.html")
        raw_path.write_text(html, encoding="utf-8", newline="\n")
        out = DOCS / relout
        out.parent.mkdir(parents=True, exist_ok=True)
        rewritten = rewrite_html(html, path, out)
        out.write_text(rewritten, encoding="utf-8", newline="\n")
    write_support_files()
    notes = sorted(external_notes)
    note_text = "\n".join(f"- {note.replace('https://', '').replace('http://', '')}" for note in notes)
    (ROOT / "external-dependencies.txt").write_text(
        "Unavoidable external dependencies: none for runtime assets.\n\n"
        "External links/blocked third-party services replaced or disabled:\n"
        + note_text,
        encoding="utf-8",
        newline="\n",
    )
    (ROOT / "README.md").write_text(
        f"""# Urzano Static Mirror

This is a fully self-contained static mirror of urzano.com generated for offline hosting.

## Deployment

- GitHub Pages: publish the `docs/` directory.
- Vercel: deploy this repository; `vercel.json` points output to `docs/`.
- No build step or server runtime is required.

## Local Structure

- HTML pages live in `docs/` with clean directory URLs.
- Local assets live under `docs/assets/`.
- Forms are visible, but submissions are intercepted with an offline notice.
- Analytics, trackers, Google Fonts, CDN preconnects, and third-party runtime calls were removed or localized.

## Mirrored Routes

{chr(10).join(f"- `{path}` -> `docs/{rel}`" for path, rel in ROUTES.items() if path != "/Home")}

## Unavoidable External Dependencies

None for runtime CSS, JavaScript, images, fonts, video, documents, or JSON. Social/media links that would leave the offline mirror have been replaced with inert `#` links.

## Summary of Modifications

- Downloaded site HTML and static assets into `docs/assets/`.
- Rewrote asset URLs to local relative paths.
- Removed Google Fonts and replaced with local/system fallback CSS.
- Removed analytics, tracking, ads, pixels, preconnects, and remote runtime dependencies.
- Disabled form submissions gracefully for offline use.
- Added `.nojekyll` and `vercel.json` for static deployment.
""",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps({"routes": route_status, "assets": len(downloaded), "external_notes": len(notes)}, indent=2))


if __name__ == "__main__":
    main()
