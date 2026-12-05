---
id: 1
date: 2026-11-29
tool: Claude Code (general-purpose subagent)
model: Claude Opus 5.5
stage: planning
---
## Prompt summary

Before any code: review my requirements, content/privacy plan and design against the TSIS #01 brief and list gaps and problems.

## Exact prompt

````text
You are reviewing the plan of a student project before any code is written.

Project: personal website of a KBTU student for the Software Engineering course (TSIS #01). The brief is in "Lesson 14 - Software Engineering - TSIS 01.pdf" (text summary below). The site must be in Kazakh, Russian and English, work on desktop and mobile, be hosted on InfinityFree free subdomain over HTTPS, and show: home with introduction and language selector, education (KBTU, major, high school), completed subjects, hobbies/achievements/extracurricular, projects, future plans, contact links and a short privacy statement, accessible navigation, meaningful titles, alt text.

Read these files in the repository /Users/ramazan/Desktop/SE/TSIS 1:
- docs/01_requirements.md (FR, NFR, user stories, acceptance criteria, backlog)
- docs/02_content_privacy.md (content inventory, privacy classification, risks)
- docs/03_design.md (sitemap, wireframes, architecture, design decisions)
- docs/diagrams/*.mmd (Mermaid diagrams)
- docs/facts.md and AGENTS.md

Task: review the plan BEFORE implementation. Answer in English, in this structure:
1. Gaps: brief requirements that the plan does not cover or covers weakly (cite the brief item and the missing FR/NFR/AC).
2. Problems: requirements that are not testable, contradictions between documents, risky design choices for InfinityFree free hosting.
3. Suggestions: concrete, numbered, each with the file to change and the exact new or changed requirement text.
Keep it under 600 words. Do not edit any files.
````

## Complete response

Tool: Claude Code (general-purpose subagent), model Claude Opus 5.5. Date: 2026-11-29. Complete response:

##### Plan review: TSIS #01 personal website (no files edited)

###### 1. Gaps
- **G1. Browser compatibility (T6 asks for it among the 12 or more tests).** No NFR names which browsers or devices must work.
- **G2. Meaningful titles and decorative images ("Required content: meaningful page titles, alternative text").** NFR-08 only says titles are translated, not that each page's title is unique and descriptive. AC-09 covers "meaningful" images but nothing says decorative inline SVGs need `aria-hidden`.
- **G3. HTTPS ("use the HTTPS version").** NFR-05 says the site is "served over HTTPS", but nothing requires HTTP to redirect to HTTPS. `.htaccess` appears only in components.mmd, not in the 03_design sitemap.
- **G4. Characters checked on the deployed site (T5).** NFR-08 never says the Kazakh and Cyrillic check happens on the live URL.
- **G5. Forms and validation messages (T5, T6, T8).** These are not applicable here, but no document says so, so a grader will see them as missing tests.
- **G6. Source backup and release tag (T6, T8).** Neither appears in the NFR list or the backlog.
- **G7. Privacy statement content (FR-10).** FR-10 does not say what the statement must contain, such as the `lang` localStorage key and the host's cookie.

###### 2. Problems
- **P1. Font subset contradiction.** 02_content_privacy says Inter comes from Google Fonts, but 03_design says it is self-hosted, and AGENTS.md says "no CDNs". The bigger risk: a "Latin + Cyrillic" subset in Google's split does not include ә ғ қ ң ө ү һ. Those come from cyrillic-ext, so the letters would fall back to another font. This breaks NFR-08.
- **P2. The "works with JS disabled" promise may fail on InfinityFree.** As I understand InfinityFree's free plan, it adds a JavaScript and cookie anti-bot check (often called `__test`/aes.js). This needs checking on the live subdomain. If it is there, it would block first visits without JS, plus curl, link checkers and URL validators. That would hurt D-01 and the deployed-site tests, and the privacy statement would need to describe it.
- **P3. Backlog priority vs. the brief.** The privacy statement (FR-10) and the accessibility work are "Should, iteration 2", but both are required content. They should be Must.
- **P4. 404 page paths.** At URLs like `/ru/a/b`, relative asset paths in 404.html will break. ErrorDocument also needs an absolute path.
- **P5. Hard to test as written:**
  - FR-06 "safe to publish" is not defined.
  - The root redirect rule ("browser language, default Kazakh") gives no mapping.
  - NFR-06 does not say whether Lighthouse runs locally or on the live site, and the InfinityFree server will change the score.
  - NFR-03 contrast does not mention dark mode.
- **P6. Content inventory vs. facts.** facts.md contains the public rake-diary repo link, but the inventory lists only the GitHub profile.
- **P7. Link attributes differ.** NFR-05 says `rel="noopener"`, while AGENTS.md says `noopener noreferrer`. Make them match.

###### 3. Suggestions
1. **01_requirements.md, add NFR-09:** "Compatibility: site works in latest Chrome, Firefox, Safari (macOS/iOS) and Chrome Android; verified by manual test."
2. **01_requirements.md, add AC-12:** "Given any page in any language, When it loads, Then `<title>` is unique and has the form '<Page> – Ramazan Tanirbergen' in that language; decorative SVGs have `aria-hidden="true"`."
3. **01_requirements.md, change NFR-05 to:** "All HTTP requests redirect (301) to HTTPS via .htaccess; certificate valid on launch date; external links use `rel="noopener noreferrer"`." Also add `.htaccess` to the 03_design.md sitemap.
4. **01_requirements.md, NFR-08, add:** "Verified on the deployed URL in all three languages."
5. **01_requirements.md, Scope, add:** "No forms, so validation messages and form tests are N/A (documented in the traceability table)."
6. **01_requirements.md, backlog:** move "privacy statement" and "alt text, titles, keyboard focus" to Must, iteration 1. Add "Git tag v1.0 + zip archive of source" as Must, iteration 2.
7. **01_requirements.md, change FR-10 to:** "Privacy statement (in contact.html#privacy, linked from every footer) states: no forms, no analytics, one localStorage key `lang`, host security cookie."
8. **03_design.md, Reuse table:** "Inter woff2 self-hosted, subsets latin + cyrillic + cyrillic-ext (Kazakh letters)". In **02_content_privacy.md**, change the source to "self-hosted copy, OFL 1.1".
9. **03_design.md, add risk/decision D-04:** "InfinityFree JS/cookie anti-bot check may block non-JS clients; automated checks run on local dist/, live checks in a real browser; limitation recorded in 04_Demo.txt."
10. **03_design.md, Architecture, add:** "404.html uses root-absolute paths (/assets/...); `.htaccess`: `ErrorDocument 404 /404.html`; delete InfinityFree's default files from htdocs."
11. **01_requirements.md, change FR-06 to:** "...a link only to public repositories listed in docs/facts.md." Also add the rake-diary link to the 02_content_privacy.md inventory.
12. **03_design.md, Language switching, add:** "Root mapping: navigator.language ru* → /ru/, en* → /en/, anything else → /kk/."
13. **01_requirements.md, change NFR-06 to:** "Lighthouse mobile Performance ≥ 85 measured on local dist/; live score recorded but may be lower due to the host."
14. **01_requirements.md, change NFR-03 to:** "contrast WCAG AA in both light and dark themes; animations respect prefers-reduced-motion."

## Output used

G1 (NFR-09 browsers), G2 (AC-12 unique titles, aria-hidden icons), G3 (HTTPS redirect in NFR-05), G4 (live check in NFR-08), G5 (forms N/A), G6 (tag + zip in backlog), G7 (content of the privacy statement), P3 (privacy and accessibility moved to Must), P4 (root-absolute paths in 404), P5, P6, P7 (noopener noreferrer everywhere).

## Problems found

P1 was only partly right: the documents contradicted each other (Google Fonts vs self-hosted), but the downloaded font files already had the cyrillic-ext subset with Kazakh letters. P2 (InfinityFree anti-bot check) was a guess, the agent said itself it was not sure.

## Changes made

Updated docs/01_requirements.md, 02_content_privacy.md, 03_design.md; fixed only the documents for P1; added decision D-04 for P2 and checked it later on the live site.

## Verification sources

Commit 'Apply plan review (AI exchange 1)'. Font check: ә ғ қ ң ө ү һ are inside U+0460-052F of inter-cyrillic-ext.woff2, і and ұ in the cyrillic subset. P2 confirmed on the live site (cookie __test, DEF-04).
