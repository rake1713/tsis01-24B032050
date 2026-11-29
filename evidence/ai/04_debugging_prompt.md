Bug report for the personal website in /Users/ramazan/Desktop/SE/TSIS 1 (read AGENTS.md first).

Symptom: when I print a page or save it as PDF from the browser (Ctrl+P), most cards and blocks are missing on the paper. It also happens in a full-page screenshot taken right after load. Reproduce: build with `python3 build.py`, serve with `python3 -m http.server 8731 -d dist`, open http://localhost:8731/ru/projects.html in a 390x800 viewport, wait 1.5 s, then in DevTools emulate print media. Measured computed opacity of all `.reveal` elements: on screen "1,1,0,0,0,0,0,0,0" and in print "1,1,0,0,0,0,0,0,0". Only the elements inside the first viewport are visible.

Relevant code: src/assets/menu.js (line ~32, IntersectionObserver for `.reveal`) and src/assets/style.css (lines ~496-501 `.js .reveal`, line ~539).

Tasks:
1. Find the root cause and explain it in 2-4 sentences.
2. Fix it with the smallest change: content must always be visible in print, and the scroll animation must stay on screen (still disabled with prefers-reduced-motion and without JS).
3. Add a regression test in tests/test_browser.py that fails before the fix and passes after it (emulate print media and check every `.reveal` element has opacity 1 on every page).
4. Run `python3 -m unittest discover -s tests -v` and show the result. Show the diff of the fix.
