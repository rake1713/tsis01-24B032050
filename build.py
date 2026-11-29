#!/usr/bin/env python3
"""Build the static personal website into dist/.

Python 3 standard library only. Usage:

    python3 build.py                    # root-relative canonical/hreflang URLs
    SITE_URL=https://example.org python3 build.py   # absolute URLs

Template syntax (src/templates/*.html):
    {{key}}       text from the current language JSON (HTML-escaped) or a value
                  computed by this script (lists, links, icons)
    {{kk:key}}    text from a specific language (used by root and 404 pages)
    {{> name}}    include src/templates/partials/name.html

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
SRC = ROOT / "src"
CONTENT_DIR = SRC / "content"
TEMPLATE_DIR = SRC / "templates"
PARTIAL_DIR = TEMPLATE_DIR / "partials"
ASSET_DIR = SRC / "assets"
DIST = ROOT / "dist"

LANGS = ["kk", "ru", "en"]
DEFAULT_LANG = "kk"
PAGES = ["index", "education", "projects", "activities", "plans", "contact"]

# Public base URL of the deployed site, e.g. https://name.example.com
# Leave empty to write root-relative canonical and hreflang URLs.
SITE_URL = os.environ.get("SITE_URL", "").strip().rstrip("/")

# Main font file to preload per language (Kazakh and Russian need Cyrillic).
FONT_PRELOAD = {"kk": "inter-cyrillic.woff2", "ru": "inter-cyrillic.woff2", "en": "inter-latin.woff2"}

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


class BuildError(Exception):
    pass


def esc(value):
    return html.escape(str(value), quote=True)


# ---------------------------------------------------------------- content

def load_content():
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


def check_content(content):
    ref_lang = LANGS[0]
    errors = []
    for lang in LANGS[1:]:
        errors += shape_errors(content[ref_lang], content[lang], "", ref_lang, lang)
    for lang in LANGS:
        for key in ("name",) + tuple(f"{p}_title" for p in PAGES) + tuple(f"{p}_desc" for p in PAGES):
            if not str(content[lang].get(key, "")).strip():
                errors.append(f"{lang}: key '{key}' is required and must not be empty")
    if errors:
        raise BuildError("content files do not match:\n  " + "\n  ".join(errors))


# ---------------------------------------------------------------- urls

def page_path(lang, page):
    return f"/{lang}/" if page == "index" else f"/{lang}/{page}.html"


def absolute(path):
    return f"{SITE_URL}{path}"


def head_links(page):
    """canonical (for language pages) + hreflang alternates + x-default."""
    lines = []
    for lang in LANGS:
        lines.append(f'<link rel="alternate" hreflang="{lang}" href="{esc(absolute(page_path(lang, page)))}">')
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{esc(absolute("/"))}">')
    return "\n".join(lines)


# ---------------------------------------------------------------- lists

def render_lang_switch(lang, page, content):
    items = []
    for other in LANGS:
        t = content[other]
        short = esc(content[lang][f"lang_{other}_short"])
        name = esc(t[f"lang_{other}_name"])
        current = ' aria-current="true"' if other == lang else ""
        items.append(
            f'<a href="{page_path(other, page)}" hreflang="{other}" lang="{other}" '
            f'data-lang="{other}" title="{name}"{current}>'
            f'<span aria-hidden="true">{short}</span><span class="visually-hidden">{name}</span></a>'
        )
    return "\n      ".join(items)


def render_subjects(t):
    rows = []
    for s in t["subjects"]:
        rows.append(f'<li class="subject reveal"><h3>{esc(s["name"])}</h3><p>{esc(s["desc"])}</p></li>')
    return '<ul class="subjects">\n      ' + "\n      ".join(rows) + "\n    </ul>"


def render_work(t):
    rows = []
    for w in t["work"]:
        rows.append(
            '<li class="work-item reveal">'
            f'<h3>{esc(w["org"])} <span class="work-role">· {esc(w["role"])}</span></h3>'
            f'<p class="work-period">{esc(w["period"])}</p>'
            f'<p>{esc(w["text"])}</p></li>'
        )
    return '<ul class="work-list">\n      ' + "\n      ".join(rows) + "\n    </ul>"


def render_projects(t):
    cards = []
    for p in t["projects"]:
        parts = [f'<h3>{esc(p["name"])}</h3>', f'<p>{esc(p["desc"])}</p>']
        if p["note"]:
            parts.append(f'<p class="project-note">{esc(p["note"])}</p>')
        parts.append(
            f'<p class="tech"><span class="visually-hidden">{esc(t["tech_label"])}: </span>'
            + "".join(f"<span>{esc(x.strip())}</span>" for x in p["tech"].split(","))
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
        cards.append('<li class="card project reveal">' + "".join(parts) + "</li>")
    return '<ul class="cards cards-3 projects">\n      ' + "\n      ".join(cards) + "\n    </ul>"


def render_plans(t):
    rows = []
    for p in t["plans"]:
        rows.append(
            '<li class="timeline-item reveal">'
            f'<p class="timeline-period">{esc(p["period"])}</p>'
            f'<h2>{esc(p["title"])}</h2>'
            f'<p>{esc(p["text"])}</p></li>'
        )
    return '<ol class="timeline">\n    ' + "\n    ".join(rows) + "\n  </ol>"


def render_privacy(t):
    return '<ul class="privacy-list">\n      ' + "\n      ".join(
        f"<li>{esc(x)}</li>" for x in t["privacy_items"]) + "\n    </ul>"


# ---------------------------------------------------------------- templates

def read_template(name):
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
    """Replace placeholders. raw values are inserted as is, text values are escaped."""
    missing = []

    def repl(match):
        key = match.group(1)
        if ":" in key:
            lang, _, sub = key.partition(":")
            value = content.get(lang, {}).get(sub)
            if not isinstance(value, str):
                missing.append(key)
                return match.group(0)
            return esc(value)
        if key in raw:
            return raw[key]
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
    count = len(re.findall(r"<h1[\s>]", html_text))
    if count != 1:
        raise BuildError(f"{where}: expected exactly one <h1>, found {count}")
    for tag in re.findall(r"<a\s[^>]*target=\"_blank\"[^>]*>", html_text):
        if 'rel="noopener noreferrer"' not in tag:
            raise BuildError(f"{where}: external link without rel=\"noopener noreferrer\": {tag}")


def asset_version():
    digest = hashlib.sha1()
    for path in sorted(ASSET_DIR.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(ASSET_DIR).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()[:10]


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
  # Enable after HTTPS is confirmed to work on the live site:
  # Header always set Strict-Transport-Security "max-age=31536000"
  # Header always set Content-Security-Policy "default-src 'self'; img-src 'self'; style-src 'self'; script-src 'self'; font-src 'self'; base-uri 'self'; form-action 'none'; frame-ancestors 'self'"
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
</IfModule>
"""


# ---------------------------------------------------------------- build

def build():
    content = load_content()
    check_content(content)
    version = asset_version()

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    written = []

    def write(rel, data):
        path = DIST / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
        written.append(rel)

    titles = {}
    for lang in LANGS:
        t = content[lang]
        lists = {
            "subjects_list": render_subjects(t),
            "work_list": render_work(t),
            "projects_list": render_projects(t),
            "plans_list": render_plans(t),
            "privacy_list": render_privacy(t),
        }
        for page in PAGES:
            raw = dict(ICONS)
            raw.update(lists)
            raw.update({
                "lang": lang,
                "title_full": esc(f"{t[page + '_title']} – {t['name']}"),
                "meta_desc": esc(t[page + "_desc"]),
                "head_links": f'<link rel="canonical" href="{esc(absolute(page_path(lang, page)))}">\n'
                              + head_links(page),
                "lang_switch": render_lang_switch(lang, page, content),
                "asset_v": version,
                "font_preload": FONT_PRELOAD[lang],
            })
            for p in PAGES:
                raw[f"url_{p}"] = page_path(lang, p)
                raw[f"cur_{p}"] = ' aria-current="page"' if p == page else ""
            where = f"{lang}/{page}.html"
            out = fill(read_template(f"{page}.html"), raw, t, content, where)
            check_output(out, where)
            title = re.search(r"<title>(.*?)</title>", out).group(1)
            if title in titles:
                raise BuildError(f"{where}: title '{title}' is the same as in {titles[title]}")
            titles[title] = where
            write(f"{lang}/{page}.html", out)

    common = dict(ICONS)
    common["asset_v"] = version

    root_raw = dict(common)
    root_raw["head_links"] = head_links("index")
    out = fill(read_template("root.html"), root_raw, {}, content, "index.html")
    check_output(out, "index.html")
    write("index.html", out)

    out = fill(read_template("404.html"), common, {}, content, "404.html")
    check_output(out, "404.html")
    write("404.html", out)

    write(".htaccess", HTACCESS)

    shutil.copytree(ASSET_DIR, DIST / "assets", ignore=shutil.ignore_patterns(".DS_Store"))

    print(f"Built {len(written)} files into {DIST.relative_to(ROOT)}/ (assets version {version})")
    if not SITE_URL:
        print("Note: SITE_URL is not set, canonical and hreflang URLs are root-relative.")


def main():
    try:
        build()
    except BuildError as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
