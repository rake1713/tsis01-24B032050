# Agent instructions

## Scope

Personal website of Ramazan Tanirbergen (KBTU student) for TSIS #01. Static site, 6 pages × 3 languages (Kazakh `kk`, Russian `ru`, English `en`), hosted on an InfinityFree free subdomain over HTTPS. Out of scope: login, forms, database, analytics, CMS, paid services.

Read first: `docs/01_requirements.md` (FR-01..FR-12, NFR-01..NFR-09, US-01..US-09, AC-01..AC-12), `docs/03_design.md` (architecture, decisions D-01..D-06), `docs/facts.md` (the ONLY allowed source of personal facts).

Map: `site-src/content/{kk,ru,en}.json` texts, `site-src/templates/` templates, `site-src/assets/` CSS/JS/images/fonts, `build.py` writes `src/` (the built site, committed, uploaded to htdocs), `tests/` automated checks.

## Commands

- Build: `python3 build.py` → writes `src/`
- Preview: `python3 -m http.server 8000 -d src` → http://localhost:8000
- Tests: `REQUIRE_BROWSER=1 python3 -m unittest discover -s tests -v` (needs `pip install playwright` and Google Chrome)
- Release build: `SITE_URL=https://ramazan.page.gd python3 build.py --release`
- Deploy: zip the contents of `src/`, upload with "Upload & Unzip" in the InfinityFree File Manager into `htdocs`

## Conventions

- Never edit `src/` by hand; change `site-src/` and rebuild.
- Semantic HTML5: header/nav/main/footer, one h1 per page, buttons are `<button>`, links are `<a>`.
- No visible text inside templates: every string comes from the JSON files (also alt texts, aria-labels, titles, meta descriptions).
- Kazakh text uses real Kazakh letters (ә ғ қ ң ө ұ ү һ і), never Latin look-alikes.
- Keep the grading markers: `data-testid="lang-kk|lang-ru|lang-en"` on language links, `data-testid="menu"` on the menu button, `data-section` = intro, education, subjects, activities, projects, plans, contact, privacy.
- CSS: one file, CSS variables, mobile-first, no frameworks, WCAG AA contrast, visible :focus-visible, respect reduced motion.
- JS: small, no libraries, no inline scripts or styles (CSP `script-src 'self'; style-src 'self'`); the site must work with JS disabled.
- External links: `target="_blank" rel="noopener noreferrer"`; every asset over HTTPS from the site itself.
- No secrets, FTP or hosting passwords or private data (phone, email, address, grades, documents) anywhere in the repo.
- Do not invent facts, awards, numbers or skills that are not in `docs/facts.md`. No npm packages, CDNs or trackers.

## Acceptance criteria

AC-01..AC-12 in `docs/01_requirements.md` (also `docs/requirements.csv`), mapped to tests in `docs/tests.csv`. Before finishing any change: build, run all tests (they must pass, none skipped), and check there is no horizontal scroll at 375 px.

- Public repository: no secrets or private data.
- All hosting platforms, URLs and assets use HTTPS.
