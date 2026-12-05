---
id: 2
date: 2026-11-29
tool: Claude Code (general-purpose subagent)
model: Claude Opus 5.5
stage: implementation
---
## Prompt summary

Build the first working version of the site from AGENTS.md, the requirements, the design and docs/facts.md (the only source of personal facts).

## Exact prompt

````text
Build the first working version of my personal website in the repository /Users/ramazan/Desktop/SE/TSIS 1.

Context (read these files first, they are the specification):
- AGENTS.md: repository map, commands, conventions, what is forbidden
- docs/01_requirements.md: FR-01..FR-12, NFR-01..NFR-08, AC-01..AC-11
- docs/03_design.md: sitemap, wireframes, architecture, decisions D-01..D-03
- docs/02_content_privacy.md: what can and cannot be published
- docs/facts.md: the ONLY source of personal facts. Do not invent anything that is not there.

Already in the repo: src/assets/img/avatar.jpg (my photo, 480x552), src/assets/fonts/inter-{latin,cyrillic,cyrillic-ext}.woff2 (Inter variable font, weights 100-900, with Google Fonts unicode ranges: latin U+0000-00FF..., cyrillic U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116, cyrillic-ext U+0460-052F) and OFL.txt.

Create:
1. src/content/kk.json, ru.json, en.json with ALL visible texts: nav labels, language names, page titles, meta descriptions, headings, paragraphs, project cards, subject names with a one-sentence description each, alt texts, aria-labels, footer, privacy statement, 404 texts. Same keys in all three files. Kazakh must be natural literary Kazakh with correct letters (ә ғ қ ң ө ұ ү һ і). Tone: plain, honest, first person, no boasting adjectives.
2. src/templates/: index.html, education.html, projects.html, activities.html, plans.html, contact.html, 404.html and partials/header.html, partials/footer.html with {{key}} placeholders. Lists (subjects, projects, plans) may be stored as JSON arrays and rendered by the build script.
3. build.py (Python 3 standard library only): for each language and page fill the template, set <html lang>, <title>, meta description, <link rel="alternate" hreflang> for the 3 languages, canonical, aria-current on the active nav item, language switcher links to the same page in other languages; write dist/{kk,ru,en}/*.html, dist/index.html (root language chooser that redirects with JS to saved/browser language, default kk, and shows 3 plain links without JS), dist/404.html, dist/.htaccess (ErrorDocument 404 /404.html, force HTTPS redirect, charset utf-8, basic security headers, cache for assets), copy assets. Fail with a clear error if any key is missing in any language or any {{...}} is left unfilled.
4. src/assets/style.css: hand-written, mobile-first, CSS variables, light and dark theme via prefers-color-scheme, visible :focus-visible, WCAG AA contrast, no horizontal scroll from 360px. Design: calm and personal, not a generic template: warm off-white paper background, dark ink text, one deep teal accent, generous whitespace, photo with a subtle offset frame on Home, project cards in a grid, plans as a vertical timeline, small fade-in animation on scroll that is disabled with prefers-reduced-motion.
5. src/assets/lang.js (remember chosen language in localStorage key "lang"; root redirect) and src/assets/menu.js (mobile menu button with aria-expanded; without JS the menu is visible).
6. README.md: what the project is, structure, build/preview/test commands, deployment steps to InfinityFree (FTP upload of dist/ into htdocs), licenses (my code, Inter font OFL 1.1).

Rules: no frameworks, no npm, no CDNs, no trackers, no email/phone/address/student ID/grades. External links target=_blank rel="noopener noreferrer". Every page must have exactly one h1. Run `python3 build.py` at the end and make sure it succeeds, then list the created files and anything you were unsure about (especially any text you could not base on docs/facts.md).
````

## Complete response

Tool: Claude Code (general-purpose subagent), model Claude Opus 5.5. Date: 2026-11-29. Complete response (the generated files themselves are in commit tagged ai-first-output):

The first version of the site is built in /Users/ramazan/Desktop/SE/TSIS 1. `python3 build.py` succeeds and writes 21 files to dist/: 18 language pages, the root language chooser, 404.html and .htaccess, plus the copied assets. The 6 smoke tests in `python3 -m unittest discover -s tests -v` pass. Nothing is committed.

I looked at headless-Chrome screenshots of several pages at 360, 1000 and 1280 px, in light and dark themes. Nothing scrolls sideways at 360 px. With JS on, the root page redirects. Two things I did not get to see: the no-JS view (the screenshot attempt failed), and the live HTTPS, 404 and cache behaviour on InfinityFree.

**Created files**
- /Users/ramazan/Desktop/SE/TSIS 1/src/content/kk.json, ru.json, en.json — every visible text, same keys in all three. Subjects, work, projects, plans and privacy items are JSON lists.
- /Users/ramazan/Desktop/SE/TSIS 1/src/templates/: index.html, education.html, projects.html, activities.html, plans.html, contact.html, 404.html, partials/header.html, partials/footer.html
- /Users/ramazan/Desktop/SE/TSIS 1/src/templates/root.html — not in your list. It is the template for dist/index.html, so the root page also takes its text from the JSON files.
- /Users/ramazan/Desktop/SE/TSIS 1/build.py
- /Users/ramazan/Desktop/SE/TSIS 1/src/assets/style.css, lang.js, menu.js
- /Users/ramazan/Desktop/SE/TSIS 1/tests/test_build.py — not in your list either. I added it so the test command in the README actually runs. It checks: all pages exist; one h1 per page; no leftover `{{`; unique titles; correct lang, aria-current and hreflang; rel on external links; aria-hidden on icons; alt texts; a privacy link on every page; no email or phone patterns; the .htaccess rules.
- /Users/ramazan/Desktop/SE/TSIS 1/README.md

**How the build behaves**
- **Stops with a clear message** if:
  - a key or list item is missing in one language (I tested this, e.g. "ru: missing key 'nav_plans'", "list 'subjects' has 12 items, kk has 13");
  - a placeholder has no value (also tested);
  - any `{{` is left in the output;
  - a page does not have exactly one h1;
  - two pages share a title;
  - a `target=_blank` link has no `rel="noopener noreferrer"`.
- **Titles** follow "Page – Name" in each language, which is what AC-12 in docs/01_requirements.md asks for.
- **Links and paths:** all paths are root-absolute (`/assets/...`), so 404.html works at any URL depth. CSS and JS links get `?v=<hash>` so browsers pick up new versions.
- **JS off:** the menu and all content stay visible, and the language links are plain links.
- **Tab order:** the header goes brand → menu button → menu → ҚАЗ/РУС/ЕNG, the same as on screen.

**Things I was unsure about or did not take from docs/facts.md**
1. **Subject descriptions:** all 13 one-sentence descriptions are general course knowledge, not your facts. Please check them against what the courses actually covered.
2. **Small additions:**
   - The crypto bot card says "no real money", which I took to follow from "testnet".
   - The Plans page shows a note: "I wrote these plans with the help of AI and checked them myself". This comes from the facts file, but publishing it was my choice.
   - I named the section "My projects", not "Personal projects", because facts.md does not say which projects were not client work.
3. **Footer:** it says "Built with HTML, CSS and JavaScript", not "made by hand", because the code was written with Claude Code. The README licence section says the code was written with Claude Code and reviewed by you.
4. **Canonical and hreflang links are relative:** the subdomain is not in the docs. Before uploading, rebuild with `SITE_URL=https://<your-subdomain> python3 build.py` so these links become full URLs, which search engines expect.
5. **.htaccess:**
   - Check the HTTPS 301 redirect live. It also checks the X-Forwarded-Proto header so there is no redirect loop if InfinityFree uses a proxy.
   - Check that the cache headers work.
   - The HSTS and Content-Security-Policy lines are written but commented out until HTTPS is confirmed.
6. **Photo:** avatar.jpg has a black strip about 60 px tall at the bottom. I hid it with CSS cropping on the Home page and did not change the file. Re-cropping the image itself would be cleaner.
7. **Translations:** the Kazakh and Russian text needs a native-speaker review (risk R-02). Two words to look at in particular:
   - Russian "Занятия" for Activities may read as "classes". "Деятельность" is a possible alternative.
   - Kazakh "Бағдарламалау қағидаттары" for Programming Principles.
   - I checked that no Latin letters are mixed into Cyrillic words.
8. **Contrast:** text and accent colours pass WCAG AA in both themes. The lowest pair is 6.09:1, and AA needs 4.5:1.

To preview: `python3 -m http.server 8000 -d dist`.

## Output used

The whole first version: JSON texts in kk/ru/en, templates, build.py, CSS/JS, README. Saved unchanged under the git tag ai-first-output and in docs/evidence/first_output/.

## Problems found

Photo had a dark strip at the bottom (cropped with padding, DEF-02); wrong wording about my city; in Russian the Activities page was called «Занятия»; several subject names did not match the real KBTU names. The AI said it had not checked the no-JS view or the live hosting.

## Changes made

Commit 'Manual review of AI output': re-cropped the photo, fixed the city wording, «Занятия» → «Деятельность», corrected subject names.

## Verification sources

Built the site and read every page in 3 languages on desktop and phone width against docs/facts.md; no-JS and hosting checked later in TC-04b, TC-07, TC-20.
