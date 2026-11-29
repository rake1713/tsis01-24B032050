Tool: Claude Code (general-purpose subagent), model Claude Opus 5.5. Date: 2026-11-29. Complete response:

Testing is finished. All 25 tests pass, the tests found no defects in the site, and Lighthouse could not be measured. I made no changes to the site source.

**Files**
- `/Users/ramazan/Desktop/SE/TSIS 1/tests/test_browser.py` (new): Playwright with Chrome (`channel="chrome"`). It runs `build.py`, starts `python3 -m http.server` on a free port to serve `dist/`, and stops it at the end. For the 404 case it also starts a small handler that copies `.htaccess` `ErrorDocument 404 /404.html`: a missing file gets the body of `/404.html` with status 404.
- `/Users/ramazan/Desktop/SE/TSIS 1/docs/04_testing.md` (new): test environment, run summary, a table linking AC-01..AC-12 to test IDs, 26 test cases, a defects section and observations.

**Test results** (`python3 -m unittest discover -s tests -v`): 25 run, 25 OK, about 50 s. That is the 6 existing build checks plus 19 new browser tests (TC-01..TC-16). Most browser tests loop over all 18 pages (6 pages × 3 languages).
- **Navigation (TC-01):** every nav link returns 200, `aria-current` is on the right item, and no page has JavaScript errors.
- **Language switching (TC-02 to TC-04b):**
  - From every page the language links go to the same page in the other language, and title, h1 and `<html lang>` change. Titles have the form "<Page> – <name>".
  - After choosing a language, opening `/` redirects to it.
  - By browser language: ru-RU → `/ru/`, en-US → `/en/`, de-DE → `/kk/`, kk-KZ → `/kk/`.
  - With JavaScript off, the root page still links to all 3 languages.
- **Responsive (TC-05 to TC-07):**
  - No horizontal scroll at 360, 768, 1280 and 1920 px on all pages and the 404 page.
  - The mobile menu button toggles `aria-expanded` false → true → false and shows and hides the menu; Escape closes it.
  - At 360 px the language switcher is visible without scrolling.
  - With JavaScript disabled the menu links are visible.
- **Links (TC-08, TC-09):** every internal href/src target exists, including `#main` and `#privacy`. External links use https, `target=_blank` and `rel="noopener noreferrer"`.
- **Accessibility (TC-10 to TC-12):**
  - One h1 per page, every img has alt text, `<html lang>` matches the folder, and every svg has `aria-hidden`.
  - The first Tab press reaches the skip link, and its focus outline is visible.
  - Every Tab stop on every page has a visible focus indicator.
- **404 (TC-13):** `/ru/a/b/c` and two other unknown URLs return status 404 with the custom page. It has links to `/kk/`, `/ru/` and `/en/`, and `style.css` loads (200) and is applied.
- **Kazakh font (TC-14):** `inter-cyrillic-ext.woff2` is requested (200) and `document.fonts.check` passes. Chrome's own report of the font used for each glyph shows Inter, with no fallback, for both the h1 and a test span containing all 9 letters "әғқңөұүһі".
- **Extra tests:**
  - Page weight (TC-15): 117–148 KB per page, under the 1.5 MB limit.
  - Reduced motion (TC-15b): content is fully visible with no animation.
  - Content (TC-16): Education, Projects and Contact contain what AC-03, AC-04 and AC-07 require, and the site has no forms.

I fixed two of my own test assertions during development; neither was a site problem:
- The header count first counted every `<header>`. Inner pages correctly have a `<header class="page-head">` inside `main`, so the test now counts only the page header.
- I first required the letter һ to appear in the Kazakh texts. It is rare and is not used anywhere in the current content, so it is now checked only through the test span.

**Lighthouse:** not measured, no scores. `npx lighthouse` is not installed and is not in the npm cache: `npx --offline lighthouse --version` fails with `ENOTCACHED`. It is listed as manual case TC-25, pending.

**Manual cases marked "pending"** in `04_testing.md`:
- TC-17: Safari on iOS and macOS
- TC-18: Firefox
- TC-19: Chrome on a real Android phone
- TC-20: the deployed site — HTTPS redirect, certificate and the real `ErrorDocument` 404
- TC-21: Kazakh text check on the live URL
- TC-22: review by a native Kazakh speaker
- TC-23: user test with another person
- TC-24: VoiceOver screen reader
- TC-25: Lighthouse and contrast

Forms are marked N/A because the site has no forms by design (decision D-03).

**Defect list:** none. No DEF-xx entries, and no test was weakened to make it pass. The doc also lists three observations that are not site defects:
- **OBS-01:** `AGENTS.md` refers to "AC-01..AC-11", but `docs/01_requirements.md` defines AC-12.
- **OBS-02:** the 404 behaviour was tested only with my local copy of the `ErrorDocument` rule; the real InfinityFree server is unchecked until TC-20 is run.
- **OBS-03:** the Lighthouse scores required by NFR-03 and NFR-06 are still missing.
