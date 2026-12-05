# Content, privacy and ethics (T2)

## Content inventory (kk, ru, en)

Every text block exists in three languages (KK / RU / EN) in `site-src/content/kk.json`, `ru.json`, `en.json`. Keys are the same in all three files, the build script stops if a key is missing in one language.

| Page | Content item | KK | RU | EN | Source / owner |
|---|---|---|---|---|---|
| All | Navigation labels, language selector, footer, page titles, meta descriptions | yes | yes | yes | written by me |
| Home | Name, short introduction, current status (3rd year KBTU, developer at Novaro) | yes | yes | yes | my own facts |
| Home | Portrait photo `avatar.jpg` | alt | alt | alt | my own photo, I am the only person in it |
| Education | KBTU, Information Systems, 2024–2028 | yes | yes | yes | my own facts |
| Education | School: No. 62 named after N. Torekulov, Shymkent, graduated 2024 | yes | yes | yes | my own facts |
| Education | 13 completed subjects with short descriptions | yes | yes | yes | KBTU curriculum, descriptions written by me |
| Projects | 6 projects: name, short description, technologies | yes | yes | yes | my own work |
| Projects | Link to public GitHub profile and public repo rake-diary | - | - | - | github.com/rake1713 (my account) |
| Activities | Hobbies, achievements, extracurricular | yes | yes | yes | my own facts |
| Plans | Study and career plans | yes | yes | yes | my own plans |
| Contact | Telegram and GitHub links, privacy statement | yes | yes | yes | my own accounts |
| All | Icons (inline SVG) | - | - | - | drawn by hand in code, no external icon set |
| All | Font Inter | - | - | - | self-hosted copy, SIL Open Font License 1.1 |

No certificates, diplomas or third-party photographs are used.

## Public / private / omitted

| Detail | Class | Reason |
|---|---|---|
| Full name | public | needed for a personal website |
| University, major, years of study | public | required content |
| School number and city | public | required content, it is a public institution |
| Completed subjects | public | required content, without grades |
| Grades, GPA, transcript | omitted | forbidden by the brief |
| Student ID | omitted | private identifier |
| Phone number | omitted | forbidden by the brief |
| Home address, date of birth | omitted | private |
| Personal email | omitted | spam risk, Telegram is enough |
| Telegram username | public | chosen contact method |
| GitHub profile | public | professional link |
| Employer (Novaro) | public | true, no client names or internal details |
| Client names of freelance and work projects | omitted | not my information to publish |
| Private project links (admin panels, servers, demo URLs) | omitted | security risk |
| Photo | public | my own photo, only me in the picture |

Note on the student ID: it is not on the website. Because the course submission guide requires it, it appears only in the public repository name (`tsis01-24B032050`), `submission.json` and the submission files.

## Permissions

No information or photos of other people are published on the site, so no permission was needed. The only photo is my own and only I am in it. The friend who tested the site (TC-23) is not named and the screenshots show only my site.


## Risk assessment: oversharing, copyright, false claims, bias, account security

| Risk | Example | Measure |
|---|---|---|
| Oversharing | phone, address, ID visible on the site or in old commits | content classification above, grep of the repository for phone/email/ID before each release |
| Copyright | copied photos, icons, templates or text | only my own photo, hand-made SVG icons, OFL font, own layout; licenses listed in README |
| False claims | AI writes "winner of hackathon" or adds skills I do not have | every sentence checked against my real data; achievements section says honestly that there are no awards yet |
| Bias in generated text | AI makes text too boastful or adds stereotypes | plain neutral wording, no adjectives like "passionate expert", I rewrite such phrases |
| Translation errors | wrong Kazakh words from machine translation | I review Kazakh and Russian myself, a native speaker check is still open (TC-22) |
| Account security | stolen InfinityFree, GitHub or Telegram account | 2FA on GitHub, strong unique password for InfinityFree, FTP password never in git or in the report |
| Scraping of contacts | bots collect contact links | only Telegram username is published, no email or phone |

## Contact method

Contact page shows Telegram (@thenanmenmay) and GitHub (rake1713). No contact form, so the site stores no visitor data and needs no database. This is also written in the privacy statement on the site.
