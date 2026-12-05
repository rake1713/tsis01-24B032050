---
id: 4
date: 2026-11-29
tool: Claude Code (general-purpose subagent)
model: Claude Opus 5.5
stage: debugging
---
## Prompt summary

Bug report: blocks below the first screen are empty when a page is printed or saved as PDF; find the cause and fix it with a regression test.

## Exact prompt

````text
Bug report for the personal website in /Users/ramazan/Desktop/SE/TSIS 1 (read AGENTS.md first).

Symptom: when I print a page or save it as PDF from the browser (Ctrl+P), most cards and blocks are missing on the paper. It also happens in a full-page screenshot taken right after load. Reproduce: build with `python3 build.py`, serve with `python3 -m http.server 8731 -d dist`, open http://localhost:8731/ru/projects.html in a 390x800 viewport, wait 1.5 s, then in DevTools emulate print media. Measured computed opacity of all `.reveal` elements: on screen "1,1,0,0,0,0,0,0,0" and in print "1,1,0,0,0,0,0,0,0". Only the elements inside the first viewport are visible.

Relevant code: src/assets/menu.js (line ~32, IntersectionObserver for `.reveal`) and src/assets/style.css (lines ~496-501 `.js .reveal`, line ~539).

Tasks:
1. Find the root cause and explain it in 2-4 sentences.
2. Fix it with the smallest change: content must always be visible in print, and the scroll animation must stay on screen (still disabled with prefers-reduced-motion and without JS).
3. Add a regression test in tests/test_browser.py that fails before the fix and passes after it (emulate print media and check every `.reveal` element has opacity 1 on every page).
4. Run `python3 -m unittest discover -s tests -v` and show the result. Show the diff of the fix.
````

## Complete response

Tool: Claude Code (general-purpose subagent), model Claude Opus 5.5. Date: 2026-11-29. Complete response:

Fixed with a one-line CSS change. The new regression test failed before the fix and passes after it, and the full suite passes (26 tests).

**Root cause.** The print rule `@media print { .js .reveal { opacity: 1; transform: none; } }` does win the cascade. It comes later in the file and has the same specificity as the fade-in rule. But it does not override `transition: opacity .6s, transform .6s` from the `prefers-reduced-motion: no-preference` block. So switching to print media starts a 0.6 s transition from 0 to 1 instead of showing the content at once. The browser prints, and `getComputedStyle` reads, the value at the start of that transition, which is 0. Every `.reveal` element the IntersectionObserver hasn't marked `.is-visible` yet, meaning everything below the first screen, comes out blank. I checked this in Chrome on `/ru/projects.html` at 390x800: on screen the values were `1,1,0,0,0,0,0,0,0`, the same right after switching to print, and all `1` one second later.

**Fix** in `/Users/ramazan/Desktop/SE/TSIS 1/src/assets/style.css`:
```diff
 @media print {
   .site-header, .site-footer, .skip-link { display: none; }
-  .js .reveal { opacity: 1; transform: none; }
+  .js .reveal { opacity: 1; transform: none; transition: none; }
   body { background: #fff; color: #000; }
 }
```
The scroll animation on screen is unchanged. It is still off with prefers-reduced-motion and without JS, because the `.js` class and the media query are untouched; TC-07 and TC-15b still pass.

**Regression test:** `test_tc15c_print_shows_all_reveal_content` in `/Users/ramazan/Desktop/SE/TSIS 1/tests/test_browser.py`, in `PerformanceTest`.
- It loads each of the 18 pages (6 pages × 3 languages) at 390x800 in screen media, then switches to print media.
- It checks that there is at least one `.reveal` element and that every one has opacity `1`.
- It also checks that on screen `/ru/projects.html` still has some `.reveal` at opacity 0, so the animation can't be removed by accident.
- Before the fix it failed on every page (kk/index, kk/education, …).

**Result of `python3 -m unittest discover -s tests -v`:** `Ran 26 tests in 46.987s — OK`. The 20 browser tests, including the new one, and the 6 build tests all pass.

**Still open: the full-page screenshot right after load.** That happens in screen media, so this fix doesn't change it. Cards below the first viewport stay at opacity 0 until they are scrolled into view, which is how the scroll animation is meant to work on screen. To get a full screenshot, scroll the page first or capture with print or reduced-motion emulation.

Nothing was committed.

## Output used

Root cause (the print rule did not stop the 0.6 s opacity transition, so the printed value was the start value 0) and the one-line fix transition: none in the print rule, plus regression test TC-15c.

## Problems found

None in the answer. I had found the bug myself on a full-page screenshot and measured the opacity before asking.

## Changes made

Commit 'Fix DEF-01: reveal content invisible in print (AI exchange 4), regression test TC-15c'.

## Verification sources

TC-15c failed before and passed after the fix; printed /ru/projects.html myself, all cards present; full suite passed (26 tests). DEF-01 in docs/04_testing.md.
