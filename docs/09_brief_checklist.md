# Brief checklist (self-check against the TSIS #01 brief)

Status on 05.12.2026. "Done" means I checked it myself on the live site or in the repository. "Waiting" means only I (the student) can do it.

## General rules

| Brief requirement | Status | Where / evidence |
|---|---|---|
| Original personal website, documented vibe-coding workflow | Done | `ai/`, git history |
| Kazakh, Russian and English, desktop and mobile | Done | 18 pages, `docs/evidence/screenshots/` |
| Individual work, no copying | Done | own content (`docs/facts.md`), own design drafts in `design-drafts/` |
| Truthful information; no private identifiers, home address, phone, grades or documents | Done | `docs/02_content_privacy.md`; only Telegram and GitHub are published |
| Authentication (optional) | Not used | no private content on the site, so no login is needed |
| Animations encouraged | Done | `site-src/assets/motion.js`, reveal, hover layer; off with prefers-reduced-motion |
| InfinityFree hosting, free subdomain, nothing bought | Done | https://ramazan.page.gd |

## Required website content

| Brief requirement | Status | Where |
|---|---|---|
| Home page with short introduction and clear language selector | Done | `/kk/`, `/ru/`, `/en/`, switch in the header of every page |
| Education: KBTU, major, previous high school | Done | Education page |
| Completed subjects with accurate descriptions | Done | Education page, subjects list |
| Hobbies, achievements, extracurricular activities | Done | Activities page |
| Projects or evidence of skills, links only when safe | Done | Projects page (6 projects, one public repo link) |
| Future study or career plans | Done | Plans page |
| Contact or professional links and a short privacy statement | Done | Contact page, `#privacy`; link in every footer |
| Accessible navigation, meaningful titles, alt text, responsive layout | Done | TC-08..TC-12, Lighthouse Accessibility 100 |

## Eight tasks

| Task | Brief requirement | Status | Where |
|---|---|---|---|
| T1 | Audience, goals, scope, constraints, risks, exclusions | Done | `docs/01_requirements.md` |
| T1 | ≥8 FR, ≥6 NFR (responsiveness, usability, accessibility, privacy, security, performance, maintainability) | Done | FR-01..FR-12, NFR-01..NFR-09 |
| T1 | ≥6 user stories, Given/When/Then, stable IDs | Done | US-01..US-09, AC-01..AC-12 |
| T1 | Prioritized backlog, ≥2 iterations | Done | backlog + iterations 1 and 2 |
| T1 | Changes after teacher checkpoints | Done (no checkpoints held) | honest note + self-check log in `docs/01_requirements.md` |
| T2 | Content inventory in 3 languages, source and owner of every photo/icon | Done | `docs/02_content_privacy.md` |
| T2 | Each detail public / private / omitted; permission for other people | Done | same file; no other people on the site |
| T2 | Privacy and ethical risk assessment (oversharing, copyright, false claims, AI bias, account security) | Done | same file |
| T2 | Contact method without unnecessary personal data | Done | Telegram + GitHub only |
| T3 | Sitemap, low-fidelity wireframes desktop + mobile | Done | `docs/03_design.md` |
| T3 | Use-case/sequence + component/class diagram in Mermaid/PlantUML | Done | `docs/diagrams/` |
| T3 | Architecture, navigation, language switching, storage | Done | `docs/03_design.md` |
| T3 | ≥2 design decisions with trade-offs; reused components licensed | Done | D-01..D-06; Inter (OFL) |
| T4 | Exact initial prompt and first usable output saved | Done | `docs/evidence/initial_prompt.md`, `docs/evidence/first_output/`, git tag `ai-first-output` |
| T4 | Semantic HTML, maintainable CSS, JS; content separate from presentation | Done | `site-src/content/*.json` + `site-src/templates/` |
| T4 | Repository with meaningful commits, README.md, AGENTS.md | Done | public GitHub repo `tsis01-24B032050` |
| T4 | Remove unused code, placeholders, fabricated claims, secrets, packages | Done | no packages; secrets never in git (`ftp.txt` ignored) |
| T5 | Complete kk/ru/en content, navigation, buttons, metadata | Done | 3 JSON files with the same keys (tested) |
| T5 | Language switch from every main page without getting lost | Done | switch keeps the same page (TC-03) |
| T5 | Correct lang, UTF-8, Kazakh letters on the deployed site | Done | TC-14, TC-21 |
| T5 | Translations reviewed by me | Done | `docs/02_content_privacy.md`; native-speaker check TC-22 waiting |
| T6 | Traceability table AC → test → result | Done | `docs/04_testing.md` |
| T6 | ≥12 tests incl. navigation, languages, responsive, links, forms, accessibility, browsers, errors, deployed site | Done | 25 test cases, 36 automated tests, `docs/tests.csv` |
| T6 | Manual user test with at least one other person | Done | TC-23: friend on iPhone 11, 06.12.2026, screenshots in `docs/evidence/screenshots/user_test/`; earlier AI emulator walk-through, 4 fixes (DEF-07..DEF-10) |
| T6 | Security: HTTPS, input validation, secrets, graceful failure, backup | Done | `docs/04_testing.md` last section |
| T7 | ≥6 AI exchanges (planning, implementation, testing, debugging, refactoring, review), tool and model names | Done | `ai/exchange-01..06.md` |
| T7 | Context engineering | Done | AGENTS.md, facts file, prompts with files and constraints |
| T7 | Agentic review; ≥3 accepted, 1 corrected, 1 rejected with reasons | Done | `docs/05_ai_review.md` |
| T8 | InfinityFree account, upload via File Manager, HTTPS | Done | https://ramazan.page.gd |
| T8 | Test every language, path, asset, mobile layout on the live URL | Done | live checks, `docs/evidence/screenshots/` |
| T8 | Tag or archive release; URL, final commit, launch date, screenshots, hosting limitations | Done | tag v1.0, `docs/06_deployment.md`, `submission/04_Demo.txt` |
| T8 | 400–600 word reflection | Done | `docs/07_reflection.md` (564 words, written by me) |

## Submission files

| File | Status |
|---|---|
| 01_Report.pdf | Done, `submission/` |
| 02_Source.txt | Done: public repository link |
| 03_AI_Evidence.pdf | Done, `submission/` |
| 04_Demo.txt | Done, `submission/` |
| 05_presentation.pptx | Done, `submission/` |
| submission.json, tag v1.0 | Done |
