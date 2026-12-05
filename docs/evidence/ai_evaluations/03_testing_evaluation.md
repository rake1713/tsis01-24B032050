My evaluation of exchange 3 (testing)

Used: tests/test_browser.py (19 browser tests, Playwright + Chrome) and docs/04_testing.md with the traceability table and 26 test cases. First run: 25 of 25 passed.

What I checked: I ran the suite myself, read each test to see that it really checks the acceptance criterion and is not weakened, and opened the pages the tests talk about.

Corrected: two assertions were wrong, not the site.
- TC-10 counted every `<header>` element, but inner pages correctly have `<header class="page-head">` inside main; now only the page header is counted.
- TC-14 required the letter һ in the Kazakh text; it is rare and its absence is not an error, so the font rendering is checked instead.

Not done by the AI: Lighthouse could not run at that time (npm network was blocked). I measured it later on the live site (TC-25). Manual tests (real phone, user test, screen reader) were left as Pending on purpose and are done or marked honestly in docs/04_testing.md.
