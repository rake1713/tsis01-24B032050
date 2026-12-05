# Personal website of Ramazan Tanirbergen

Static personal website for the SE course (TSIS #01): 6 pages (Home, Education, Projects, Activities, Plans, Contact) in Kazakh, Russian and English, plus a root language chooser and a 404 page. No frameworks, no npm, no CDNs, no trackers. Hosted on an InfinityFree free subdomain over HTTPS.

## Structure

```
src/content/{kk,ru,en}.json   all visible texts (same keys in every file)
src/templates/*.html          page templates with {{key}} placeholders
  root.html                   root language chooser (dist/index.html)
  404.html                    error page in three languages
  partials/header.html        <head>, site header, navigation, language switch
  partials/footer.html        footer with link to the privacy statement
src/assets/                   style.css, lang.js, menu.js, reveal.js, motion.js, img/, fonts/ (Inter)
build.py                      build script, Python 3 standard library only
tests/                        smoke tests (unittest)
docs/                         requirements, design, privacy review, facts
dist/                         build output (not committed)
```

Placeholders: `{{key}}` takes text from the current language file, `{{kk:key}}` from a given language, `{{> header}}` includes a partial. Lists (subjects, work, projects, plans, privacy items) are JSON arrays rendered by `build.py`. All text is HTML-escaped.

## Commands

```bash
python3 build.py                                  # build into dist/
SITE_URL=https://<your-subdomain> python3 build.py  # same, with absolute canonical/hreflang URLs
python3 -m http.server 8000 -d dist               # preview at http://localhost:8000
python3 -m unittest discover -s tests -v          # tests (they run the build first)
```

The build stops with an error if a key is missing in any language, a list has a different length, a placeholder has no value, a `{{...}}` is left in the output, a page does not have exactly one `<h1>`, two pages share a title, or an external link lacks `rel="noopener noreferrer"`.

## What the build writes

- `dist/{kk,ru,en}/*.html`: pages with the correct `<html lang>`, `<title>` ("Page – Name"), meta description, canonical link, `hreflang` alternates (kk, ru, en, x-default), `aria-current="page"` on the active menu item and a language switch to the same page in the other languages
- `dist/index.html`: language chooser. With JS it redirects to the saved language (localStorage `lang`) or the browser language (ru → ru, en → en, anything else → kk). Without JS it shows three plain links.
- `dist/404.html`: error page with links home in all three languages (root-absolute paths, so it works at any URL depth)
- `dist/.htaccess`: `ErrorDocument 404 /404.html`, 301 redirect to HTTPS, UTF-8 charset, basic security headers, cache rules
- `dist/assets/`: copied from `src/assets/`. CSS and JS links get `?v=<hash>` so browsers load new versions after each build.

## Deployment to InfinityFree

1. Run `REQUIRE_BROWSER=1 python3 -m unittest discover -s tests -v` (needs `pip install playwright` and Google Chrome), then build the release with `SITE_URL=https://<your-subdomain> python3 build.py --release` (fails without SITE_URL, so canonical/hreflang URLs are always absolute).
2. In the InfinityFree control panel open the account, check that the free SSL certificate for the subdomain is issued and active.
3. Connect by FTP (for example FileZilla) with the FTP host, user and password from the control panel. Never save these in the repository.
4. Open the `htdocs` folder on the server, delete the default `index2.html` if it is there.
5. Upload the **contents** of `dist/` into `htdocs` (not the `dist` folder itself). Make sure the hidden file `.htaccess` is uploaded too (enable "show hidden files" in the FTP client).
6. Check in a browser: `http://` redirects to `https://`, all three languages open, the language switch keeps the same page, a wrong URL shows the 404 page.

Notes: InfinityFree may show a JS/cookie anti-bot check before the site, so automated tools (curl, link checkers) can see that page instead of the site. Live checks are done in a real browser. HSTS and Content-Security-Policy lines in `.htaccess` are commented out until HTTPS is confirmed on the live site.

## Licenses

- Code (HTML templates, CSS, JavaScript, build script, tests) and texts: written for this project with the AI coding assistant Claude Code and reviewed by Ramazan Tanirbergen. Photo: my own.
- Inter font (self-hosted, `src/assets/fonts/`): SIL Open Font License 1.1, see `src/assets/fonts/OFL.txt`.
- Icons are simple inline SVG drawn in code for this project.
