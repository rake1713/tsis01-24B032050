Act as a strict code reviewer for the personal website in /Users/ramazan/Desktop/SE/TSIS 1. Do NOT edit any files.

Context: AGENTS.md (conventions), docs/01_requirements.md (FR-01..FR-12, NFR-01..NFR-09, AC-01..AC-12), docs/02_content_privacy.md, docs/03_design.md. Code: build.py, src/templates/**, src/assets/style.css, lang.js, menu.js, reveal.js, src/content/*.json, tests/. The site will be deployed as static files to InfinityFree (Apache, free plan) over HTTPS; the generated .htaccess is in build.py.

Review the code against four areas:
1. Requirements: is every FR/NFR/AC really implemented? Any requirement only claimed but not met?
2. Security and privacy: .htaccess (HTTPS redirect, headers, what is commented out and why), external links, any personal data that should not be published, anything that could break on InfinityFree.
3. Accessibility: semantics, landmarks, headings order, focus, contrast, language attributes, alt texts, motion.
4. Maintainability: code structure, tests quality, docs vs code consistency.

Output: a numbered list of findings F1..Fn, most important first. For each: severity (high/medium/low), file and line, what is wrong, evidence (quote the code or the requirement), and a concrete suggested fix. Be specific and only report things you checked in the code; mark anything uncertain as "uncertain". At most 15 findings.
