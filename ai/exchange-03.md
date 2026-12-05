---
id: 3
date: 2026-11-29
tool: Claude Code (general-purpose subagent)
model: Claude Opus 5.5
stage: testing
---
## Prompt summary

Write automated Playwright browser tests for the acceptance criteria and a testing document with a traceability table.

## Exact prompt

````text
Testing task for the personal website in /Users/ramazan/Desktop/SE/TSIS 1 (read AGENTS.md, docs/01_requirements.md with AC-01..AC-12 and NFR-01..NFR-09, docs/03_design.md, build.py, tests/test_build.py).

1. Write automated browser tests in tests/test_browser.py using Python Playwright (already installed, launch with chromium channel="chrome"). The test module must build the site, start `python3 -m http.server` on a free port serving dist/, and stop it at the end. Cover at least:
   - navigation: every nav link on every page in every language returns 200 and aria-current is on the right item
   - language switching: from every page the 3 language links go to the same page in the other language; title, h1 and <html lang> change; after choosing a language, opening "/" redirects to it (localStorage)
   - root redirect by browser language (ru-RU → /ru/, en-US → /en/, de-DE → /kk/)
   - responsive: no horizontal scroll at 360, 768, 1280 px on every page; mobile menu button toggles aria-expanded and shows the menu; with JavaScript disabled the menu links are visible
   - links: all internal href/src targets exist; external links have target=_blank and rel="noopener noreferrer"
   - accessibility: one h1, all img have non-empty alt, keyboard Tab reaches the skip link first and focus is visible (outline or box-shadow not none), html lang matches folder
   - error handling: an unknown URL served through a small handler that mimics .htaccess ErrorDocument returns the 404 page with links home in 3 languages and working CSS at a deep path like /ru/a/b/c
   - Kazakh letters ә ғ қ ң ө ұ ү һ і are rendered with the Inter font (check document.fonts / computed font-family and that the cyrillic-ext font file is requested)
2. Run all tests (`python3 -m unittest discover -s tests -v`) and also measure Lighthouse if `npx lighthouse` works offline on this machine (mobile preset, local URL); if it does not work, say so instead of guessing scores.
3. Create docs/04_testing.md: a traceability table AC-01..AC-12 → test IDs (TC-01...) → automated/manual → result; a test case list with at least 12 cases (ID, requirement, steps, expected, actual, result) including manual cases that cannot be automated here (real Safari/iOS, Firefox, Android Chrome, deployed HTTPS site, Kazakh text check on the live URL, user test with another person) marked "pending"; forms marked N/A with the reason.
4. Do NOT fix defects in the site source. If a test fails because of a real defect, keep the test, and list every defect (ID DEF-01..., what, where, how to reproduce) at the end of your answer and in docs/04_testing.md.
Answer with: test results summary, Lighthouse numbers or the reason they are missing, defect list.
````

## Complete response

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

## Output used

tests/test_browser.py (19 Playwright tests) and docs/04_testing.md (traceability table, 26 test cases). First run 25/25 passed.

## Problems found

Two assertions were wrong, not the site: TC-10 counted every <header> (inner pages correctly have a page-head header inside main); TC-14 required the rare letter һ in the texts. Lighthouse could not run (npm network blocked at that time).

## Changes made

TC-10 now counts only the page header, TC-14 checks the font rendering instead of the letter. Lighthouse measured later on the live site (TC-25). Manual tests left Pending on purpose.

## Verification sources

Ran the suite myself and read each test against its acceptance criterion; docs/04_testing.md; commit 'Testing (AI exchange 3)'.
