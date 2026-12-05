# Testing, security and quality (T6)

Project: personal website of Ramazan Tanirbergen (KBTU student)
Date of test run: 29.11.2026, re-run after every change up to 06.12.2026 (last run: 36/36 passed)
Build under test: `python3 build.py` from the current `site-src/` (local `src/`); live checks on 29.11.2026 on https://ramazan.page.gd after `SITE_URL=https://ramazan.page.gd python3 build.py --release` and upload to `ramazan.page.gd/htdocs` (all 24 HTML/CSS/JS files compared by SHA-256 with the local build: identical; after the last upload on 06.12.2026 all 27 HTML/CSS/JS/SVG/ICO files identical)

## Automated checks

### Test environment

| Item | Value |
|---|---|
| OS | macOS (Darwin 27) |
| Python | 3.12.7 |
| Browser automation | Playwright for Python 1.58.0, Google Chrome (`channel="chrome"`, headless) |
| Server | `python3 -m http.server` on a free local port serving `src/`; for the 404 case a small handler that mimics `.htaccess` `ErrorDocument 404 /404.html` (missing file → body of `/404.html`, status 404, URL unchanged) |
| Command | `python3 -m unittest discover -s tests -v` |
| Test files | `tests/test_build.py` (15 checks: build output, build guards and the submission-guide markers), `tests/test_browser.py` (21 browser tests, TC-01..TC-16 with TC-15c, TC-15d) |

### Summary of the automated run

| Suite | Tests | Passed | Failed | Time |
|---|---|---|---|---|
| test_build.py | 15 | 15 | 0 | |
| test_browser.py | 21 (each loops over all 18 pages, several widths/languages as subtests) | 21 | 0 | |
| Total | 36 | 36 | 0 | about 60 s |

First run (AI exchange 3): 25/25. Added later: TC-15c (DEF-01, exchange 4), one script-separation check (exchange 5), TC-15d and 7 build checks after the agentic review (exchange 6).

Lighthouse 12.2.1 (CLI, headless Chrome) on the live site, Home page of each language, after the redesign (05.12.2026, "Kinetic" design with motion.js). The run on 29.11.2026 with the first design gave 98–100 as well. Reports: `docs/evidence/lighthouse/*.report.html`.

| Page | Mode | Performance | Accessibility | Best Practices | SEO | LCP |
|---|---|---|---|---|---|---|
| /kk/ | mobile | 98 | 100 | 100 | 100 | 2.3 s |
| /kk/ | desktop | 100 | 100 | 100 | 100 | 0.6 s |
| /ru/ | mobile | 97 | 100 | 100 | 100 | 2.5 s |
| /ru/ | desktop | 100 | 100 | 100 | 100 | 0.6 s |
| /en/ | mobile | 99 | 100 | 100 | 100 | 2.0 s |
| /en/ | desktop | 100 | 100 | 100 | 100 | 0.5 s |

Note: the first mobile run after an upload is sometimes lower (74–82, once CLS 0.26) because the free host serves cold files slowly; the next runs on the same build gave the values in the table (checked twice after each upload). The numbers include the host's anti-bot step (first request returns a JS page that sets the cookie `__test` and reloads with `?i=1`), Lighthouse lists it as a redirect of about 0.2–0.8 s. The first live run gave Best Practices 96 because of a console error: `/favicon.ico` returned 404 (DEF-03, fixed).

Page weight measured in the browser (sum of `encodedBodySize` of the document and all resources, cold cache): `/kk/` 148 037 B, `/ru/` 147 537 B, `/en/` 146 657 B, `/kk/projects.html` 121 574 B, `/en/contact.html` 117 245 B. All pages are under the 1.5 MB limit of NFR-06 (checked for all 18 pages by TC-15).

### Traceability: acceptance criteria → test cases (also `docs/tests.csv`)

| AC | Short text | Test cases | Type | Result |
|---|---|---|---|---|
| AC-01 | Language links change visible text, title and lang | TC-02, TC-04b, TC-14, TC-21 | automated (TC-02, TC-04b, TC-14), live (TC-21) | Pass |
| AC-02 | Chosen language is kept on other pages | TC-03, TC-04 | automated | Pass |
| AC-03 | Education shows KBTU, major, school, subjects with descriptions | TC-16 | automated | Pass |
| AC-04 | Each project shows name, description, technologies | TC-16 | automated | Pass |
| AC-05 | Project link opens in new tab with rel="noopener" | TC-09 | automated | Pass |
| AC-06 | 360 px: no horizontal scroll, menu opens with a button | TC-05, TC-06, TC-07, TC-17..TC-19 | automated (TC-05..TC-07), live engines (TC-17, TC-18), real device (TC-19) | Pass (automated, live engines, real iPhone 11 in TC-23); Android phone not checked |
| AC-07 | Contact shows contact method and links, no phone/address | TC-16, test_build `test_privacy_link_and_no_private_data` | automated | Pass |
| AC-08 | Tab key: visible focus in logical order | TC-11, TC-12 | automated | Pass |
| AC-09 | Every meaningful image has alt text in the current language | TC-10 | automated | Pass |
| AC-10 | Footer has a link to the privacy statement | TC-10, TC-08, test_build `test_privacy_link_and_no_private_data` | automated | Pass |
| AC-11 | Non-existing URL shows 404 page with link to Home | TC-13 (local, mimicked ErrorDocument), TC-20 (live) | automated (TC-13), live (TC-20) | Pass |
| AC-12 | Unique `<title>` "<Page> – <name>", decorative SVG aria-hidden | TC-02, TC-10, test_build `test_one_h1_no_placeholders_unique_titles`, `test_external_links_and_icons` | automated | Pass |
| — | Forms: validation messages, form submit, form errors | — | N/A | N/A: the site has no forms (out of scope, design decision D-03: contact through Telegram/GitHub links). TC-16 checks that there is no `form`, `input` or `textarea` on the contact page. |

Non-functional requirements ("pending" means not yet verified, not covered): NFR-01 (TC-05, widths 360/768/1280/1920), NFR-02 (TC-01, TC-06: selector in the first screen at 360 px), NFR-03 (TC-10..TC-12, TC-15b; Lighthouse Accessibility 100 → TC-25), NFR-04 (test_build, TC-16), NFR-05 (TC-09 rel/https; HTTPS redirect and certificate → TC-20), NFR-06 (TC-15; Lighthouse Performance 98–100 → TC-25), NFR-08 (TC-02, TC-14; live check → TC-21), NFR-09 (TC-17, TC-18 pass on WebKit and Firefox engines; real phones TC-19 pending).

### Test cases

Automated cases are in `tests/test_browser.py`; the method name starts with the test ID (for example `test_tc05_no_horizontal_scroll`). "All pages" means 6 pages × 3 languages = 18 pages.

| ID | Requirement | Steps | Expected | Actual | Result |
|---|---|---|---|---|---|
| TC-01 | FR-11, NFR-02 | Open every page in every language; read the 6 links of `#site-nav`; request each href; collect JS errors | 6 links in the same language, every href returns 200, exactly one link has `aria-current="page"` and it is the current page; no JS errors | All 18 pages: 6 links, all 200, aria-current on the right item, no page errors | Pass |
| TC-02 | AC-01, FR-02, AC-12 | On every page read `.lang-switch` links; click each of the 2 other languages | Links point to the same page in kk/ru/en, current language has `aria-current="true"`; after the click the URL is the same page in the new language, `<html lang>`, `<title>` and `<h1>` change; title has the form "<Page> – <name>"; localStorage `lang` = new language | As expected on all 18 pages, 36 switches | Pass |
| TC-03 | AC-02, FR-03 | Context with browser language de-DE; open `/en/projects.html` (or `/ru/...`), click a language link, open `/`, then click "Contact" in the menu | `/` redirects to the chosen language (not to kk from the browser), menu leads to the contact page in the same language | kk, ru, en all redirected correctly | Pass |
| TC-04 | FR-02, design D-01 (root redirect) | Fresh context with locale ru-RU, en-US, de-DE, kk-KZ; open `/` | ru-RU → `/ru/`, en-US → `/en/`, de-DE → `/kk/`, kk-KZ → `/kk/` | As expected | Pass |
| TC-04b | AC-01 (works without JS) | JavaScript disabled; open `/` | Root page (200) offers links `/kk/`, `/ru/`, `/en/` | As expected | Pass |
| TC-05 | NFR-01, AC-06 | Viewport 360, 375, 768, 1280, 1920 px; open all pages and the 404 page; compare `scrollWidth` and `clientWidth` after fonts load | `scrollWidth <= clientWidth` (no horizontal scroll) | No horizontal scroll on 19 pages × 4 widths | Pass |
| TC-06 | AC-06, NFR-02 | 360×740; on all pages check the menu button, click it, click again, open and press Escape | Button visible, `aria-controls="site-nav"`, `aria-expanded` false → true → false; menu hidden → visible (6 links) → hidden; Escape closes it; language selector inside the first screen | As expected on all 18 pages | Pass |
| TC-06b | FR-11 | 1280 px, open `/en/` | Menu button hidden, 6 menu links visible | As expected | Pass |
| TC-07 | AC-06, AGENTS.md "works with JS disabled" | JavaScript disabled; 360 and 1280 px; all pages | 6 menu links and 3 language links visible, no menu button, no content hidden by the fade-in | As expected on 36 page loads | Pass |
| TC-08 | AC-10, link integrity | JS disabled; on every HTML file in `src/` (18 pages + root + 404) collect all `a[href]`, `link[href]`, `[src]`; request each internal target; check that `#fragment` ids exist | Every internal target returns 200; `#main`, `#privacy` exist in the target page | All targets 200, all fragments exist | Pass |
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
| TC-17 | NFR-09, AC-06 | Live site in Playwright WebKit 26 (Safari engine): desktop 1366 px and iPhone 13 emulation; all 18 pages; on iPhone open the menu and switch kk → ru on Projects | `lang` = folder, one h1, no horizontal scroll, Inter loaded; switch opens the same page in Russian | As expected on 36 page loads, switch → `/ru/projects.html`. A real iPhone is still worth one look by the owner | Pass (engine; re-run after the redesign 05.12.2026) |
| TC-18 | NFR-09 | Live site in Playwright Firefox (desktop 1366 px): all 18 pages, language switch | Same checks as TC-17 | As expected | Pass |
| TC-19 | NFR-09, AC-06 | Manual: Chrome on a real Android phone, 360–412 px | No horizontal scroll, menu button works, text readable | Not run | Pending |
| TC-20 | NFR-05, AC-11 | Manual: on the deployed InfinityFree URL open `http://…` and an unknown URL like `https://…/ru/a/b/c`; check certificate | 301 to HTTPS, valid certificate, real `.htaccess` ErrorDocument shows the custom 404 page with working CSS | `http://ramazan.page.gd/en/contact.html` → 301 to the https URL (curl with the host cookie). Certificate: ZeroSSL ECC DV, CN `page.gd`, valid 19.11.2026–17.02.2027. `/ru/a/b/c` and `/no-such-page.html` → status 404, title "Бет табылмады – …", CSS applied (body font Inter). No HSTS header (as decided, review F8). Screenshot `live_desktop_404_deep.png` | Pass |
| TC-21 | NFR-08, AC-01 | Manual: on the deployed URL read every kk page, look at ә ғ қ ң ө ұ ү һ і, compare with ru/en | All Kazakh letters display in Inter, no squares or fallback font, title and lang correct in all 3 languages | Screenshots of all 18 pages (`docs/evidence/screenshots/live_desktop_*`), letters display correctly; `document.fonts.check('16px Inter','әғқңөүһ')` = true on the live site | Pass |
| TC-22 | NFR-08, R-02 | Manual: native Kazakh speaker reads the kk pages | Text is natural, no machine-translation errors | Not run | Pending |
| TC-23 | US-01..US-08 (usability) | Manual: user test with another person (classmate) on a phone: "find the projects", "switch to Russian", "find how to contact", "find the privacy statement" | Each task done without help, at most 2 clicks from Home (NFR-02); notes recorded | 06.12.2026, 00:21–00:22, a friend on his own phone (iPhone 11, mobile browser, 4G, dark theme): opened the live site, found Projects in kk, ru and en, switched languages with the header switch (stays on the same page), opened Contact (Telegram and GitHub buttons on the first screen), found the privacy statement, opened Home. Kazakh letters, dark theme and the layout look correct. Screenshots: `docs/evidence/screenshots/user_test/` (6 files, sent to me in Telegram). No written remarks from him. Earlier (05–06.12) an AI walked the same tasks in an Android emulator (Pixel 7 profile); its 4 remarks were fixed (DEF-07..DEF-10) | Pass |
| TC-24 | NFR-03 | Manual: screen reader (VoiceOver) reads Home and Projects in kk/ru/en | Image alt, nav landmarks, current page and "opens in new tab" hints are announced | Not run | Pending |
| TC-25 | NFR-03, NFR-06 | Manual: Lighthouse (Chrome DevTools, mobile preset) on local `src/` and on the live URL; check contrast in light and dark theme | Performance ≥ 85, Accessibility ≥ 90, no contrast errors | Lighthouse 12.2.1 on the live site: Performance 98–100, Accessibility 100 (contrast audit passed), table above. Dark theme contrast is not measured by this run | Pass |
| TC-26 | Forms (validation, submit, error messages) | — | — | The site has no forms by design (scope exclusion, D-03) | N/A |

## Manual user testing

User test with another person (TC-23), 06.12.2026, 00:21–00:22: a friend opened https://ramazan.page.gd on their own phone (iPhone 11, mobile browser, 4G, dark theme) and did the tasks: find the projects, switch the language, find how to contact me, find the privacy statement, go back to Home. They opened Projects in Kazakh, Russian and English, switched languages with the header switch (the same page stays open), opened Contact (Telegram and GitHub buttons on the first screen), found the privacy statement and opened Home. Kazakh letters, dark theme and layout looked correct. They sent me 6 screenshots (`docs/evidence/screenshots/user_test/`); there were no written remarks.

Before that, on 05–06.12.2026, an AI assistant walked through the same five tasks in an Android emulator (Pixel 7 profile, Android 15, Chrome 124, page width about 411 px). This is not a test with a person and is recorded separately; its four remarks became DEF-07..DEF-10 and were fixed.

Other manual checks: live 301/HTTPS/404 (TC-20), live Kazakh letters in all pages (TC-21), Lighthouse (TC-25), live Firefox and WebKit/iPhone engine runs (TC-17, TC-18). Not done: a check by a native Kazakh speaker other than me (TC-22), a real Android phone (TC-19) and a screen reader run (TC-24); they stay Pending in the table.

## Defects and corrections

No defects were found by the automated tests in the first run (exchange 3): all 25 tests passed, and no test was weakened to hide a failure.

Two test assertions were corrected during development because the test itself was wrong, not the site:
- TC-10 first counted every `<header>` element; inner pages correctly use `<header class="page-head">` inside `main` (valid HTML5), so the check now counts only the page header (`body > header`).
- TC-14 checked the font of the `h1` node; after the redesign the hero name is split into one `<span>` per word for the load animation, and Chrome reports fonts only for the node's own text, so the check now targets the surname span (it holds ә and і). The rule itself (only Inter) did not change.
- TC-14 first required the letter һ in the Kazakh texts; it is a rare letter and missing from the content is not an error, so it is checked through the rendering probe instead.

Defects found later by manual check:

| ID | Defect | How found | Fix | Status |
|---|---|---|---|---|
| DEF-01 | Content below the first screen is invisible when the page is printed or saved as PDF (reveal elements keep opacity 0) | manual check of a full-page screenshot, then measured opacity in print media | `transition: none` in the print rule of style.css (AI exchange 4), regression test TC-15c | fixed, 26/26 tests passed at that point |
| DEF-02 | Avatar photo had a dark strip at the bottom | manual review of the first AI version | the image was cropped with padding outside the photo; re-cropped the file, removed the CSS workaround | fixed |
| DEF-03 | Browser console error on the live site: `/favicon.ico` 404 (Lighthouse Best Practices 96) | first Lighthouse run on the live URL | added `site-src/favicon.ico` (copied to the site root by build.py), check in test_build | fixed, Best Practices 100 |
| DEF-05 | After the redesign Lighthouse Accessibility 96: the light "dim" words of the running line had contrast 1.8:1 (decorative, aria-hidden, but still checked) | Lighthouse on the live URL, 05.12.2026 | dim words use the muted text colour (over 3:1 for large text) | fixed, Accessibility 100 |
| DEF-06 | After the redesign the orange cursor follower appeared on a phone emulation after a click | screenshot of the open mobile menu | the follower and magnetic buttons react only to `pointerType == "mouse"`; on a touch device (`pointer: coarse`) the element is not created at all (checked with Pixel 7 emulation) | fixed |
| DEF-07 | Sticky header with the language row takes ~12% of a phone screen while reading | AI emulator walk-through (before TC-23) | header slides away while scrolling down and comes back on scroll up; never while the menu is open or has keyboard focus (`menu.js`) | fixed |
| DEF-08 | Menu button says "Menu" also when the menu is open | AI emulator walk-through (before TC-23) | label changes to Жабу / Закрыть / Close and the icon turns into a cross; `aria-expanded` as before | fixed |
| DEF-09 | Large empty gaps on phones; on Contact the GitHub card stayed hidden until more scrolling | AI emulator walk-through (before TC-23) | smaller vertical spacing under 600 px; reveal starts as soon as any part of a block is on screen (was 40 px later), smaller slide distance | fixed |
| DEF-10 | Section numbers differ: Home shows Projects as (02), the Projects page as (03) | AI emulator walk-through (before TC-23) | page number now counts from Education = (01), same as the Home index | fixed |
| DEF-04 | Privacy statement said only that the host "may" set a cookie; on the live site the host always runs a JS check and sets `__test` for 6 hours (review F4) | curl and browser cookies on the live site | privacy text in kk/ru/en now names the cookie, its purpose and 6 hours | fixed |

Observations (not site defects, for the owner to decide):

| ID | Observation | Where |
|---|---|---|
| OBS-01 | (fixed) `AGENTS.md` said "AC-01..AC-11", but `docs/01_requirements.md` defines AC-12 (unique titles, aria-hidden icons). Documentation is inconsistent. | `AGENTS.md`, sections "Read first" and "Acceptance criteria to keep green" |
| OBS-02 | (closed) The real InfinityFree `ErrorDocument` was checked in TC-20 and behaves like the local handler. | `.htaccess` generated by `build.py` |
| OBS-03 | (closed) Lighthouse scores recorded (TC-25). | — |
| OBS-04 | Because of the host's anti-bot check the live site needs JavaScript on the first visit; with JS disabled a visitor sees the host's check page. The site itself works without JS (TC-04b, TC-07, local). Known limitation in 04_Demo.txt. | InfinityFree free plan |

## HTTPS, input validation, secrets, authentication, failure handling, backup

| Area | What I checked | Result |
|---|---|---|
| HTTPS | `http://ramazan.page.gd/...` answers 301 to the https URL (`.htaccess` rewrite), certificate valid on the launch date (TC-20) | OK |
| Security headers | `.htaccess` sets X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy and a strict Content-Security-Policy (`script-src 'self'; style-src 'self'; object-src 'none'; form-action 'none'`); no inline scripts or styles in src/ | OK; HSTS deliberately off (review F8) |
| Input validation | The site has no forms, no login and no query parameters that the site reads; the only stored value is the `lang` key, and lang.js accepts only `kk`, `ru` or `en` | N/A by design (D-03) |
| Secret handling | No passwords, keys or tokens in the repository; the hosting password was never written to git or the report, `ftp.txt` and `.env` are in `.gitignore`; the upload is done through the File Manager in the logged-in dashboard | OK |
| Authentication | Not used: no private content on the site (T2 classification) | N/A |
| External links | Every external link uses https, `target="_blank"` and `rel="noopener noreferrer"` (TC-09) | OK |
| Graceful failure | Custom 404 page with links in 3 languages (TC-13, TC-20); the site works without JavaScript (TC-04b, TC-07); content stays visible if reveal.js does not load (TC-15d) or when printing (TC-15c); motion is off with prefers-reduced-motion (TC-15b) | OK |
| Dependencies | No npm packages or CDN on the site; the build uses only the Python standard library; the only third-party file is the Inter font (OFL), self-hosted | OK |
| Backup of source | Private GitHub repository (github.com/rake1713/personal-website) and the local copy; release tag `v1.0` and a zip archive of the tagged source (`git archive`) | OK |

