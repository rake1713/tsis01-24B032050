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
