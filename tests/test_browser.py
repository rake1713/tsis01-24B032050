"""Browser tests for the built site (Playwright, real Chrome).

Run: python3 -m unittest discover -s tests -v

The module builds src/, starts `python3 -m http.server` on a free port and a
second small server that mimics the .htaccess `ErrorDocument 404 /404.html`
rule, runs the tests in Chrome (channel="chrome") and stops everything at the
end. Test IDs (TC-xx) match docs/04_testing.md.
"""
import functools
import http.server
import socket
import subprocess
import sys
import os
import threading
import time
import unittest
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlsplit

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "src"
LANGS = ["kk", "ru", "en"]
PAGES = ["index", "education", "projects", "activities", "plans", "contact"]
WIDTHS = [360, 375, 768, 1280, 1920]  # 375: submission guide
KAZAKH_LETTERS = "әғқңөұүһі"

STATE = {}


def page_path(lang, page):
    return f"/{lang}/" if page == "index" else f"/{lang}/{page}.html"


def all_language_pages():
    return [(lang, page) for lang in LANGS for page in PAGES]


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for(url, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=1) as resp:
                resp.read()
            return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError(f"server did not start: {url}")


class ErrorDocumentHandler(http.server.SimpleHTTPRequestHandler):
    """Static handler that answers missing files with src/404.html and status 404,
    like Apache with `ErrorDocument 404 /404.html` (the URL in the address bar stays)."""

    def send_error(self, code, message=None, explain=None):
        if code == 404:
            body = (DIST / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
            return
        super().send_error(code, message, explain)

    def log_message(self, *args):
        pass


def setUpModule():
    if sync_playwright is None:
        # review F6: before a release run with REQUIRE_BROWSER=1 so this cannot be skipped silently
        if os.environ.get("REQUIRE_BROWSER") == "1":
            raise RuntimeError("REQUIRE_BROWSER=1 but playwright is not installed")
        raise unittest.SkipTest("playwright is not installed")
    result = subprocess.run([sys.executable, str(ROOT / "build.py")], capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError("build failed:\n" + result.stderr)

    port = free_port()
    STATE["server"] = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "-d", str(DIST)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    STATE["base"] = f"http://127.0.0.1:{port}"
    wait_for(STATE["base"] + "/kk/")

    handler = functools.partial(ErrorDocumentHandler, directory=str(DIST))
    err = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=err.serve_forever, daemon=True).start()
    STATE["err_server"] = err
    STATE["err_base"] = f"http://127.0.0.1:{err.server_address[1]}"

    STATE["pw"] = sync_playwright().start()
    STATE["browser"] = STATE["pw"].chromium.launch(channel="chrome", headless=True)


def tearDownModule():
    for key, stop in (("browser", lambda b: b.close()), ("pw", lambda p: p.stop()),
                      ("err_server", lambda s: (s.shutdown(), s.server_close()))):
        if key in STATE:
            try:
                stop(STATE[key])
            except Exception:
                pass
    server = STATE.get("server")
    if server:
        server.terminate()
        server.wait(timeout=5)


class BrowserCase(unittest.TestCase):
    def setUp(self):
        self.base = STATE["base"]
        self.contexts = []

    def tearDown(self):
        for ctx in self.contexts:
            ctx.close()

    def new_page(self, **kwargs):
        kwargs.setdefault("viewport", {"width": 1280, "height": 800})
        ctx = STATE["browser"].new_context(**kwargs)
        self.contexts.append(ctx)
        return ctx.new_page()

    def url(self, path):
        return self.base + path


# --------------------------------------------------------------- TC-01 navigation

class NavigationTest(BrowserCase):
    def test_tc01_nav_links_return_200_and_aria_current(self):
        page = self.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        checked = {}
        for lang, name in all_language_pages():
            with self.subTest(page=f"{lang}/{name}"):
                resp = page.goto(self.url(page_path(lang, name)))
                self.assertEqual(resp.status, 200)
                links = page.eval_on_selector_all(
                    "#site-nav a", "els => els.map(a => [a.getAttribute('href'), a.getAttribute('aria-current')])")
                self.assertEqual([h for h, _ in links], [page_path(lang, p) for p in PAGES])
                current = [h for h, c in links if c == "page"]
                self.assertEqual(current, [page_path(lang, name)], "aria-current on wrong item")
                for href, _ in links:
                    if href not in checked:
                        checked[href] = page.request.get(self.url(href)).status
                    self.assertEqual(checked[href], 200, href)
        self.assertEqual(errors, [], "JavaScript errors on pages")


# --------------------------------------------------------------- TC-02..TC-04 language

class LanguageTest(BrowserCase):
    def test_tc02_language_links_keep_page_and_change_texts(self):
        page = self.new_page()
        for lang, name in all_language_pages():
            with self.subTest(page=f"{lang}/{name}"):
                page.goto(self.url(page_path(lang, name)))
                hrefs = page.eval_on_selector_all(
                    ".lang-switch a", "els => els.map(a => [a.dataset.lang, a.getAttribute('href'), a.getAttribute('aria-current')])")
                self.assertEqual([(l, h) for l, h, _ in hrefs], [(o, page_path(o, name)) for o in LANGS])
                self.assertEqual([l for l, _, c in hrefs if c == "true"], [lang])
                before = (page.title(), page.inner_text("h1"))
                self.assertIn(" – ", before[0], "title must be '<Page> – <name>' (AC-12)")
                for other in LANGS:
                    if other == lang:
                        continue
                    page.goto(self.url(page_path(lang, name)))
                    page.click(f'.lang-switch a[data-lang="{other}"]')
                    page.wait_for_url(self.url(page_path(other, name)))
                    self.assertEqual(page.get_attribute("html", "lang"), other)
                    self.assertNotEqual(page.title(), before[0])
                    self.assertNotEqual(page.inner_text("h1"), before[1])
                    self.assertEqual(page.evaluate("localStorage.getItem('lang')"), other)

    def test_tc03_root_redirects_to_saved_language(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                page = self.new_page(locale="de-DE")
                start = "en" if lang != "en" else "ru"
                page.goto(self.url(page_path(start, "projects")))
                page.click(f'.lang-switch a[data-lang="{lang}"]')
                page.wait_for_url(self.url(page_path(lang, "projects")))
                page.goto(self.url("/"))
                page.wait_for_url(self.url(f"/{lang}/"))
                self.assertEqual(page.get_attribute("html", "lang"), lang)
                self.assertEqual(page.evaluate("localStorage.getItem('lang')"), lang)
                # FR-03: the next page opened from the menu stays in the chosen language
                page.click(f'#site-nav a[href="{page_path(lang, "contact")}"]')
                page.wait_for_url(self.url(page_path(lang, "contact")))

    def test_tc04_root_redirect_by_browser_language(self):
        for locale, lang in (("ru-RU", "ru"), ("en-US", "en"), ("de-DE", "kk"), ("kk-KZ", "kk")):
            with self.subTest(locale=locale):
                page = self.new_page(locale=locale)
                page.goto(self.url("/"))
                page.wait_for_url(self.url(f"/{lang}/"))
                self.assertEqual(page.get_attribute("html", "lang"), lang)

    def test_tc04b_root_page_without_js_links_all_languages(self):
        page = self.new_page(java_script_enabled=False)
        resp = page.goto(self.url("/"))
        self.assertEqual(resp.status, 200)
        hrefs = page.eval_on_selector_all(".root-langs a", "els => els.map(a => a.getAttribute('href'))")
        self.assertEqual(hrefs, ["/kk/", "/ru/", "/en/"])


# --------------------------------------------------------------- TC-05..TC-07 responsive

class ResponsiveTest(BrowserCase):
    SCROLL_JS = "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"

    def test_tc05_no_horizontal_scroll(self):
        paths = [page_path(l, p) for l, p in all_language_pages()]
        for width in WIDTHS:
            page = self.new_page(viewport={"width": width, "height": 800})
            for path in paths:
                with self.subTest(width=width, page=path):
                    page.goto(self.url(path))
                    page.evaluate("document.fonts.ready")
                    scroll, client = page.evaluate(self.SCROLL_JS)
                    self.assertLessEqual(scroll, client, f"horizontal scroll {scroll}>{client}")
            with self.subTest(width=width, page="404"):
                page.goto(STATE["err_base"] + "/ru/a/b/c")
                scroll, client = page.evaluate(self.SCROLL_JS)
                self.assertLessEqual(scroll, client)

    def test_tc06_mobile_menu_button(self):
        page = self.new_page(viewport={"width": 360, "height": 740})
        for lang, name in all_language_pages():
            with self.subTest(page=f"{lang}/{name}"):
                page.goto(self.url(page_path(lang, name)))
                button = page.locator(".menu-toggle")
                nav = page.locator("#site-nav")
                self.assertTrue(button.is_visible())
                # NFR-02: language selector visible without scrolling
                box = page.locator(".lang-switch").bounding_box()
                self.assertTrue(box and box["y"] + box["height"] <= 740, "language selector below the fold")
                self.assertEqual(button.get_attribute("aria-expanded"), "false")
                self.assertEqual(button.get_attribute("aria-controls"), "site-nav")
                self.assertFalse(nav.is_visible())
                button.click()
                self.assertEqual(button.get_attribute("aria-expanded"), "true")
                self.assertTrue(nav.is_visible())
                self.assertEqual(page.locator("#site-nav a:visible").count(), 6)
                button.click()
                self.assertEqual(button.get_attribute("aria-expanded"), "false")
                self.assertFalse(nav.is_visible())
                button.click()
                page.keyboard.press("Escape")
                self.assertEqual(button.get_attribute("aria-expanded"), "false")
                self.assertFalse(nav.is_visible())

    def test_tc06b_desktop_menu_visible_without_button(self):
        page = self.new_page(viewport={"width": 1280, "height": 800})
        page.goto(self.url("/en/"))
        self.assertFalse(page.locator(".menu-toggle").is_visible())
        self.assertEqual(page.locator("#site-nav a:visible").count(), 6)

    def test_tc07_menu_visible_without_javascript(self):
        for width in (360, 1280):
            page = self.new_page(viewport={"width": width, "height": 800}, java_script_enabled=False)
            for lang, name in all_language_pages():
                with self.subTest(width=width, page=f"{lang}/{name}"):
                    page.goto(self.url(page_path(lang, name)))
                    self.assertEqual(page.locator("#site-nav a:visible").count(), 6)
                    self.assertFalse(page.locator(".menu-toggle").is_visible())
                    self.assertEqual(page.locator(".lang-switch a:visible").count(), 3)
                    # content hidden by the fade-in must be visible without JS
                    hidden = page.evaluate(
                        "[...document.querySelectorAll('.reveal')].filter(e => getComputedStyle(e).opacity === '0').length")
                    self.assertEqual(hidden, 0)


# --------------------------------------------------------------- TC-08..TC-09 links

class LinksTest(BrowserCase):
    def html_files(self):
        return ["/" + p.relative_to(DIST).as_posix() for p in sorted(DIST.rglob("*.html"))]

    def test_tc08_internal_targets_exist(self):
        page = self.new_page(java_script_enabled=False)
        status = {}
        ids_cache = {}
        for path in self.html_files():
            with self.subTest(page=path):
                page.goto(self.url(path))
                refs = page.evaluate("""() => [
                    ...[...document.querySelectorAll('a[href], link[href]')].map(e => e.getAttribute('href')),
                    ...[...document.querySelectorAll('[src]')].map(e => e.getAttribute('src'))]""")
                for ref in refs:
                    absolute = urljoin(self.url(path), ref)
                    parts = urlsplit(absolute)
                    if parts.netloc != urlsplit(self.base).netloc:
                        continue
                    target = parts.path
                    if target not in status:
                        status[target] = page.request.get(self.base + target).status
                    self.assertEqual(status[target], 200, f"{ref} -> {target}")
                    if parts.fragment and target.endswith((".html", "/")):
                        if target not in ids_cache:
                            p2 = self.new_page(java_script_enabled=False)
                            p2.goto(self.base + target)
                            ids_cache[target] = set(p2.eval_on_selector_all("[id]", "els => els.map(e => e.id)"))
                        self.assertIn(parts.fragment, ids_cache[target], f"missing #{parts.fragment} in {target}")

    def test_tc09_external_links_new_tab_noopener(self):
        page = self.new_page(java_script_enabled=False)
        found = 0
        for path in self.html_files():
            page.goto(self.url(path))
            links = page.evaluate("""() => [...document.querySelectorAll('a[href]')]
                .filter(a => /^https?:/i.test(a.getAttribute('href')) && new URL(a.href).host !== location.host)
                .map(a => [a.getAttribute('href'), a.getAttribute('target'), a.getAttribute('rel')])""")
            for href, target, rel in links:
                found += 1
                with self.subTest(page=path, href=href):
                    self.assertTrue(href.startswith("https://"), "external link must use https")
                    self.assertEqual(target, "_blank")
                    self.assertEqual(sorted((rel or "").split()), ["noopener", "noreferrer"])
        self.assertGreater(found, 0, "no external links found (expected Telegram/GitHub)")


# --------------------------------------------------------------- TC-10..TC-12 accessibility

FOCUS_JS = """() => {
  const el = document.activeElement;
  if (!el || el === document.body) return null;
  const s = getComputedStyle(el);
  const r = el.getBoundingClientRect();
  return {tag: el.tagName, cls: el.className || '', text: (el.textContent || '').trim().slice(0, 40),
          outline: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0,
          shadow: s.boxShadow !== 'none', visible: r.width > 0 && r.height > 0,
          inView: r.bottom > 0 && r.top < innerHeight};
}"""


class AccessibilityTest(BrowserCase):
    def test_tc10_structure_h1_alt_lang(self):
        page = self.new_page()
        for lang, name in all_language_pages():
            with self.subTest(page=f"{lang}/{name}"):
                page.goto(self.url(page_path(lang, name)))
                self.assertEqual(page.locator("h1").count(), 1)
                self.assertEqual(page.get_attribute("html", "lang"), lang)
                alts = page.eval_on_selector_all("img", "els => els.map(e => e.getAttribute('alt'))")
                for alt in alts:
                    self.assertTrue(alt and alt.strip(), "img without alt text")
                self.assertEqual(page.locator("main#main").count(), 1)
                self.assertEqual(page.locator("body > header").count(), 1)
                self.assertEqual(page.locator("body > footer").count(), 1)
                self.assertEqual(page.locator("body > header nav#site-nav").count(), 1)
                svgs = page.eval_on_selector_all("svg", "els => els.filter(e => e.getAttribute('aria-hidden') !== 'true').length")
                self.assertEqual(svgs, 0, "decorative svg without aria-hidden (AC-12)")
                self.assertEqual(page.locator('footer a[href$="contact.html#privacy"]').count(), 1, "AC-10")

    def test_tc11_tab_reaches_skip_link_first_with_visible_focus(self):
        for width in (360, 1280):
            page = self.new_page(viewport={"width": width, "height": 800})
            for lang, name in all_language_pages():
                with self.subTest(width=width, page=f"{lang}/{name}"):
                    page.goto(self.url(page_path(lang, name)))
                    page.keyboard.press("Tab")
                    info = page.evaluate(FOCUS_JS)
                    self.assertIsNotNone(info)
                    self.assertIn("skip-link", info["cls"], f"first Tab stop is {info}")
                    self.assertTrue(info["outline"] or info["shadow"], "focus not visible")
                    self.assertTrue(info["inView"], "skip link not moved into view on focus")
                    page.keyboard.press("Enter")
                    self.assertTrue(page.url.endswith("#main"))

    def test_tc12_every_tab_stop_has_visible_focus(self):
        page = self.new_page(viewport={"width": 1280, "height": 800})
        for lang, name in all_language_pages():
            with self.subTest(page=f"{lang}/{name}"):
                page.goto(self.url(page_path(lang, name)))
                seen = 0
                for _ in range(80):
                    page.keyboard.press("Tab")
                    info = page.evaluate(FOCUS_JS)
                    if info is None:
                        break
                    if seen and "skip-link" in info["cls"]:
                        break  # wrapped around
                    seen += 1
                    self.assertTrue(info["visible"], f"focus on invisible element {info}")
                    self.assertTrue(info["outline"] or info["shadow"], f"no visible focus on {info}")
                self.assertGreater(seen, 8)


# --------------------------------------------------------------- TC-13 error page

class ErrorPageTest(BrowserCase):
    def test_tc13_unknown_url_shows_404_page_with_css(self):
        err = STATE["err_base"]
        for path in ("/no-such-page.html", "/ru/a/b/c", "/en/projects/x/y.html"):
            with self.subTest(path=path):
                page = self.new_page()
                css = []
                page.on("response", lambda r: css.append(r.status) if "style.css" in r.url else None)
                resp = page.goto(err + path)
                self.assertEqual(resp.status, 404)
                self.assertEqual(page.locator("h1").count(), 1)
                self.assertIn("404", page.inner_text(".big-code"))
                hrefs = page.eval_on_selector_all("main a", "els => els.map(a => a.getAttribute('href'))")
                for home in ("/kk/", "/ru/", "/en/"):
                    self.assertIn(home, hrefs)
                self.assertEqual(css, [200], "style.css not loaded at a deep path")
                applied = page.evaluate("getComputedStyle(document.body).fontFamily")
                self.assertIn("Inter", applied, "CSS is not applied")
                page.click('main a[href="/ru/"]')
                page.wait_for_url(err + "/ru/")
                self.assertEqual(page.get_attribute("html", "lang"), "ru")


# --------------------------------------------------------------- TC-16 content

class ContentTest(BrowserCase):
    def test_tc16_education_projects_contact_content(self):
        page = self.new_page()
        for lang in LANGS:
            with self.subTest(lang=lang, page="education"):
                page.goto(self.url(page_path(lang, "education")))
                titles = page.locator(".edu-grid .panel-title").all_inner_texts()
                self.assertEqual(len(titles), 2, "university and school blocks")
                self.assertTrue(all(t.strip() for t in titles))
                self.assertTrue(page.inner_text(".edu-grid .meta-list dd").strip(), "major")
                subjects = page.eval_on_selector_all(
                    ".subjects li", "els => els.map(e => [e.querySelector('h3')?.innerText, e.querySelector('p')?.innerText])")
                self.assertGreater(len(subjects), 0)
                for name, desc in subjects:
                    self.assertTrue(name and desc, "subject without name or description")
            with self.subTest(lang=lang, page="projects"):
                page.goto(self.url(page_path(lang, "projects")))
                cards = page.eval_on_selector_all(".project", """els => els.map(e => [
                    e.querySelector('h3')?.innerText, e.querySelector('p')?.innerText,
                    e.querySelectorAll('.tech span:not(.visually-hidden)').length])""")
                self.assertGreater(len(cards), 0)
                for name, desc, tech in cards:
                    self.assertTrue(name and desc and tech > 0, f"incomplete project card {name}")
            with self.subTest(lang=lang, page="contact"):
                page.goto(self.url(page_path(lang, "contact")))
                hrefs = page.eval_on_selector_all("main a[href]", "els => els.map(a => a.href)")
                self.assertTrue(any(h.startswith("https://t.me/") for h in hrefs), "Telegram link")
                self.assertTrue(any(h.startswith("https://github.com/") for h in hrefs), "GitHub link")
                self.assertFalse(any(h.startswith(("tel:", "mailto:")) for h in hrefs), "phone/email link")
                self.assertEqual(page.locator("form, input, textarea").count(), 0, "forms are out of scope")
                self.assertTrue(page.locator("#privacy").is_visible())


# --------------------------------------------------------------- TC-15 weight, motion

class PerformanceTest(BrowserCase):
    def test_tc15d_content_visible_if_reveal_js_fails(self):
        """review F2: if reveal.js does not load, no content may stay hidden."""
        page = self.new_page()
        page.route("**/reveal.js*", lambda route: route.abort())
        page.goto(self.url("/ru/projects.html"), wait_until="load")
        page.wait_for_timeout(300)
        opacities = page.evaluate("[...document.querySelectorAll('.reveal')].map(e => getComputedStyle(e).opacity)")
        self.assertTrue(opacities)
        self.assertEqual(set(opacities), {"1"})

    def test_tc15_page_weight_under_limit(self):
        limit = 1.5 * 1024 * 1024
        for lang, name in all_language_pages():
            with self.subTest(page=f"{lang}/{name}"):
                page = self.new_page()
                page.goto(self.url(page_path(lang, name)), wait_until="networkidle")
                total = page.evaluate("""() => performance.getEntriesByType('navigation')
                    .concat(performance.getEntriesByType('resource'))
                    .reduce((s, e) => s + (e.encodedBodySize || e.transferSize || 0), 0)""")
                self.assertGreater(total, 0)
                self.assertLess(total, limit, f"page weight {total} bytes")

    def test_tc15b_reduced_motion_shows_content(self):
        page = self.new_page(reduced_motion="reduce")
        page.goto(self.url("/en/education.html"))
        hidden = page.evaluate(
            "[...document.querySelectorAll('.reveal')].filter(e => getComputedStyle(e).opacity !== '1').length")
        self.assertEqual(hidden, 0)
        self.assertEqual(page.evaluate("getComputedStyle(document.documentElement).scrollBehavior"), "auto")

    def test_tc15c_print_shows_all_reveal_content(self):
        # Regression: in print the fade-in must not hide cards below the first screen
        # (the 0.6s opacity transition used to keep them at opacity 0 on paper).
        page = self.new_page(viewport={"width": 390, "height": 800})
        for lang, name in all_language_pages():
            with self.subTest(page=f"{lang}/{name}"):
                page.emulate_media(media="screen")
                page.goto(self.url(page_path(lang, name)))
                page.wait_for_timeout(300)
                page.emulate_media(media="print")
                opacities = page.evaluate(
                    "[...document.querySelectorAll('.reveal')].map(e => getComputedStyle(e).opacity)")
                self.assertGreater(len(opacities), 0)
                self.assertEqual([o for o in opacities if o != "1"], [], f"hidden in print: {opacities}")
        # the scroll animation itself stays on screen
        page.emulate_media(media="screen")
        page.goto(self.url("/ru/projects.html"))
        page.wait_for_timeout(300)
        self.assertIn("0", page.evaluate(
            "[...document.querySelectorAll('.reveal')].map(e => getComputedStyle(e).opacity)"))


# --------------------------------------------------------------- TC-14 Kazakh font

class KazakhFontTest(BrowserCase):
    def test_tc14_kazakh_letters_rendered_with_inter(self):
        page = self.new_page()
        fonts = []
        page.on("response", lambda r: fonts.append((r.url.rsplit("/", 1)[-1], r.status)) if ".woff2" in r.url else None)
        text = ""
        for name in PAGES:
            page.goto(self.url(page_path("kk", name)))
            text += page.inner_text("body")
        # һ is rare in Kazakh (loanwords only) and the current texts do not use it;
        # it is still checked below with the rendering probe.
        for ch in KAZAKH_LETTERS.replace("һ", ""):
            self.assertIn(ch, text.lower(), f"Kazakh letter {ch} not found in kk pages")

        page.goto(self.url("/kk/"))
        page.evaluate("document.fonts.ready")
        self.assertTrue(page.evaluate("getComputedStyle(document.body).fontFamily").strip('"\' ').startswith("Inter"))
        self.assertTrue(page.evaluate(f"document.fonts.check('16px Inter', '{KAZAKH_LETTERS}')"))
        loaded = page.evaluate("[...document.fonts].filter(f => f.family.replace(/\"/g,'') === 'Inter' && f.status === 'loaded').length")
        self.assertGreaterEqual(loaded, 2)
        self.assertIn(("inter-cyrillic-ext.woff2", 200), fonts, f"cyrillic-ext font not requested: {fonts}")

        # The font actually used for each glyph (Chrome DevTools Protocol).
        page.evaluate("""letters => {
            const s = document.createElement('span'); s.id = 'kk-probe'; s.textContent = letters;
            document.querySelector('main').appendChild(s); }""", KAZAKH_LETTERS)
        page.evaluate("document.fonts.ready")
        cdp = page.context.new_cdp_session(page)
        cdp.send("DOM.enable")
        cdp.send("CSS.enable")
        doc = cdp.send("DOM.getDocument")
        # The hero h1 is split into one span per word for the load animation;
        # the surname span holds the Kazakh letters ә and і.
        for selector in ("#kk-probe", "h1 .row:last-child > span"):
            with self.subTest(selector=selector):
                node = cdp.send("DOM.querySelector", {"nodeId": doc["root"]["nodeId"], "selector": selector})
                used = cdp.send("CSS.getPlatformFontsForNode", {"nodeId": node["nodeId"]})["fonts"]
                families = {f["familyName"] for f in used}
                self.assertEqual(families, {"Inter"}, f"glyphs rendered with {used}")


if __name__ == "__main__":
    unittest.main()
