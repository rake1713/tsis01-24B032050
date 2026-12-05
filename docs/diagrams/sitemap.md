# Sitemap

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
