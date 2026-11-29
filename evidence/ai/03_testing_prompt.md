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
