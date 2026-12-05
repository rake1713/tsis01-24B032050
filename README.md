# TSIS #01 personal website

## Student

Ramazan Tanirbergen, 24B032050, group Thu, 14 - 17. Course: AI-Driven Software Engineering. AI tool: Claude Code.

## Links

- Website: https://ramazan.page.gd (Kazakh `/kk/`, Russian `/ru/`, English `/en/`)
- Repository: https://github.com/rake1713/tsis01-24B032050
- Release: tag `v1.0`

## Scope

Static personal website: 6 pages (Home, Education, Projects, Activities, Plans, Contact) in Kazakh, Russian and English, a root language chooser and a 404 page. The language switch keeps the same page. Contact only through public profiles (Telegram, GitHub), privacy statement on the Contact page. No login, no forms, no database, no analytics, no external CDNs. Hosted on InfinityFree (free subdomain) over HTTPS.

## How to run

```bash
python3 build.py                                        # build site-src/ into src/
python3 -m http.server 8000 -d src                      # preview at http://localhost:8000
REQUIRE_BROWSER=1 python3 -m unittest discover -s tests -v   # 36 tests (needs: pip install playwright, Google Chrome)
SITE_URL=https://ramazan.page.gd python3 build.py --release  # release build with absolute canonical/hreflang URLs
```

Deployment: zip the contents of `src/` and upload with "Upload & Unzip" in the InfinityFree File Manager into `htdocs` (details: `docs/06_deployment.md`). Python 3 standard library only; Playwright is used only for tests.

## Repository map

```
src/                       built website, exactly the files uploaded to htdocs
site-src/content/          all visible texts: kk.json, ru.json, en.json (same keys)
site-src/templates/        page templates with {{key}} placeholders, partials/
site-src/assets/           style.css, lang.js, menu.js, reveal.js, motion.js, img/, fonts/
build.py                   build script (stdlib only); stops on missing keys or placeholders
tests/                     test_build.py (build output, guards, guide markers), test_browser.py (Playwright)
docs/                      01..08 documents, requirements.csv, tests.csv, diagrams/, evidence/
ai/                        exchange-01..06: exact prompts and complete AI responses
submission/                files for the submission form
submission.json            machine-readable submission data
LICENSES.md                sources and licenses
```

> This repository is public. Never commit passwords, tokens, test logins or private data.
> Every hosting platform and public URL used in this project must work over HTTPS.
