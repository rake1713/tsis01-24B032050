My evaluation of exchange 1 (plan review)

Accepted and applied to docs: G1 (NFR-09 browsers), G2 (AC-12 unique titles, aria-hidden icons), G3 (HTTPS redirect in NFR-05, .htaccess in sitemap), G4 (live check in NFR-08), G5 (forms N/A in scope), G6 (tag + zip in backlog), G7 (FR-10 content of privacy statement), P3 (privacy and accessibility moved to Must), P4 (root-absolute paths in 404), P5 (FR-06, language mapping, NFR-06 local Lighthouse, NFR-03 dark mode), P6 (rake-diary link in inventory), P7 (noopener noreferrer everywhere).

Partly correct: P1. The contradiction in the documents was real (Google Fonts vs self-hosted), but the font files were already downloaded with the cyrillic-ext subset, so Kazakh letters would not fall back. I fixed only the documents. Verified: ә (U+04D9), ғ (U+0493), қ (U+049B), ң (U+04A3), ө (U+04E9), ү (U+04AF), һ (U+04BB) are inside U+0460-052F of inter-cyrillic-ext.woff2; і (U+0456) and ұ (U+04B1) are in the cyrillic subset.

Need to check later: P2 (InfinityFree anti-bot JS check). The agent said itself it is not sure. I will check it on the real subdomain; for now added it as decision D-04.
