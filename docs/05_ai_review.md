# AI workflow and agentic review (T7)

## Context given to the agent

Tool: Claude Code (Claude Opus 5.5). I did not use vague prompts; every exchange got the same context files and clear limits:

- `AGENTS.md`: repository map, commands, conventions, what is forbidden (no invented facts, no private data, no secrets)
- `docs/01_requirements.md` with stable IDs FR-01..FR-12, NFR-01..NFR-09, US-01..US-09, AC-01..AC-12
- `docs/02_content_privacy.md` (what can be published) and `docs/03_design.md` (architecture and decisions)
- `docs/facts.md`: the only allowed source of personal facts
- the relevant files for the task (for example `build.py`, `site-src/assets/*.js`, `tests/`) and exact reproduction steps for the bug report

Six saved exchanges cover planning, implementation, testing, debugging, refactoring and review: `ai/exchange-01.md` .. `ai/exchange-06.md` (exact prompt, complete response, what I used, problems, changes, verification). The review (exchange 6) was read-only: "Do NOT edit any files", four areas (requirements, security and privacy, accessibility, maintainability), findings with file, evidence and a concrete fix, "mark anything uncertain".

## Review findings

15 findings (F1..F15 in `ai/exchange-06.md`). I checked each one in the code before deciding. Result: 12 accepted, 2 corrected, 1 rejected.

| ID | Suggestion | Decision | Reason | Evidence (commit, file, test) |
| --- | --- | --- | --- | --- |
| R-01 | F2: a failure of reveal.js leaves content invisible; hide items only when the script itself runs | accepted | Confirmed in code: menu.js set `js`, CSS hid `.js .reveal`, only reveal.js showed it again | commit "Apply agentic review (exchange 6)"; `site-src/assets/reveal.js` (`reveal-ready`); test TC-15d |
| R-02 | F5: accessible names do not contain the visible text (WCAG 2.5.3) | accepted | Built HTML had `aria-hidden` on the visible language code and an aria-label on the brand link | language links read "ҚАЗ (Қазақша)"; `build.py` render_lang_switch; test in test_browser |
| R-03 | F6: the test command can pass with the browser suite skipped | accepted | test_browser.py raised SkipTest when Playwright was missing | `REQUIRE_BROWSER=1` in README and AGENTS.md; `tests/test_browser.py` |
| R-04 | F7: build guards have no negative tests | accepted | test_build.py had only happy-path checks | GuardTest class in `tests/test_build.py` (missing key, unknown placeholder, http link, release without SITE_URL) |
| R-05 | F9: the .htaccess test is too weak | accepted | it checked only two substrings | `tests/test_build.py` test_htaccess checks the rewrite rule, every header, CSP and no HSTS |
| R-06 | F10: technology chips are glued together in the text | accepted | text content was "PythonaiohttpWebSocket…" | hidden ", " separators in `build.py` |
| R-07 | F11: Kazakh pages preload the wrong font file | accepted | ә ғ қ ң ө ү һ are in U+0460-052F (cyrillic-ext), kk pages preloaded only cyrillic | kk pages preload both files; test in test_build |
| R-08 | F12, F13: test counts and AGENTS.md out of date | accepted | counts and AC range did not match the code | `docs/04_testing.md`, `AGENTS.md` |
| R-09 | F14: hreflang/canonical root-relative by default | accepted | default build printed root-relative URLs | `build.py --release` fails without SITE_URL; README deployment step 1 |
| R-10 | F3: NFRs claimed without evidence (Lighthouse, HTTPS, live Kazakh, browsers) | accepted | true before deployment | after deploy: TC-17, TC-18, TC-20, TC-21, TC-25 in `docs/04_testing.md` |
| R-11 | F4: the host anti-bot check sets a cookie; privacy text too vague | accepted | live site always sets `__test` for 6 hours after a JS check | privacy text in kk/ru/en (DEF-04); `site-src/content/*.json` |
| R-12 | F8: enable CSP now and HSTS in small steps | corrected | CSP accepted; HSTS left off because the free certificate is managed by the host and a lapse would lock visitors out | `src/.htaccess` (CSP on, HSTS comment); test_htaccess |
| R-13 | F1: personal email in git commit metadata, rewrite history | corrected | while the repo was private I only made the source zip with `git archive`; when the course guide required a public repo (06.12.2026) I rewrote the author email to the GitHub noreply address | `git log --format=%ae` shows only the noreply address |
| R-14 | F15: the 404 page is always in Kazakh, make it follow the chosen language | rejected | one static error page for Apache; it already shows the message and a home link in all three languages with their own lang attributes; extra JS on an error page is not worth it and JS is not guaranteed behind the host check | `src/404.html`; known limitation in `submission/04_Demo.txt` |
