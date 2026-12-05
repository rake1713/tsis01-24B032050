My evaluation of exchange 4 (debugging)

Problem: when a page is printed or saved as PDF, all blocks below the first screen are empty (DEF-01). I found it on a full-page screenshot and measured the opacity of `.reveal` elements before asking.

Accepted: the root cause (the print rule did not stop the 0.6 s opacity transition, so the browser printed the value at its start, 0) and the one-line fix `transition: none` in the print rule.

How I verified it: the new regression test TC-15c failed before the fix and passed after it; I printed /ru/projects.html myself and all cards were there; the whole suite passed (26 tests). The animation on screen did not change.
