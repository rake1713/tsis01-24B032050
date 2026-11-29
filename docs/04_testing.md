# T4. Testing and quality evidence

Project: personal website of Ramazan Tanirbergen (KBTU student)
Date of test run: 29.11.2026
Build under test: `python3 build.py` from the current `src/` (local `dist/`)

## Test environment

| Item | Value |
|---|---|
| OS | macOS (Darwin 27) |
| Python | 3.12.7 |
| Browser automation | Playwright for Python 1.58.0, Google Chrome (`channel="chrome"`, headless) |
| Server | `python3 -m http.server` on a free local port serving `dist/`; for the 404 case a small handler that mimics `.htaccess` `ErrorDocument 404 /404.html` (missing file → body of `/404.html`, status 404, URL unchanged) |
| Command | `python3 -m unittest discover -s tests -v` |
| Test files | `tests/test_build.py` (14 checks: build output and build guards), `tests/test_browser.py` (21 browser tests, TC-01..TC-16 with TC-15c, TC-15d) |

## Summary of the automated run

| Suite | Tests | Passed | Failed | Time |
|---|---|---|---|---|
| test_build.py | 14 | 14 | 0 | |
| test_browser.py | 21 (each loops over all 18 pages, several widths/languages as subtests) | 21 | 0 | |
| Total | 35 | 35 | 0 | about 50 s |

First run (AI exchange 3): 25/25. Added later: TC-15c (DEF-01, exchange 4), one script-separation check (exchange 5), TC-15d and 7 build checks after the agentic review (exchange 6).

Lighthouse: not measured. `npx lighthouse` is not installed on this machine and is not in the npm cache; `npx --offline lighthouse --version` fails with `ENOTCACHED` (the package would have to be downloaded). No scores are reported here instead of guessed ones. Measurement of Lighthouse mobile Performance and Accessibility is listed as manual case TC-25 (pending).

Page weight measured in the browser (sum of `encodedBodySize` of the document and all resources, cold cache): `/kk/` 148 037 B, `/ru/` 147 537 B, `/en/` 146 657 B, `/kk/projects.html` 121 574 B, `/en/contact.html` 117 245 B. All pages are under the 1.5 MB limit of NFR-06 (checked for all 18 pages by TC-15).

## Traceability: acceptance criteria → test cases

| AC | Short text | Test cases | Type | Result |
|---|---|---|---|---|
| AC-01 | Language links change visible text, title and lang | TC-02, TC-04b, TC-14, TC-21 | automated (TC-02, TC-04b, TC-14), manual (TC-21) | Pass (automated); TC-21 pending |
| AC-02 | Chosen language is kept on other pages | TC-03, TC-04 | automated | Pass |
| AC-03 | Education shows KBTU, major, school, subjects with descriptions | TC-16 | automated | Pass |
| AC-04 | Each project shows name, description, technologies | TC-16 | automated | Pass |
| AC-05 | Project link opens in new tab with rel="noopener" | TC-09 | automated | Pass |
| AC-06 | 360 px: no horizontal scroll, menu opens with a button | TC-05, TC-06, TC-07, TC-17..TC-19 | automated (TC-05..TC-07), manual (TC-17..TC-19) | Pass (automated); real devices pending |
| AC-07 | Contact shows contact method and links, no phone/address | TC-16, test_build `test_privacy_link_and_no_private_data` | automated | Pass |
| AC-08 | Tab key: visible focus in logical order | TC-11, TC-12 | automated | Pass |
| AC-09 | Every meaningful image has alt text in the current language | TC-10 | automated | Pass |
| AC-10 | Footer has a link to the privacy statement | TC-10, TC-08, test_build `test_privacy_link_and_no_private_data` | automated | Pass |
| AC-11 | Non-existing URL shows 404 page with link to Home | TC-13 (local, mimicked ErrorDocument), TC-20 (live) | automated (TC-13), manual (TC-20) | Pass (local); TC-20 pending |
| AC-12 | Unique `<title>` "<Page> – <name>", decorative SVG aria-hidden | TC-02, TC-10, test_build `test_one_h1_no_placeholders_unique_titles`, `test_external_links_and_icons` | automated | Pass |
| — | Forms: validation messages, form submit, form errors | — | N/A | N/A: the site has no forms (out of scope, design decision D-03: contact through Telegram/GitHub links). TC-16 checks that there is no `form`, `input` or `textarea` on the contact page. |

Non-functional requirements ("pending" means not yet verified, not covered): NFR-01 (TC-05, widths 360/768/1280/1920), NFR-02 (TC-01, TC-06: selector in the first screen at 360 px), NFR-03 (TC-10..TC-12, TC-15b; contrast and Lighthouse Accessibility → TC-25 pending), NFR-04 (test_build, TC-16), NFR-05 (TC-09 rel/https; HTTPS redirect and certificate → TC-20 pending), NFR-06 (TC-15; Lighthouse → TC-25 pending), NFR-08 (TC-02, TC-14; live check → TC-21 pending), NFR-09 (TC-17..TC-19 pending).

## Test cases

Automated cases are in `tests/test_browser.py`; the method name starts with the test ID (for example `test_tc05_no_horizontal_scroll`). "All pages" means 6 pages × 3 languages = 18 pages.

| ID | Requirement | Steps | Expected | Actual | Result |
|---|---|---|---|---|---|
| TC-01 | FR-11, NFR-02 | Open every page in every language; read the 6 links of `#site-nav`; request each href; collect JS errors | 6 links in the same language, every href returns 200, exactly one link has `aria-current="page"` and it is the current page; no JS errors | All 18 pages: 6 links, all 200, aria-current on the right item, no page errors | Pass |
| TC-02 | AC-01, FR-02, AC-12 | On every page read `.lang-switch` links; click each of the 2 other languages | Links point to the same page in kk/ru/en, current language has `aria-current="true"`; after the click the URL is the same page in the new language, `<html lang>`, `<title>` and `<h1>` change; title has the form "<Page> – <name>"; localStorage `lang` = new language | As expected on all 18 pages, 36 switches | Pass |
| TC-03 | AC-02, FR-03 | Context with browser language de-DE; open `/en/projects.html` (or `/ru/...`), click a language link, open `/`, then click "Contact" in the menu | `/` redirects to the chosen language (not to kk from the browser), menu leads to the contact page in the same language | kk, ru, en all redirected correctly | Pass |
| TC-04 | FR-02, design D-01 (root redirect) | Fresh context with locale ru-RU, en-US, de-DE, kk-KZ; open `/` | ru-RU → `/ru/`, en-US → `/en/`, de-DE → `/kk/`, kk-KZ → `/kk/` | As expected | Pass |
| TC-04b | AC-01 (works without JS) | JavaScript disabled; open `/` | Root page (200) offers links `/kk/`, `/ru/`, `/en/` | As expected | Pass |
| TC-05 | NFR-01, AC-06 | Viewport 360, 768, 1280, 1920 px; open all pages and the 404 page; compare `scrollWidth` and `clientWidth` after fonts load | `scrollWidth <= clientWidth` (no horizontal scroll) | No horizontal scroll on 19 pages × 4 widths | Pass |
| TC-06 | AC-06, NFR-02 | 360×740; on all pages check the menu button, click it, click again, open and press Escape | Button visible, `aria-controls="site-nav"`, `aria-expanded` false → true → false; menu hidden → visible (6 links) → hidden; Escape closes it; language selector inside the first screen | As expected on all 18 pages | Pass |
| TC-06b | FR-11 | 1280 px, open `/en/` | Menu button hidden, 6 menu links visible | As expected | Pass |
| TC-07 | AC-06, AGENTS.md "works with JS disabled" | JavaScript disabled; 360 and 1280 px; all pages | 6 menu links and 3 language links visible, no menu button, no content hidden by the fade-in | As expected on 36 page loads | Pass |
| TC-08 | AC-10, link integrity | JS disabled; on every HTML file in `dist/` (18 pages + root + 404) collect all `a[href]`, `link[href]`, `[src]`; request each internal target; check that `#fragment` ids exist | Every internal target returns 200; `#main`, `#privacy` exist in the target page | All targets 200, all fragments exist | Pass |
| TC-09 | AC-05, NFR-05 | On every HTML file collect links to other hosts | Each uses https, has `target="_blank"` and `rel="noopener noreferrer"`; at least one external link exists | As expected (Telegram, GitHub and project repository links) | Pass |
| TC-10 | AC-09, AC-10, AC-12, NFR-03, NFR-08 | On all pages check structure | Exactly one `h1`; `<html lang>` = folder; every `img` has non-empty alt; one `main#main`, one page header with the nav, one page footer; every `svg` has `aria-hidden="true"`; footer link to `contact.html#privacy` | As expected | Pass |
| TC-11 | AC-08, NFR-03 | 360 and 1280 px, all pages: press Tab once, then Enter | First focus is the skip link, it moves into view and has a visible focus indicator (outline or box-shadow not `none`); Enter goes to `#main` | As expected on 36 page loads | Pass |
| TC-12 | AC-08, NFR-03 | 1280 px, all pages: press Tab until focus leaves the page or returns to the skip link | Every focused element is visible on screen and has a visible focus indicator; more than 8 tab stops | As expected | Pass |
| TC-13 | AC-11, FR-12 | Server that mimics ErrorDocument 404; open `/no-such-page.html`, `/ru/a/b/c`, `/en/projects/x/y.html`; click the RU home link | Status 404, the custom 404 page with one h1 and "404", links to `/kk/`, `/ru/`, `/en/`; `style.css` loads with 200 and is applied (body font Inter) at the deep path; the RU link opens `/ru/` | As expected for all 3 URLs | Pass |
| TC-14 | NFR-08, AGENTS.md (real Kazakh letters) | Read text of all kk pages; on `/kk/` wait for `document.fonts.ready`; check `document.fonts.check`, loaded font faces, network requests; with Chrome DevTools Protocol `CSS.getPlatformFontsForNode` check the font used for `h1` and for a probe span with "әғқңөұүһі" | kk texts contain ә ғ қ ң ө ұ ү і; body font-family starts with Inter; `inter-cyrillic-ext.woff2` requested with 200; all glyphs of the probe and of the h1 are rendered with the family "Inter" (no fallback font) | As expected. Note: the letter һ does not occur in the current Kazakh texts (it is rare and used only in loanwords), so it is checked only with the probe, which renders it with Inter | Pass |
| TC-15 | NFR-06 | All pages, fresh context, wait for network idle; sum `encodedBodySize` of document and resources | Under 1.5 MB per page | 117–148 KB per page | Pass |
| TC-15c | DEF-01 (print) | Open each of 18 pages at 390x800, switch to print media | Every `.reveal` element has opacity 1 | As expected | Pass |
| TC-15d | review F2 | Block `reveal.js` (network abort), open `/ru/projects.html` | All `.reveal` elements visible (opacity 1) | As expected | Pass |
| TC-15b | NFR-03 (prefers-reduced-motion) | Context with `reduced_motion="reduce"`; open `/en/education.html` | All `.reveal` elements fully visible (opacity 1) without animation, `scroll-behavior` is `auto` | As expected | Pass |
| TC-16 | AC-03, AC-04, AC-07, FR-04..FR-06, FR-09 | In all 3 languages open Education, Projects, Contact | Education: university and school blocks, major, subjects each with name and description. Projects: each card has name, description, at least one technology. Contact: Telegram (`https://t.me/`) and GitHub links, no `tel:`/`mailto:`, no form fields, `#privacy` visible | As expected | Pass |
| TC-17 | NFR-09, AC-06 | Manual: open the deployed site on a real iPhone (Safari iOS) and in Safari macOS; switch languages, open the menu, scroll all pages | Same behaviour as in Chrome, no horizontal scroll, Kazakh letters correct | Not run (no device in this environment) | Pending |
| TC-18 | NFR-09 | Manual: latest Firefox desktop, all pages, language switch, Tab navigation | Same behaviour as in Chrome, focus visible | Not run | Pending |
| TC-19 | NFR-09, AC-06 | Manual: Chrome on a real Android phone, 360–412 px | No horizontal scroll, menu button works, text readable | Not run | Pending |
| TC-20 | NFR-05, AC-11 | Manual: on the deployed InfinityFree URL open `http://…` and an unknown URL like `https://…/ru/a/b/c`; check certificate | 301 to HTTPS, valid certificate, real `.htaccess` ErrorDocument shows the custom 404 page with working CSS | Not run (site not deployed yet; the host's anti-bot check blocks automated clients, see D-04) | Pending |
| TC-21 | NFR-08, AC-01 | Manual: on the deployed URL read every kk page, look at ә ғ қ ң ө ұ ү һ і, compare with ru/en | All Kazakh letters display in Inter, no squares or fallback font, title and lang correct in all 3 languages | Not run (site not deployed yet) | Pending |
| TC-22 | NFR-08, R-02 | Manual: native Kazakh speaker reads the kk pages | Text is natural, no machine-translation errors | Not run | Pending |
| TC-23 | US-01..US-08 (usability) | Manual: user test with another person (classmate) on a phone: "find the projects", "switch to Russian", "find how to contact", "find the privacy statement" | Each task done without help, at most 2 clicks from Home (NFR-02); notes recorded | Not run | Pending |
| TC-24 | NFR-03 | Manual: screen reader (VoiceOver) reads Home and Projects in kk/ru/en | Image alt, nav landmarks, current page and "opens in new tab" hints are announced | Not run | Pending |
| TC-25 | NFR-03, NFR-06 | Manual: Lighthouse (Chrome DevTools, mobile preset) on local `dist/` and on the live URL; check contrast in light and dark theme | Performance ≥ 85 (local), Accessibility ≥ 90, no contrast errors | Not run: Lighthouse is not available offline on this machine (`npx --offline lighthouse` → ENOTCACHED) | Pending |
| TC-26 | Forms (validation, submit, error messages) | — | — | The site has no forms by design (scope exclusion, D-03) | N/A |

## Defects

No defects were found by the automated tests in the first run (exchange 3): all 25 tests passed, and no test was weakened to hide a failure.

Two test assertions were corrected during development because the test itself was wrong, not the site:
- TC-10 first counted every `<header>` element; inner pages correctly use `<header class="page-head">` inside `main` (valid HTML5), so the check now counts only the page header (`body > header`).
- TC-14 first required the letter һ in the Kazakh texts; it is a rare letter and missing from the content is not an error, so it is checked through the rendering probe instead.

Defects found later by manual check:

| ID | Defect | How found | Fix | Status |
|---|---|---|---|---|
| DEF-01 | Content below the first screen is invisible when the page is printed or saved as PDF (reveal elements keep opacity 0) | manual check of a full-page screenshot, then measured opacity in print media | `transition: none` in the print rule of style.css (AI exchange 4), regression test TC-15c | fixed, 26/26 tests passed at that point |
| DEF-02 | Avatar photo had a dark strip at the bottom | manual review of the first AI version | the image was cropped with padding outside the photo; re-cropped the file, removed the CSS workaround | fixed |

Observations (not site defects, for the owner to decide):

| ID | Observation | Where |
|---|---|---|
| OBS-01 | (fixed) `AGENTS.md` said "AC-01..AC-11", but `docs/01_requirements.md` defines AC-12 (unique titles, aria-hidden icons). Documentation is inconsistent. | `AGENTS.md`, sections "Read first" and "Acceptance criteria to keep green" |
| OBS-02 | The 404 behaviour was tested with a local handler that imitates `ErrorDocument`; the real Apache/InfinityFree behaviour is still unverified (TC-20). | `.htaccess` generated by `build.py` |
| OBS-03 | Lighthouse scores required by NFR-03 and NFR-06 are not yet recorded (TC-25). | — |
