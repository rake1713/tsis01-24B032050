# AGENTS.md: instructions for AI coding agents

## Scope
Personal website of Ramazan Tanirbergen (KBTU student) for SE course TSIS #01.
Static site, 6 pages × 3 languages (Kazakh `kk`, Russian `ru`, English `en`), hosted on InfinityFree free subdomain over HTTPS.
Out of scope: login, forms, database, analytics, CMS, paid services.

## Read first
- `docs/01_requirements.md`: FR, NFR, user stories, acceptance criteria (AC-01..AC-12)
- `docs/03_design.md`: sitemap, architecture, decisions D-01..D-04
- `docs/facts.md`: the ONLY allowed source of personal facts

## Repository map
```
src/content/{kk,ru,en}.json   all visible texts, same keys in every file
src/templates/*.html          page templates with {{key}} placeholders
src/templates/partials/       header.html, footer.html
src/assets/                   style.css, lang.js, menu.js, reveal.js, motion.js, img/, fonts/
build.py                      builds dist/ (Python 3 stdlib only)
tests/                        automated checks (python -m unittest)
dist/                         build output, uploaded by FTP, not committed
docs/                         requirements, design, diagrams, test evidence
```

## Commands
- Build: `python3 build.py` → writes `dist/`
- Preview: `python3 -m http.server 8000 -d dist` → http://localhost:8000
- Tests: `python3 -m unittest discover -s tests -v` (needs `pip install playwright` and Google Chrome; before a release use `REQUIRE_BROWSER=1` so browser tests cannot be skipped)
- Release build: `SITE_URL=https://<subdomain> python3 build.py --release`

## Conventions
- Semantic HTML5: header/nav/main/footer, one h1 per page, buttons are `<button>`, links are `<a>`.
- No visible text inside templates: every string comes from the JSON files (also alt texts, aria-labels, titles, meta descriptions).
- Kazakh text uses real Kazakh letters (ә ғ қ ң ө ұ ү һ і), never Latin look-alikes.
- CSS: one file, CSS variables, mobile-first, no frameworks, contrast WCAG AA, visible :focus-visible.
- JS: small, no libraries, site must work with JS disabled (language links are plain links). Verified locally; on InfinityFree the host's anti-bot check may require JS (D-04).
- External links: `target="_blank" rel="noopener noreferrer"`.
- No secrets, FTP passwords or personal data (phone, email, address, student ID, grades) anywhere in the repo.

## Acceptance criteria to keep green
AC-01..AC-12 in `docs/01_requirements.md`. Before finishing any change: build, run tests, check no missing keys.

## Do not
- Invent facts, awards, numbers or skills that are not in `docs/facts.md`.
- Add npm packages, CDNs or trackers.
- Commit `dist/` or credentials.
