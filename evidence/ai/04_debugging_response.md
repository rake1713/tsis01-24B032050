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
