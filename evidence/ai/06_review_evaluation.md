My evaluation of exchange 6 (agentic code review, 15 findings)

I checked every finding in the code before deciding. Fixes are in commit "Apply agentic review (exchange 6)". After the fixes 35/35 tests pass with REQUIRE_BROWSER=1.

## Accepted

| Finding | How I verified it | What I changed |
|---|---|---|
| F2 reveal.js failure hides content | Read the code: menu.js added `js`, CSS hid `.js .reveal`, only reveal.js showed it again. A blocked reveal.js would leave Education, Projects, Contact and the privacy section blank | reveal.js now adds its own class `reveal-ready` and CSS hides items only under it; reveal.js is loaded in head without defer so there is no flash. New test TC-15d aborts reveal.js and checks all items have opacity 1 |
| F5 visible label not in accessible name | Built HTML showed `<span aria-hidden="true">ҚАЗ</span>` and `aria-label` on the brand link | Language links now read "ҚАЗ (Қазақша)", the brand link has no aria-label, the hidden text " — home page" is added after the visible name. Test added |
| F6 browser tests can be skipped silently | test_browser.py raised SkipTest when Playwright is missing | `REQUIRE_BROWSER=1` turns the skip into an error; README and AGENTS.md list Playwright and Chrome |
| F7 no negative tests for build guards | test_build.py only had happy-path checks | GuardTest class: missing key, different list length, unknown placeholder, http project link, `--release` without SITE_URL |
| F9 weak .htaccess test | test only checked two substrings | test now checks the HTTPS rewrite rule, every security header, CSP `object-src 'none'` and that HSTS is not set |
| F10 tech chips glued together | text content was "PythonaiohttpWebSocket..." | hidden ", " separators between chips |
| F11 Kazakh pages preload the wrong font | ә ғ қ ң ө ү һ are in U+0460-052F (cyrillic-ext), kk pages preloaded only cyrillic | kk pages preload both files. Test added |
| F12, F13 docs out of date | counted tests (35 now), AGENTS.md still said AC-11 and D-03, wireframe said 900 px but CSS uses 1100 px | docs updated |
| F14 relative hreflang by default | default build printed root-relative canonical | `python3 build.py --release` fails without SITE_URL; it is step 1 of deployment in README |

## Corrected (suggestion changed before applying)

| Finding | Suggestion | What I did instead and why |
|---|---|---|
| F8 HSTS and CSP commented out | enable CSP now, enable HSTS in small steps | CSP accepted and enabled now with `object-src 'none'` (I confirmed there is no inline script or style in dist/). HSTS I left off for the whole project: the certificate on a free InfinityFree subdomain is managed by the host, and I cannot control renewal, so even a short HSTS gives no real benefit here while a lapse would block visitors. The HTTP→HTTPS 301 redirect stays |
| F1 personal email in git commit metadata | rewrite the whole history with git filter-repo | The repository is private, so the address is not published. Rewriting history would change every commit id that the report and the AI evidence refer to. I applied only the part that matters for submission: the source archive is made with `git archive` (no .git folder), and the report does not quote the address |

## Rejected

| Finding | Reason |
|---|---|
| F15 404 page always in Kazakh | The 404 page is one static file served by Apache for any wrong URL, and it already shows the message and a home link in all three languages, each block with its own lang attribute. Making it switch language with JS would add code to an error page that should be as simple as possible, and with the host's anti-bot check JS is not guaranteed. Recorded as a known limitation in 04_Demo.txt |

## Checked after deployment

| Finding | Status |
|---|---|
| F3 NFRs without evidence (Lighthouse, HTTPS, live Kazakh check, other browsers) | Accepted after deploy: Lighthouse 98–100 on the live site, 301 to HTTPS and certificate checked, live 404, live Kazakh check, WebKit and Firefox runs (docs/04_testing.md TC-17, TC-18, TC-20, TC-21, TC-25). Real phones and user test still to do by me |
| F4 anti-bot check and cookie wording | Accepted: the live site always sets the host cookie `__test` for 6 hours after a JS check. The privacy text now says this exactly in all 3 languages (DEF-04) |
