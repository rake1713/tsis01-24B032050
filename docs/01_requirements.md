# T1. Requirements baseline and Agile plan

Project: personal website of Ramazan Tanirbergen (KBTU student)
Status: final (v1.0)

## Target audience

- Teachers and classmates at KBTU who check the TSIS work
- Possible employers and internship recruiters (Python / backend roles)
- Friends and family who read Kazakh or Russian

## User goals

- Quickly understand who I am, what I study and what I can do
- Read the site in Kazakh, Russian or English and switch language at any moment
- See real projects and skills with honest descriptions
- Contact me without seeing my phone number or address

## Scope

In scope: static multi-page website (Home, Education, Projects, Activities, Plans, Contact), three languages (KK/RU/EN), responsive layout, contact method, privacy statement, deployment to InfinityFree free subdomain with HTTPS.

Out of scope (exclusions): login and private area, forms (so validation messages and form tests are N/A, marked in the traceability table), blog/CMS, comments, analytics trackers, paid hosting or domain, publishing grades, documents, phone number, home address.

## Constraints

- Hosting: InfinityFree free plan (static files + PHP/MySQL, no paid features, limited resources)
- AI coding assistant: Claude Code; every generated line is reviewed by me
- Deadline: 06.12.2026 23:59
- Individual work, all content must be truthful

## Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-01 | AI generates fake achievements or wrong facts | Check every sentence against my real data before commit |
| R-02 | Bad machine translation in Kazakh | Review Kazakh text myself, test with a native speaker |
| R-03 | Oversharing personal data | Content classification (T2), no phone/address/grades |
| R-04 | InfinityFree delays (SSL, DNS) | Create subdomain early, deploy prototype at Checkpoint #03 |
| R-05 | AI usage limits run out | Write detailed prompts with full context, fix small things manually |
| R-06 | Site looks similar to another student's site | Own design, own content, original layout |

## Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | The site has a Home page with a short introduction and a visible language selector |
| FR-02 | The visitor can switch between Kazakh, Russian and English on every page, and stays on the same page after switching |
| FR-03 | The chosen language is remembered when the visitor moves to another page |
| FR-04 | The Education page shows KBTU, my major and my previous high school |
| FR-05 | The Education page lists completed subjects with short accurate descriptions |
| FR-06 | The Projects page shows projects with description and technologies; links only to public repositories listed in docs/facts.md |
| FR-07 | The Activities page shows hobbies, achievements and extracurricular activities |
| FR-08 | The Plans page shows future study and career plans |
| FR-09 | The Contact page gives Telegram and GitHub links as contact methods, without email, phone number or address |
| FR-10 | Privacy statement (contact.html#privacy, linked from every footer) says: no forms, no analytics, one localStorage key `lang`, possible host security cookie |
| FR-11 | Main navigation is available on every page and shows the current page |
| FR-12 | A missing page shows a custom 404 page with a link back home |

## Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Responsiveness | Layout works without horizontal scroll from 360 px to 1920 px width |
| NFR-02 | Usability | Any page is reachable from Home in at most 2 clicks; language selector is visible without scrolling |
| NFR-03 | Accessibility | Semantic HTML, alt text on all images, keyboard navigation with visible focus, contrast at least WCAG AA in light and dark themes, animations respect prefers-reduced-motion; Lighthouse Accessibility at least 90 |
| NFR-04 | Privacy | No phone, home address, grades, ID documents or private identifiers are published |
| NFR-05 | Security | All HTTP requests redirect (301) to HTTPS via .htaccess; certificate valid on launch date; no secrets in the repository; external links use rel="noopener noreferrer" |
| NFR-06 | Performance | Lighthouse mobile Performance at least 85 measured on local dist/ (live score recorded, may be lower because of the host); page weight under 1.5 MB |
| NFR-07 | Maintainability | Texts for all three languages are kept separately from HTML layout; README and AGENTS.md describe structure and conventions |
| NFR-08 | Internationalization | UTF-8 everywhere, correct lang attribute and translated title/description for each language; Kazakh letters (ә ғ қ ң ө ұ ү һ і) display correctly; verified on the deployed URL in all three languages |
| NFR-09 | Compatibility | Site works in latest Chrome, Firefox, Safari (macOS/iOS) and Chrome on Android; checked manually |

## User stories and acceptance criteria

US-01. As a visitor, I want to choose my language so that I can read the site comfortably.
- AC-01. Given I am on any page, When I click "ҚАЗ", "РУС" or "ENG", Then all visible text, page title and lang attribute change to that language.
- AC-02. Given I chose Russian, When I open another page, Then it opens in Russian.

US-02. As a teacher, I want to see my student's education so that I can check the required content.
- AC-03. Given I open Education, When the page loads, Then I see KBTU, the major, the previous high school and a list of completed subjects with descriptions.

US-03. As a recruiter, I want to see projects and skills so that I can judge the candidate's level.
- AC-04. Given I open Projects, When the page loads, Then each project shows name, short description and technologies.
- AC-05. Given a project has a public link, When I click it, Then it opens in a new tab with rel="noopener".

US-04. As a mobile visitor, I want a readable layout so that I can use the site on my phone.
- AC-06. Given screen width 360 px, When I open any page, Then there is no horizontal scroll and the menu opens with a button.

US-05. As a visitor, I want to contact the owner so that I can ask a question or offer an internship.
- AC-07. Given I open Contact, When the page loads, Then I see a contact method and professional links, and no phone number or address.

US-06. As a keyboard or screen reader user, I want accessible navigation so that I can use the site without a mouse.
- AC-08. Given I use only the Tab key, When I move through the page, Then every link and button gets visible focus in logical order.
- AC-09. Given a screen reader, When it reads images, Then every meaningful image has alt text in the current language.

US-07. As a visitor, I want to know how my data is treated so that I can trust the site.
- AC-10. Given I open any page, When I scroll to the footer, Then I see a link to the privacy statement.

US-08. As a visitor who typed a wrong address, I want a helpful error page so that I do not get lost.
- AC-11. Given I open a non-existing URL, When the server answers, Then I see a 404 page with a link to Home.

US-09. As a visitor with many open tabs, I want clear page titles so that I can find the right tab.
- AC-12. Given any page in any language, When it loads, Then its `<title>` is unique and has the form "<Page> – <name>" in that language, and decorative SVG icons have aria-hidden="true".

## Prioritized backlog

| Priority | Item | Links | Iteration |
|---|---|---|---|
| Must | Page structure and navigation (6 pages) | FR-01, FR-11, US-02..US-05 | 1 |
| Must | Three-language switching with memory | FR-02, FR-03, NFR-08, US-01 | 1 |
| Must | Real content for all sections | FR-04..FR-10 | 1 |
| Must | Responsive layout and mobile menu | NFR-01, US-04 | 1 |
| Must | Deploy prototype to InfinityFree (HTTPS) | NFR-05 | 1 |
| Must | Privacy statement, alt texts, unique titles, keyboard focus | FR-10, NFR-03, AC-08..AC-10, AC-12 | 1 |
| Should | Accessibility fixes after audit | NFR-03, US-06 | 2 |
| Must | Release tag v1.0 and zip archive of source | T8 | 2 |
| Should | Kazakh translation review by native speaker | NFR-08 | 2 |
| Should | 404 page | FR-12, US-08 | 2 |
| Should | Performance optimization (images, fonts) | NFR-06 | 2 |
| Could | Animations on scroll | - | 2 |
| Could | Fourth language | - | not planned |

## Iterations

Iteration 1 (prototype): requirements, design, first AI-generated version, real content, first deploy.
Iteration 2 (quality): tests, agentic review, accessibility and translation fixes, final launch.

## Checkpoint log

The teacher did not hold separate checkpoint reviews for this TSIS and gave no feedback before submission, so there is no teacher feedback to record. Instead, at the end of every step I checked my work against the brief myself (full list: `docs/05_brief_checklist.md`). What changed after each self-check:

| Step | Date | What I checked | What changed after it |
|---|---|---|---|
| Requirements | 29.11.2026 | T1 list: audience, scope, ≥8 FR, ≥6 NFR, ≥6 user stories with Given/When/Then, backlog, iterations | AI plan review (exchange 1): added NFR-09, AC-12, HTTPS redirect, privacy statement content, decision D-04 |
| Design | 29.11.2026 | T3 list: sitemap, wireframes, 2 diagrams in Mermaid, ≥2 decisions with trade-offs | Added storage approach and licence list (Inter OFL, own photo) |
| Prototype | 29.11.2026 | Required website content list, privacy rules (no phone, address, grades, documents) | Fixed photo crop, city wording, Russian word for "Activities", subject names |
| Quality | 29.11.2026 | T6 list: ≥12 tests, traceability, security; T7 agentic review | Fixed DEF-01 (print), applied review findings F2, F5–F14, rejected/corrected the rest with reasons |
| Launch | 30.11.2026 | T8 list: InfinityFree, HTTPS, every language and page on the live URL | Added favicon, exact text about the host cookie, removed the note about AI on the Plans page |
| Polish | 05.12.2026 | "Animations are encouraged"; my own opinion of the first design | Redesign from 3 drafts (variant C), logo from 3 drafts, removed the KBTU student bot project, new hover animations; all tests and live checks re-run |
