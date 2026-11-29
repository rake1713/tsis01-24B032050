Refactoring task for the personal website in /Users/ramazan/Desktop/SE/TSIS 1 (read AGENTS.md and docs/03_design.md first).

Problems I noticed while reading the code:
- src/assets/menu.js also contains the scroll "reveal" animation code (IntersectionObserver). A file called menu.js should only handle the mobile menu.
- build.py has grown into one long file; I want it easy to explain at the defence.

Tasks:
1. Move the reveal animation into its own file src/assets/reveal.js and load it on every page; menu.js keeps only the menu logic. Behaviour must stay exactly the same (also with JS disabled and with prefers-reduced-motion).
2. Review build.py for maintainability: split it into small named functions with docstrings where useful (load content, validate keys, render page, write .htaccess, copy assets), remove dead code and duplication, keep standard library only. Do not change the generated HTML except what is needed for reveal.js.
3. Prove the behaviour did not change: build before and after, compare dist/ (diff of all HTML except the new script tag and asset hashes) and run `python3 -m unittest discover -s tests -v`.
4. Answer with: list of changes, the dist/ comparison result, test result, and anything you decided NOT to refactor and why.
