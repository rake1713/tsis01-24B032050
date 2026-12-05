# Design (T3)

## Sitemap and wireframes

Sources also in `docs/diagrams/sitemap.md` and `docs/diagrams/wireframes.md`.

Sitemap:

```
/  (index.html: picks language from saved choice or browser, links to all 3)
├── kk/  ru/  en/          same 6 pages in each language
│   ├── index.html         Home: photo, introduction, short facts, links to sections
│   ├── education.html     KBTU, major, school, completed subjects
│   ├── projects.html      project cards
│   ├── activities.html    hobbies, achievements, extracurricular
│   ├── plans.html         study and career plans (timeline)
│   └── contact.html       Telegram, GitHub, privacy statement
├── 404.html               error page with links to Home in 3 languages (root-absolute /assets/ paths)
├── .htaccess              HTTPS redirect, ErrorDocument 404 /404.html, headers
└── assets/                style.css, lang.js, menu.js, reveal.js, avatar.jpg, fonts
```

Every page is reachable from the header menu, so any page is 1 click from any other page (NFR-02).

Low-fidelity wireframes (first plan; the final look is the "Kinetic" redesign, decision D-05, but the page structure stayed the same):

Desktop (≥ 1100 px; from 900 px the hero is two columns but the menu stays behind the button)

```
+--------------------------------------------------------------------+
| R. Tanirbergen    Home Education Projects Activities Plans Contact |
|                                                  [ҚАЗ][РУС][ENG]   |
+--------------------------------------------------------------------+
|  +---------+   Ramazan Tanirbergen                                 |
|  |  photo  |   3rd year student, Information Systems, KBTU         |
|  |         |   Short introduction (2-3 sentences)                  |
|  +---------+   [Projects ->]  [Contact ->]                         |
|--------------------------------------------------------------------|
|  [ Education card ]  [ Projects card ]  [ Plans card ]             |
+--------------------------------------------------------------------+
| footer: (c) 2026 · Privacy statement · built with HTML/CSS/JS      |
+--------------------------------------------------------------------+
```

Mobile (360 px)

```
+------------------------+
| R. Tanirbergen    [≡]  |
| [ҚАЗ][РУС][ENG]        |
+------------------------+
|       +-------+        |
|       | photo |        |
|       +-------+        |
| Ramazan Tanirbergen    |
| 3rd year, IS, KBTU     |
| introduction text      |
| [Projects ->]          |
| [Contact ->]           |
|------------------------|
| [ Education card ]     |
| [ Projects card ]      |
| [ Plans card ]         |
+------------------------+
| footer                 |
+------------------------+
```

When [≡] is pressed the menu opens as a vertical list under the header (button has aria-expanded).

Inner pages use the same header and footer. Projects: grid of cards (3 columns desktop, 1 column mobile). Education: two blocks (university, school) and a list of subjects. Plans: vertical timeline.

## UML diagrams

- `diagrams/use_case.mmd`: use-case diagram (actors Visitor, Teacher, Recruiter, Owner)
- `diagrams/sequence_language.mmd`: sequence diagram of opening the site and switching language
- `diagrams/components.mmd`: component diagram of source files, build script and deployed release

## Architecture and page structure

The site is static. There is no server code and no database, because the site does not collect data (no form, no login).

Source and release are separate:

- `site-src/content/{kk,ru,en}.json`: all texts, one file per language with the same keys
- `site-src/templates/*.html`: page layout with `{{key}}` placeholders, plus `partials/header.html` and `partials/footer.html`
- `site-src/assets/`: CSS, four small JS files (`menu.js` mobile menu, `reveal.js` fade-in on scroll, `lang.js` language memory, `motion.js` decorative motion), photo, font files
- `build.py`: Python script (standard library only). For each language and each page it fills the template, sets `<html lang>`, `<title>`, meta description and `hreflang` links, then writes `src/<lang>/<page>.html`. The script stops with an error if a key is missing in any language or a `{{key}}` remains unfilled.
- `src/`: the release that is uploaded to InfinityFree `htdocs` (zip through the File Manager "Upload & Unzip"; FTP also possible)

## Navigation

The same header partial is on every page. The current page link gets `aria-current="page"`. On mobile the menu is hidden behind a button (`menu.js`), and without JS the menu stays visible. Cards and list items fade in when scrolled into view (`reveal.js`); without JS or with `prefers-reduced-motion: reduce` they are shown at once.

## Language switching

Each page has links to the same page in the other two languages (for example `/ru/projects.html` → `/kk/projects.html`). `lang.js` only remembers the choice in localStorage, and on the root `/` it redirects to the saved language or to the browser language (mapping: navigator.language ru* → /ru/, en* → /en/, anything else → /kk/). Switching works even if JS is disabled, because the switch is a normal link.

## Storage

No server storage. In the browser only one localStorage key `lang` is stored. No cookies of my own, no analytics. (InfinityFree sets its own anti-bot cookie `__test` for 6 hours after a JavaScript check; verified on the live site 2026-11-29 and written in the privacy statement.)

Styling: one hand-written `style.css` with CSS variables, mobile-first media queries, no CSS framework. Light and dark theme follow the system setting (`prefers-color-scheme`).

## Design decisions and trade-offs

D-01. Separate static pages per language, generated by a build script, instead of switching text with JavaScript on one page.
- Plus: correct `lang`, title and meta description for every language without JS; each language has its own URL that can be shared; works with JS disabled; search engines see all languages.
- Minus: 18 HTML files instead of 6; needs a build step before upload. Mitigation: build is one command, content stays in one place (JSON), so there is no copy-paste of layout.

D-02. Plain HTML/CSS/JS without a framework (no React, no Tailwind).
- Plus: very small pages (fast on InfinityFree, which has limited resources), nothing to install on the hosting, easy to read and explain every line.
- Minus: no ready components, more CSS to write by hand, no utility classes. Acceptable for 6 simple pages.

D-03. Contact through Telegram and GitHub links instead of a contact form.
- Plus: no visitor data stored, no PHP, no database, no spam and injection risks, privacy statement is simple.
- Minus: a visitor needs a Telegram account to write to me. Acceptable for a student portfolio.

D-05. Redesign on 05.12.2026: "Kinetic" style chosen from three drafts (`design-drafts/a-hud.html`, `b-aurora.html`, `c-kinetic.html`; I picked C).
- Look: warm paper, black ink, one orange accent, very large type, sections as a numbered index list, dark theme from the system setting.
- Motion (`motion.js`, one requestAnimationFrame loop, only transform/opacity): smooth wheel scrolling, reading progress line, running line whose speed and slant follow the scroll velocity, rotating text ring around the photo, cursor follower and magnetic buttons for a mouse, cross-page view transitions in CSS.
- Hover layer (05.12.2026, mouse only): letters of links and buttons roll up, the cursor turns into a ring over links and an orange disc with an arrow over the home index, buttons fill from the entry point, the home index fills from the entry side, project and contact cards tilt in 3D with a light under the mouse. Links keep their exact accessible name (aria-label, because Chrome would read split letters with spaces). The marquee separator is now a plain orange dot.
- Plus: the site feels modern and smooth, still no library and no CDN (CSP stays `script-src 'self'`).
- Minus: more code to test; smooth wheel scrolling changes the native feel. Mitigation: everything is off with prefers-reduced-motion, on touch screens, without JS; the HTML structure and all tests stayed the same, Lighthouse 97–100.

D-06. Logo: "RT" ligature (R and T share the top bar) in an orange circle, chosen from three drafts in `design-drafts/logo/` (A "rt.", B ligature, C ring seal). Letters are built as paths from Inter (`design-drafts/logo/gen.py`), so the logo does not depend on a font. Used inline in the header (aria-hidden, the brand text is the name), on the root page, as the SVG icon and in favicon.ico.

D-04. Automated checks run on local src/, live checks in a real browser.
- Reason: InfinityFree free plan can add a JS/cookie anti-bot check in front of the site, so curl, link checkers and non-JS clients may get a check page instead of the site.
- Minus: live checks are manual. The limitation is written in 04_Demo.txt and in the privacy statement (host cookie).

## Reused components

| Component | Where | License |
|---|---|---|
| Inter font (self-hosted woff2, subsets latin + cyrillic + cyrillic-ext, the last one has Kazakh letters) | assets/fonts | SIL Open Font License 1.1 |
| Mermaid (only for drawing diagrams in the report, not on the site) | docs | MIT |

All other code (HTML templates, CSS, JS, build script) is written for this project.
