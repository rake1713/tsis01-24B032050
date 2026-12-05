# Deployment and launch (T8)

## Hosting platforms (all must use HTTPS)

| Platform | Used for | HTTPS |
| --- | --- | --- |
| InfinityFree (free plan, free subdomain `ramazan.page.gd`) | hosting of the website (Apache, `htdocs`) | yes: free certificate, `http://` answers 301 to `https://` (`.htaccess`) |
| GitHub (`github.com/rake1713/tsis01-24B032050`) | public source repository | yes |

No other hosting platform, CDN or external asset is used: fonts, scripts, styles and images are loaded from the site itself.

## Public URL

https://ramazan.page.gd (root page sends the visitor to `/kk/`, `/ru/` or `/en/`)

## Release tag

`v1.0` on the final commit. The full 40-character SHA is `git rev-parse v1.0`; it is the commit given in the submission form. Upload process: `SITE_URL=https://ramazan.page.gd python3 build.py --release` writes the site into `src/`, the contents of `src/` are zipped and uploaded with "Upload & Unzip" in the InfinityFree File Manager into `ramazan.page.gd/htdocs` (no FTP password is stored anywhere).

## Launch date

First launch: 29.11.2026 late evening (deploy commit 30.11.2026 00:29). Final release (v1.0): 06.12.2026. Between them: redesign, logo, removal of one project, hover layer, fixes after the emulator walk-through, submission-guide markers.

## Screenshots

`docs/evidence/screenshots/`: every page on the live site in desktop size (`live_desktop_*`, 18 pages), phone size (`live_mobile_*`), dark theme (`live_dark_*`), the 404 page, the open mobile menu, Firefox and WebKit/iPhone runs, and the friend's phone screenshots (`user_test/`). Lighthouse reports: `docs/evidence/lighthouse/*.report.html`.

## Checks on hosted site

| Check | Result |
| --- | --- |
| Every file on the server equals the release build (SHA-256 of all HTML/CSS/JS/SVG/ICO files) | 27 of 27 equal after the last upload (06.12.2026) |
| `http://ramazan.page.gd/ru/` | 301 → `https://ramazan.page.gd/ru/` |
| Unknown URL `https://ramazan.page.gd/ru/a/b/c` | 404 with the custom page and working CSS (TC-20) |
| Security headers | CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy present |
| All 18 pages in kk/ru/en, desktop and mobile | open without JS errors, correct `lang`, no horizontal scroll, Kazakh letters in Inter (TC-21) |
| Other browsers | Firefox and WebKit (desktop and iPhone emulation) on the live site: no problems (TC-17, TC-18) |
| Real phone | friend's iPhone 11 (TC-23) |
| Lighthouse 12.2.1 on the live Home pages | mobile 97–99 / 100 / 100 / 100, desktop 100 / 100 / 100 / 100 (Performance / Accessibility / Best Practices / SEO) |

## Hosting limitations

- InfinityFree shows a JavaScript check on the first visit and sets its own cookie `__test` for 6 hours; with JavaScript disabled a first-time visitor sees the host's check page (the site itself works without JS). Automated tools without JS (curl, link checkers) get the check page.
- The free host is sometimes slow on the first request after an upload (first Lighthouse mobile run 74–82, next runs 97–99); once it refused connections for about a minute.
- Only a free subdomain, no own domain.
- HSTS is not enabled, because the certificate is managed by the host (review R-12).
- The 404 page is one static page: Kazakh first, Russian and English below (review R-14).
