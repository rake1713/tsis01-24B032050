#!/usr/bin/env python3
"""Build the static personal website into src/.

Python 3 standard library only. Usage:

    python3 build.py                    # root-relative canonical/hreflang URLs
    SITE_URL=https://example.org python3 build.py   # absolute URLs

Template syntax (site-src/templates/*.html):
    {{key}}       text from the current language JSON (HTML-escaped) or a value
                  computed by this script (lists, links, icons)
    {{kk:key}}    text from a specific language (used by root and 404 pages)
    {{> name}}    include site-src/templates/partials/name.html

The build stops with an error if the JSON files do not have the same keys,
if a placeholder has no value, or if any {{...}} is left in the output.
"""

import hashlib
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "site-src"   # sources: texts, templates, assets
CONTENT_DIR = SRC / "content"
TEMPLATE_DIR = SRC / "templates"
PARTIAL_DIR = TEMPLATE_DIR / "partials"
ASSET_DIR = SRC / "assets"
DIST = ROOT / "src"        # built website, exactly as uploaded to htdocs (guide: site-src/)

LANGS = ["kk", "ru", "en"]
PAGES = ["index", "education", "projects", "activities", "plans", "contact"]

# Public base URL of the deployed site, e.g. https://name.example.com
# Leave empty to write root-relative canonical and hreflang URLs.
SITE_URL = os.environ.get("SITE_URL", "").strip().rstrip("/")

# Main font file to preload per language (Kazakh and Russian need Cyrillic).
FONT_PRELOAD = {
    "kk": ["inter-cyrillic.woff2", "inter-cyrillic-ext.woff2"],  # ә ғ қ ң ө ү һ are in cyrillic-ext
    "ru": ["inter-cyrillic.woff2"],
    "en": ["inter-latin.woff2"],
}

PLACEHOLDER = re.compile(r"\{\{\s*(.*?)\s*\}\}")
PARTIAL = re.compile(r"\{\{>\s*([\w-]+)\s*\}\}")

# Hand-drawn decorative icons. aria-hidden because the link text says everything.
ICONS = {
    "icon_arrow": '<svg class="icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="18" height="18">'
                  '<path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" '
                  'stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "icon_external": '<svg class="icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="16" height="16">'
                     '<path d="M14 5h5v5M19 5l-8 8M17 14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1h4" '
                     'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                     'stroke-linejoin="round"/></svg>',
    "icon_send": '<svg class="icon icon-lg" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="24" height="24">'
                 '<path d="M21 4 3 11l6 2.5M21 4l-3.5 16-8.5-6.5M21 4 9 13.5V19l3-3.2" fill="none" '
                 'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "icon_code": '<svg class="icon icon-lg" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="24" height="24">'
                 '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16" fill="none" stroke="currentColor" '
                 'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}


def logo_svg(css_class):
    """The RT logo (site-src/assets/img/logo.svg) inlined as decorative SVG:
    aria-hidden because the brand text next to it is the accessible name."""
    svg = (ASSET_DIR / "img" / "logo.svg").read_text(encoding="utf-8").strip()
    return svg.replace("<svg ", f'<svg class="{css_class}" aria-hidden="true" focusable="false" width="64" height="64" ', 1)


class BuildError(Exception):
    """A problem in the sources. main() prints it and exits with code 1."""


def esc(value):
    """HTML-escape a value for text and attribute positions."""
    return html.escape(str(value), quote=True)


# ---------------------------------------------------------------- content

# Keys that every language must have and that must not be empty
# (they become <title> and <meta name="description">).
REQUIRED_KEYS = ("name",) + tuple(f"{p}_title" for p in PAGES) + tuple(f"{p}_desc" for p in PAGES)


def load_content():
    """Read site-src/content/<lang>.json for every language into {lang: dict}."""
    content = {}
    for lang in LANGS:
        path = CONTENT_DIR / f"{lang}.json"
        try:
            content[lang] = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise BuildError(f"content file not found: {path.relative_to(ROOT)}")
        except json.JSONDecodeError as exc:
            raise BuildError(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
    return content


def shape_errors(ref, other, path, ref_lang, lang):
    """Compare the structure of two JSON values (keys, list lengths, types)."""
    errors = []
    if isinstance(ref, dict):
        if not isinstance(other, dict):
            return [f"{lang}: '{path}' must be an object like in {ref_lang}"]
        for key in ref:
            if key not in other:
                errors.append(f"{lang}: missing key '{path}{key}' (present in {ref_lang})")
            else:
                errors += shape_errors(ref[key], other[key], f"{path}{key}.", ref_lang, lang)
        for key in other:
            if key not in ref:
                errors.append(f"{ref_lang}: missing key '{path}{key}' (present in {lang})")
    elif isinstance(ref, list):
        if not isinstance(other, list):
            return [f"{lang}: '{path.rstrip('.')}' must be a list like in {ref_lang}"]
        if len(ref) != len(other):
            errors.append(f"{lang}: list '{path.rstrip('.')}' has {len(other)} items, {ref_lang} has {len(ref)}")
        for i, (a, b) in enumerate(zip(ref, other)):
            errors += shape_errors(a, b, f"{path}{i}.", ref_lang, lang)
    elif isinstance(ref, str) != isinstance(other, str):
        errors.append(f"{lang}: '{path.rstrip('.')}' has a different type than in {ref_lang}")
    return errors


def validate_keys(content):
    """Stop the build if the languages differ in shape or a required key is empty."""
    ref_lang = LANGS[0]
    errors = []
    for lang in LANGS[1:]:
        errors += shape_errors(content[ref_lang], content[lang], "", ref_lang, lang)
    for lang in LANGS:
        for key in REQUIRED_KEYS:
            if not str(content[lang].get(key, "")).strip():
                errors.append(f"{lang}: key '{key}' is required and must not be empty")
    if errors:
        raise BuildError("content files do not match:\n  " + "\n  ".join(errors))


# ---------------------------------------------------------------- urls

def page_path(lang, page):
    """Root-absolute URL of a page: /kk/ for Home, /kk/projects.html otherwise."""
    return f"/{lang}/" if page == "index" else f"/{lang}/{page}.html"


def absolute(path):
    """Prefix a root-absolute path with SITE_URL (no-op when SITE_URL is empty)."""
    return f"{SITE_URL}{path}"


def hreflang_links(page):
    """hreflang alternates of a page in every language + x-default (the root page)."""
    lines = []
    for lang in LANGS:
        lines.append(f'<link rel="alternate" hreflang="{lang}" href="{esc(absolute(page_path(lang, page)))}">')
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{esc(absolute("/"))}">')
    return "\n".join(lines)


def canonical_link(lang, page):
    """<link rel="canonical"> of one language page."""
    return f'<link rel="canonical" href="{esc(absolute(page_path(lang, page)))}">'


# ---------------------------------------------------------------- lists

def html_list(tag, css_class, items, indent):
    """Wrap ready <li> strings in <ul>/<ol>, one item per line.

    indent is the indentation of the closing tag inside the template;
    items get two more spaces.
    """
    inner = "\n" + indent + "  "
    return f'<{tag} class="{css_class}">{inner}' + inner.join(items) + f"\n{indent}</{tag}>"


def render_lang_switch(lang, page, content):
    """Links to the same page in every language; the current one is marked."""
    items = []
    for other in LANGS:
        short = esc(content[lang][f"lang_{other}_short"])
        name = esc(content[other][f"lang_{other}_name"])
        current = ' aria-current="true"' if other == lang else ""
        items.append(
            f'<a href="{page_path(other, page)}" hreflang="{other}" lang="{other}" '
            f'data-lang="{other}" data-testid="lang-{other}" title="{name}"{current}>'
            f'{short}<span class="visually-hidden"> ({name})</span></a>'
        )
    return "\n      ".join(items)


def render_subjects(t):
    """Education page: completed subjects."""
    rows = [f'<li class="subject reveal"><h3>{esc(s["name"])}</h3><p>{esc(s["desc"])}</p></li>'
            for s in t["subjects"]]
    return html_list("ul", "subjects", rows, "    ")


def render_work(t):
    """Activities page: work and extracurricular items."""
    rows = [
        '<li class="work-item reveal">'
        f'<h3>{esc(w["org"])} <span class="work-role">· {esc(w["role"])}</span></h3>'
        f'<p class="work-period">{esc(w["period"])}</p>'
        f'<p>{esc(w["text"])}</p></li>'
        for w in t["work"]
    ]
    return html_list("ul", "work-list", rows, "    ")


def render_project(p, t):
    """One project card. An optional link must be https and opens in a new tab."""
    parts = [f'<h3>{esc(p["name"])}</h3>', f'<p>{esc(p["desc"])}</p>']
    if p["note"]:
        parts.append(f'<p class="project-note">{esc(p["note"])}</p>')
    parts.append(
        f'<p class="tech"><span class="visually-hidden">{esc(t["tech_label"])}: </span>'
        + '<span class="visually-hidden">, </span>'.join(f"<span>{esc(x.strip())}</span>" for x in p["tech"].split(","))
        + "</p>"
    )
    if p["link"]:
        if not p["link"].startswith("https://"):
            raise BuildError(f"project link must use https: {p['link']}")
        parts.append(
            f'<p class="project-link"><a href="{esc(p["link"])}" target="_blank" rel="noopener noreferrer">'
            f'{esc(p["link_label"])} {ICONS["icon_external"]}'
            f'<span class="visually-hidden"> {esc(t["new_tab_hint"])}</span></a></p>'
        )
    return '<li class="card project reveal">' + "".join(parts) + "</li>"


def render_projects(t):
    """Projects page: grid of project cards."""
    return html_list("ul", "cards cards-3 projects", [render_project(p, t) for p in t["projects"]], "    ")


def render_plans(t):
    """Plans page: timeline."""
    rows = [
        '<li class="timeline-item reveal">'
        f'<p class="timeline-period">{esc(p["period"])}</p>'
        f'<h2>{esc(p["title"])}</h2>'
        f'<p>{esc(p["text"])}</p></li>'
        for p in t["plans"]
    ]
    return html_list("ol", "timeline", rows, "  ")


def render_privacy(t):
    """Contact page: privacy statement items."""
    return html_list("ul", "privacy-list", [f"<li>{esc(x)}</li>" for x in t["privacy_items"]], "    ")


def render_lists(t):
    """All generated lists of one language, by placeholder name."""
    return {
        "subjects_list": render_subjects(t),
        "work_list": render_work(t),
        "projects_list": render_projects(t),
        "plans_list": render_plans(t),
        "privacy_list": render_privacy(t),
    }


# ---------------------------------------------------------------- templates

def read_template(name):
    """Read site-src/templates/<name> and insert its {{> partial}} includes."""
    path = TEMPLATE_DIR / name
    if not path.exists():
        raise BuildError(f"template not found: {path.relative_to(ROOT)}")
    text = path.read_text(encoding="utf-8")

    def include(match):
        part = PARTIAL_DIR / f"{match.group(1)}.html"
        if not part.exists():
            raise BuildError(f"{name}: partial not found: {part.relative_to(ROOT)}")
        return part.read_text(encoding="utf-8")

    return PARTIAL.sub(include, text)


def fill(template, raw, text, content, where):
    """Replace placeholders.

    {{lang:key}} -> escaped text from that language, {{key}} -> raw[key] as is
    (ready HTML made by this script) or the escaped text[key]. Any missing value
    or leftover braces stop the build.
    """
    missing = []

    def repl(match):
        key = match.group(1)
        if ":" in key:
            lang, _, key_in_lang = key.partition(":")
            value = content.get(lang, {}).get(key_in_lang)
        elif key in raw:
            return raw[key]
        else:
            value = text.get(key)
        if not isinstance(value, str):
            missing.append(key)
            return match.group(0)
        return esc(value)

    out = PLACEHOLDER.sub(repl, template)
    if missing:
        raise BuildError(f"{where}: no value for placeholder(s): " + ", ".join(sorted(set(missing))))
    left = re.findall(r"\{\{.*?\}\}|\{\{|\}\}", out)
    if left:
        raise BuildError(f"{where}: unfilled placeholder(s) left in output: " + ", ".join(sorted(set(left))))
    return out


def check_output(html_text, where):
    """Rules every page must follow: one <h1>, safe rel on target=_blank links."""
    count = len(re.findall(r"<h1[\s>]", html_text))
    if count != 1:
        raise BuildError(f"{where}: expected exactly one <h1>, found {count}")
    for tag in re.findall(r"<a\s[^>]*target=\"_blank\"[^>]*>", html_text):
        if 'rel="noopener noreferrer"' not in tag:
            raise BuildError(f"{where}: external link without rel=\"noopener noreferrer\": {tag}")


def render_page(template_name, raw, text, content, where):
    """Fill one template and check the result."""
    out = fill(read_template(template_name), raw, text, content, where)
    check_output(out, where)
    return out


def page_values(lang, page, content, lists, version):
    """Ready-made (not escaped again) values for one language page."""
    t = content[lang]
    raw = dict(ICONS)
    raw.update(lists)
    raw["logo"] = logo_svg("brand-mark")
    raw.update({
        "lang": lang,
        "title_full": esc(f"{t[page + '_title']} – {t['name']}"),
        "meta_desc": esc(t[page + "_desc"]),
        "head_links": canonical_link(lang, page) + "\n" + hreflang_links(page),
        "lang_switch": render_lang_switch(lang, page, content),
        "asset_v": version,
        "font_preload": "\n".join(
            f'<link rel="preload" href="/assets/fonts/{f}" as="font" type="font/woff2" crossorigin>'
            for f in FONT_PRELOAD[lang]),
    })
    raw.update({
        # Name in the hero: one line per word, each line slides up on load (CSS).
        # The space between the lines keeps the accessible name "First Last".
        "name_rows": " ".join(
            f'<span class="row"><span>{esc(word)}</span></span>' for word in t["name"].split()),
        "marquee_html": render_marquee(t),
        "page_num": f"({PAGES.index(page):02d})",  # same numbers as the index on Home (Home itself has none)
    })
    for p in PAGES:
        raw[f"url_{p}"] = page_path(lang, p)
        raw[f"cur_{p}"] = ' aria-current="page"' if p == page else ""
    return raw


def render_marquee(t):
    """Home page running line. Decorative (aria-hidden), the words are shown twice
    so the CSS/JS loop can move by half of the width without a gap."""
    words = "".join(
        f'<span class="mq-word{" mq-dim" if i % 2 else ""}">{esc(w)}</span><span class="mq-star"></span>'
        for i, w in enumerate(t["marquee"]))
    return f'<div class="marquee" aria-hidden="true"><div class="mq-track">{words}{words}</div></div>'


# ---------------------------------------------------------------- output

def asset_version():
    """Short hash of all asset files, used as ?v= so browsers reload changed CSS/JS."""
    digest = hashlib.sha1()
    for path in sorted(ASSET_DIR.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(ASSET_DIR).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()[:10]


def write_file(rel, data):
    """Write a UTF-8 text file into src/, creating folders as needed."""
    path = DIST / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8")


def clean_dist():
    """Start from an empty src/ so no old files are uploaded."""
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()


HTACCESS = """\
# Generated by build.py
AddDefaultCharset UTF-8
AddCharset UTF-8 .html .css .js .json .txt
AddType font/woff2 .woff2
DirectoryIndex index.html
ErrorDocument 404 /404.html

# Force HTTPS (301). The second condition avoids a loop behind a TLS proxy.
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{HTTPS} off
  RewriteCond %{HTTP:X-Forwarded-Proto} !https
  RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
</IfModule>

# Basic security headers
<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set X-Frame-Options "SAMEORIGIN"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
  Header always set Content-Security-Policy "default-src 'self'; img-src 'self'; style-src 'self'; script-src 'self'; font-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'self'"
  # HSTS is deliberately off: the free certificate is managed by the host and a
  # long HSTS max-age would lock visitors out if it ever lapses (review F8)."
</IfModule>

# Caching: CSS/JS are versioned with ?v=<hash>, so they can be cached long
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresDefault "access plus 1 hour"
  ExpiresByType text/html "access plus 0 seconds"
  ExpiresByType text/css "access plus 1 year"
  ExpiresByType application/javascript "access plus 1 year"
  ExpiresByType text/javascript "access plus 1 year"
  ExpiresByType font/woff2 "access plus 1 year"
  ExpiresByType image/jpeg "access plus 1 month"
  ExpiresByType image/x-icon "access plus 1 month"
</IfModule>
"""


def write_htaccess():
    """Apache rules for InfinityFree: HTTPS redirect, 404 page, headers, caching."""
    write_file(".htaccess", HTACCESS)


def copy_assets():
    """Copy site-src/assets/ to src/assets/ (CSS, JS, image, fonts)."""
    shutil.copytree(ASSET_DIR, DIST / "assets", ignore=shutil.ignore_patterns(".DS_Store"))
    # Browsers ask for /favicon.ico on every site; without it Lighthouse logs a 404 console error.
    shutil.copy2(ASSET_DIR.parent / "favicon.ico", DIST / "favicon.ico")


# ---------------------------------------------------------------- build

def build_language_pages(content, version):
    """Render the 6 pages in each language. Returns {path in src/: html}.

    Also stops the build if two pages would get the same <title>.
    """
    pages = {}
    titles = {}
    for lang in LANGS:
        lists = render_lists(content[lang])
        for page in PAGES:
            where = f"{lang}/{page}.html"
            raw = page_values(lang, page, content, lists, version)
            out = render_page(f"{page}.html", raw, content[lang], content, where)
            title = re.search(r"<title>(.*?)</title>", out).group(1)
            if title in titles:
                raise BuildError(f"{where}: title '{title}' is the same as in {titles[title]}")
            titles[title] = where
            pages[where] = out
    return pages


def build_root_and_404(content, version):
    """Render the language picker (/index.html) and the error page (/404.html)."""
    common = dict(ICONS, asset_v=version, logo_big=logo_svg("brand-mark big"))
    root_raw = dict(common, head_links=hreflang_links("index"))
    return {
        "index.html": render_page("root.html", root_raw, {}, content, "index.html"),
        "404.html": render_page("404.html", common, {}, content, "404.html"),
    }


def build():
    """Validate sources, render every page, then write src/."""
    content = load_content()
    validate_keys(content)
    version = asset_version()
    clean_dist()

    pages = build_language_pages(content, version)
    pages.update(build_root_and_404(content, version))
    for rel, out in pages.items():
        write_file(rel, out)
    write_htaccess()
    copy_assets()

    written = len(pages) + 1  # + .htaccess; assets are not counted
    print(f"Built {written} files into {DIST.relative_to(ROOT)}/ (assets version {version})")
    if not SITE_URL:
        print("Note: SITE_URL is not set, canonical and hreflang URLs are root-relative.")


def main():
    if "--release" in sys.argv and not SITE_URL:
        print("BUILD FAILED: --release needs SITE_URL=https://<subdomain>", file=sys.stderr)
        sys.exit(1)
    try:
        build()
    except BuildError as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
