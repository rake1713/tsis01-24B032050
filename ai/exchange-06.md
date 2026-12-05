---
id: 6
date: 2026-11-29
tool: Claude Code (general-purpose subagent)
model: Claude Opus 5.5
stage: review
---
## Prompt summary

Read-only agentic review of the whole repository against the requirements, security, accessibility and maintainability.

## Exact prompt

````text
Act as a strict code reviewer for the personal website in /Users/ramazan/Desktop/SE/TSIS 1. Do NOT edit any files.

Context: AGENTS.md (conventions), docs/01_requirements.md (FR-01..FR-12, NFR-01..NFR-09, AC-01..AC-12), docs/02_content_privacy.md, docs/03_design.md. Code: build.py, src/templates/**, src/assets/style.css, lang.js, menu.js, reveal.js, src/content/*.json, tests/. The site will be deployed as static files to InfinityFree (Apache, free plan) over HTTPS; the generated .htaccess is in build.py.

Review the code against four areas:
1. Requirements: is every FR/NFR/AC really implemented? Any requirement only claimed but not met?
2. Security and privacy: .htaccess (HTTPS redirect, headers, what is commented out and why), external links, any personal data that should not be published, anything that could break on InfinityFree.
3. Accessibility: semantics, landmarks, headings order, focus, contrast, language attributes, alt texts, motion.
4. Maintainability: code structure, tests quality, docs vs code consistency.

Output: a numbered list of findings F1..Fn, most important first. For each: severity (high/medium/low), file and line, what is wrong, evidence (quote the code or the requirement), and a concrete suggested fix. Be specific and only report things you checked in the code; mark anything uncertain as "uncertain". At most 15 findings.
````

## Complete response

Tool: Claude Code (general-purpose subagent), model Claude Opus 5.5. Date: 2026-11-29. Complete response:

I reviewed the code for "TSIS 1" without editing anything. To check the build I ran the 7 test_build tests on a copy of the repo in the scratchpad, and all 7 passed. I did not run the Playwright browser suite.

Checked and found fine (not counted as findings):
- **Contrast:** every text/background pair in both themes is at least 5.87:1 (muted on accent-soft is the lowest). Small text on `--accent` is about 6.9:1 in light and 9.3:1 in dark.
- **No inline code:** no inline `<script>`, `style=` or `on*=` attributes appear in dist/.
- **Avatar:** avatar.jpg has no EXIF, GPS or XMP data.
- **Repo contents:** no phone numbers, emails or IP addresses in the tracked files.
- **Language names:** the language names on the root page are endonyms, so their `lang` attributes are correct.
- **HTTPS rewrite:** the two AND-ed conditions in the HTTPS rewrite match InfinityFree's own recipe for its TLS proxy. This is not a bug.

##### Findings

**F1. HIGH (if the repo or its .git is ever published or zipped): personal email in git history**
- **Where:** git metadata. Every commit's `Author:` line holds a personal @gmail.com address (`git log -p --all`).
- **Problem:** AGENTS.md:37 says "No … personal data (phone, email, …) anywhere in the repo". docs/02_content_privacy.md:37 classifies "Personal email" as **omitted**. Any copy that includes .git leaks it, for example the T8 "zip archive of source" or a public GitHub push.
- **Fix:**
  - Set `git config user.email <id>+<user>@users.noreply.github.com`.
  - Rewrite the history with `git filter-repo --mailmap` before any push.
  - Make the release zip with `git archive` so .git is never included.
  - In written evidence, describe the address instead of quoting it.

**F2. MEDIUM: a failure in reveal.js can leave content invisible**
- **Where:**
  - src/assets/menu.js:8 runs `root.classList.add("js")`.
  - style.css:495-501 sets `.js .reveal { opacity: 0 … }`.
  - Only src/assets/reveal.js:20 adds `is-visible`.
- **Problem:** one file hides the content and a different, deferred file shows it again. If reveal.js does not run, the cards, subjects, timeline, contact cards and the `#privacy` section all stay at opacity 0. That can happen through a 404 on FTP upload, a stale cache, a JS error, or a future CSP. Privacy (FR-10), Education (FR-04/05) and Contact (FR-09) would then be blank while still passing "works without JS". TC-12 would not catch it, because `FOCUS_JS` checks only the rect size, not opacity.
- **Fix:**
  - Have reveal.js add its own class (for example `html.reveal-ready`) and gate the CSS on `.reveal-ready .reveal`.
  - Or add a CSS fallback animation that ends visible.
  - Add an opacity check to TC-12.

**F3. MEDIUM: several NFRs are stated as met but have no evidence yet**
- **Where:**
  - docs/01_requirements.md:66-72.
  - docs/04_testing.md:26, 48 and 75-83, where TC-17..TC-25 are all "Pending".
- **Problem:** these requirements have no measurement or check yet:
  - NFR-03: "Lighthouse Accessibility at least 90".
  - NFR-06: "Lighthouse mobile Performance at least 85".
  - NFR-05: "301 to HTTPS … certificate valid on launch date".
  - NFR-08: "verified on the deployed URL".
  - NFR-09: Firefox, Safari and Android checks.

  NFR-09 cannot be covered automatically as things stand, because test_browser.py:104 launches only `chromium … channel="chrome"`.
- **Fix:**
  - Run Lighthouse in Chrome DevTools on local dist/ and record the scores.
  - Run TC-20 and TC-21 after deployment.
  - Add Playwright `firefox` and `webkit` runs for NFR-09.
  - Until then, mark these NFRs "not yet verified" in the traceability table instead of listing them as covered.

**F4. MEDIUM (uncertain, depends on live TC-20): the InfinityFree challenge breaks the no-JS promise and the cookie wording**
- **Where:**
  - AGENTS.md:35 says "site must work with JS disabled".
  - docs/03_design.md:98 (D-01) and TC-07 make the same claim.
  - The privacy text in en.json says "may set its own security cookie".
- **Problem:** the InfinityFree free plan serves a JS and cookie anti-bot check in front of the site. D-04 already admits this for automated tools. A visitor with JS disabled will likely see only "please enable JavaScript", so the no-JS claim holds only on localhost. "May set" probably understates a cookie that is normally set.
- **Fix:**
  - State in AGENTS.md and D-01 that no-JS support is verified locally only.
  - After deploying, check in devtools which cookie is actually set, then reword FR-10 and privacy_items in all 3 languages (for example "sets a technical cookie (…) to block bots").

**F5. MEDIUM (accessibility, WCAG 2.5.3 Label in Name, level A): accessible names don't contain the visible text**
- **Where:**
  - src/templates/partials/header.html:20 (brand link).
  - build.py:183-185 (language switch).
- **Problem:**
  - The brand link `<a class="brand" … aria-label="{{brand_label}}">` shows "R. Tanirbergen" but is named "Ramazan Tanirbergen, home page". kk and ru have the same issue ("Р. Тәнірберген" vs "Рамазан Тәнірберген, басты бет").
  - The language switch shows `<span aria-hidden="true">ҚАЗ</span><span class="visually-hidden">Қазақша</span>`, so the visible "ҚАЗ" is not part of the name.

  AC-01 literally says the user clicks "ҚАЗ", "РУС" or "ENG", yet a voice-control command like "click ҚАЗ" may not match.
- **Fix:**
  - Brand: remove `aria-label` and append `<span class="visually-hidden">, {{home_suffix}}</span>` after the brand text.
  - Language switch: drop `aria-hidden` on the short label and use `ҚАЗ <span class="visually-hidden">(Қазақша)</span>`.

**F6. MEDIUM (maintainability): the "keep green" test command can pass with the browser suite skipped**
- **Where:** tests/test_browser.py:22-25 and :84-85 (`raise unittest.SkipTest("playwright is not installed")`).
- **Problem:** AGENTS.md:28 and :40 and README.md:29 give `python3 -m unittest discover` as the gate, but neither file lists Playwright or Chrome as dependencies. Without them, 20 of 27 tests skip and the run still reports OK. That includes every AC check except the static ones.
- **Fix:**
  - Document `pip install playwright` and the Chrome requirement in README and AGENTS.md (or add `requirements-dev.txt`).
  - Fail instead of skipping when an env var such as `REQUIRE_BROWSER=1` is set, and use it before each release.

**F7. MEDIUM (maintainability): the build's guards have no negative tests**
- **Where:** build.py:97-134 (`shape_errors`, `validate_keys`), :220 (https check), :281-310 (`fill`), :313-320 (`check_output`), :443 (duplicate title).
- **Problem:** README.md:32 advertises that "The build stops with an error if a key is missing … a list has a different length … two pages share a title …". tests/test_build.py only checks the happy-path output. No test proves any of these guards actually fires.
- **Further gaps in build.py:**
  - If a list item lacks a field in all three languages (for example `p["note"]`), the build crashes with a raw `KeyError` instead of a `BuildError`.
  - The https check covers project links only. `telegram_url` and `github_url` (contact.html:11, :16) are not validated.
  - FR-06 ("links only to public repositories listed in docs/facts.md") is not enforced at all.
- **Fix:** add unit tests that call `shape_errors`, `validate_keys`, `fill`, `check_output` and `render_project` on small dicts and assert `BuildError`. Also validate every `*_url` key with the same https rule.

**F8. LOW-MEDIUM (security): the reasons given for commenting out HSTS and CSP are wrong or incomplete**
- **Where:** build.py:398-400.
- **Problem:** the comment says "Enable after HTTPS is confirmed to work on the live site". That reason fits HSTS, but CSP has nothing to do with HTTPS. My grep found no inline scripts, styles or handlers in dist/, so the `'self'`-only policy could ship now.
- **HSTS risk:** `max-age=31536000` straight away is risky on a free host. If the free certificate lapses and renewal is manual (uncertain whether InfinityFree auto-renews), visitors are locked out for a year.
- **Workflow problem:** turning either header on means editing a Python string by hand.
- **Fix:**
  - Enable CSP now, or first as `Content-Security-Policy-Report-Only`.
  - Add `object-src 'none'` to the policy.
  - Start HSTS at `max-age=300`, then 86400, then raise it.
  - Drive both headers with env flags (for example `HSTS=1 CSP=1 python3 build.py`) and assert them in test_htaccess.
  - Separately: if mod_headers or mod_rewrite is missing, `<IfModule>` silently drops the headers or the redirect. Only TC-20 can confirm they work.

**F9. LOW (maintainability): test_htaccess barely checks the .htaccess**
- **Where:** tests/test_build.py:82-85.
- **Problem:** it only asserts the substrings `ErrorDocument 404 /404.html` and `R=301`. A redirect to `http://`, a missing `RewriteCond %{HTTPS} off`, or deleted security headers would all still pass.
- **Fix:** assert that `RewriteRule ^ https://` is present and that each of the 4 header lines exists. Once F8 lands, also assert the HSTS and CSP lines appear when their flags are set.

**F10. LOW (accessibility and usability): technology chips have no separator in the text**
- **Where:** build.py:216 (`"".join(f"<span>{esc(x.strip())}</span>" …)`).
- **Problem:** the text content becomes "PythonaiohttpWebSocketSQLiteReact". That is how it reads in reader mode, copy/paste, with CSS off, and in RSS or search snippets. Screen readers may read it the same way (uncertain, depends on the reader).
- **Fix:** render a real list (`<ul class="tech"><li>Python</li>…`), or add a `<span class="visually-hidden">, </span>` between items.

**F11. LOW (performance and Kazakh rendering): kk pages preload the wrong font file**
- **Where:** build.py:44 (`FONT_PRELOAD = {"kk": "inter-cyrillic.woff2", …}`) and style.css:11 and :19.
- **Problem:** of the Kazakh letters, only і (U+0456) and ұ (U+04B1) fall inside the cyrillic face's unicode-range. ә ғ қ ң ө ү һ are in U+0460-052F, which is served by `inter-cyrillic-ext.woff2`. That file is not preloaded, so headings on kk pages can show a visible font swap mid-word.
- **Fix:** make `FONT_PRELOAD` a list and preload both cyrillic files for kk.

**F12. LOW (docs vs code): test counts in docs/04_testing.md don't match the code**
- **Where:** docs/04_testing.md:16, :22-24, :88 and :98.
- **Problem:** the doc's totals don't agree with each other or with the code:

  | Source | Build tests | Browser tests | Total |
  |---|---|---|---|
  | docs/04_testing.md:16, :22-24 | 6 | 19 ("TC-01..TC-16") | 25 |
  | docs/04_testing.md:88 | | | "all 25 tests pass" |
  | docs/04_testing.md:98 (DEF-01) | | | "26/26" |
  | Actual code | 7 (`test_scripts_menu_and_reveal_are_separate` was added) | 20 (includes TC-15c) | 27 |

  TC-15c also has no row in the test-case table.
- **Fix:** re-run the suite, update the summary and the totals, and add a TC-15c row.

**F13. LOW (docs vs code): AGENTS.md is stale, and OBS-01 is marked fixed but only half-fixed**
- **Where:** AGENTS.md:9-10 and docs/04_testing.md:105.
- **Problem:**
  - AGENTS.md:9 still says "AC-01..AC-11". Only line 40 was updated, although OBS-01 says "(fixed)" for both sections.
  - AGENTS.md:10 says "decisions D-01..D-03", but docs/03_design.md:109 defines D-04.
  - D-04 (03_design.md:111) refers to "04_Demo.txt", which does not exist in the repo.
  - 03_design.md:23 shows the desktop nav row at ≥ 900 px, but style.css:526 switches to the horizontal nav only at 1100 px. Between 900 and 1099 px the menu stays behind the button.
- **Fix:** update AGENTS.md:9-10, create or rename the 04_Demo.txt reference, and align the wireframe breakpoint with the CSS (or the CSS with the doc).

**F14. LOW (SEO and internationalisation): hreflang and canonical URLs are root-relative by default**
- **Where:** build.py:41 and :144-160, README.md:44 ("Optionally rebuild with SITE_URL=…").
- **Problem:** the default build outputs `<link rel="canonical" href="/en/">` and `<link rel="alternate" hreflang="ru" href="/ru/">`. Google requires fully-qualified hreflang URLs, so the deployed site would have hreflang ignored unless the optional step is remembered.
- **Fix:** add a release mode, for example `python3 build.py --release`, that fails when `SITE_URL` is empty. Make it step 1 of the deployment steps instead of an "optional" one.

**F15. LOW (FR-03, accessibility): the 404 page is always in Kazakh, whatever language was chosen**
- **Where:** src/templates/404.html:2 and :6 (`<html lang="kk">`, kk-only `<title>`).
- **Problem:** a visitor who chose Russian and mistypes `/ru/xyz` gets a Kazakh title and h1. RU and EN text appears only as secondary blocks. lang.js is not loaded on this page, so the saved choice is ignored. This partly goes against FR-03 ("chosen language is remembered").
- **Fix:** acceptable as a static page, but load lang.js there too. With JS it can reorder or highlight the block that matches the saved `lang`, or `location.replace` to `/<lang>/404`-style per-language pages. Or document this as a known limitation.

##### Files
- /Users/ramazan/Desktop/SE/TSIS 1/build.py
- /Users/ramazan/Desktop/SE/TSIS 1/src/templates/partials/header.html
- /Users/ramazan/Desktop/SE/TSIS 1/src/templates/404.html
- /Users/ramazan/Desktop/SE/TSIS 1/src/assets/menu.js
- /Users/ramazan/Desktop/SE/TSIS 1/src/assets/reveal.js
- /Users/ramazan/Desktop/SE/TSIS 1/src/assets/style.css
- /Users/ramazan/Desktop/SE/TSIS 1/tests/test_build.py
- /Users/ramazan/Desktop/SE/TSIS 1/tests/test_browser.py
- /Users/ramazan/Desktop/SE/TSIS 1/AGENTS.md
- /Users/ramazan/Desktop/SE/TSIS 1/docs/04_testing.md
- /Users/ramazan/Desktop/SE/TSIS 1/docs/03_design.md

## Output used

15 findings, decisions in docs/05_ai_review.md: 12 accepted, 2 corrected (F8, F1 at first), 1 rejected (F15).

## Problems found

F8: HSTS suggestion does not fit a host-managed free certificate. F1: rewriting history was not needed while the repo was private. F15: a language-switching 404 page would add JS to an error page.

## Changes made

Commit 'Apply agentic review (exchange 6)': reveal fallback (F2), label-in-name (F5), REQUIRE_BROWSER (F6), guard tests (F7), CSP on / HSTS off (F8), F9-F14; docs synced. On 06.12.2026, when the course guide required a public repository, F1 was applied: author email in history replaced with the GitHub noreply address.

## Verification sources

Every finding checked in the code before deciding; 35/35 tests after the fixes; evaluation table in docs/05_ai_review.md.
