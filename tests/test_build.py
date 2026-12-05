"""Smoke tests for the built site. Run: python3 -m unittest discover -s tests -v"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "src"
LANGS = ["kk", "ru", "en"]
PAGES = ["index", "education", "projects", "activities", "plans", "contact"]


def read(rel):
    return (DIST / rel).read_text(encoding="utf-8")


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        result = subprocess.run([sys.executable, str(ROOT / "build.py")], capture_output=True, text=True)
        if result.returncode != 0:
            raise AssertionError("build failed:\n" + result.stderr)
        cls.files = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob("*.html"))

    def test_all_pages_exist(self):
        for lang in LANGS:
            for page in PAGES:
                self.assertIn(f"{lang}/{page}.html", self.files)
        for rel in ("index.html", "404.html", ".htaccess", "assets/style.css", "favicon.ico"):
            self.assertTrue((DIST / rel).exists(), rel)

    def test_submission_guide_markers(self):
        """Markers the course grading script looks for (TSIS #01 Submission Guide)."""
        sections = set()
        for lang in LANGS:
            for page in PAGES:
                html = read(f"{lang}/{page}.html")
                rel = f"{lang}/{page}.html"
                for other in LANGS:
                    self.assertIn(f'data-testid="lang-{other}"', html, rel)
                self.assertIn('data-testid="menu"', html, rel)
                self.assertIn(f'<html lang="{lang}"', html, rel)
                self.assertIn('<meta charset="utf-8">', html, rel)
                self.assertIn('name="viewport"', html, rel)
                self.assertRegex(html, r"<title>[^<]{5,}</title>", rel)
                self.assertNotIn('src="http://', html, rel)
                self.assertNotIn('href="http://', html, rel)
                for img in re.findall(r"<img\b[^>]*>", html):
                    self.assertRegex(img, r'alt="[^"]+"', rel)
                sections.update(re.findall(r'data-section="([a-z]+)"', html))
        self.assertEqual(sections, {"intro", "education", "subjects", "activities",
                                    "projects", "plans", "contact", "privacy"})

    def test_one_h1_no_placeholders_unique_titles(self):
        titles = set()
        for rel in self.files:
            html = read(rel)
            self.assertEqual(len(re.findall(r"<h1[\s>]", html)), 1, rel)
            self.assertNotIn("{{", html, rel)
            title = re.search(r"<title>(.*?)</title>", html).group(1)
            self.assertNotIn(title, titles, rel)
            titles.add(title)

    def test_lang_attribute_and_aria_current(self):
        for lang in LANGS:
            for page in PAGES:
                html = read(f"{lang}/{page}.html")
                self.assertIn(f'<html lang="{lang}">', html)
                self.assertEqual(html.count('aria-current="page"'), 1, f"{lang}/{page}")
                for other in LANGS:
                    self.assertIn(f'hreflang="{other}"', html)

    def test_external_links_and_icons(self):
        for rel in self.files:
            html = read(rel)
            for tag in re.findall(r"<a\s[^>]*target=\"_blank\"[^>]*>", html):
                self.assertIn('rel="noopener noreferrer"', tag, rel)
            for tag in re.findall(r"<svg[^>]*>", html):
                self.assertIn('aria-hidden="true"', tag, rel)
            for tag in re.findall(r"<img[^>]*>", html):
                self.assertRegex(tag, r'alt="[^"]+"', rel)

    def test_privacy_link_and_no_private_data(self):
        for rel in self.files:
            html = read(rel)
            self.assertIn("contact.html#privacy", html, rel)
            text = re.sub(r"<[^>]+>", " ", html)
            self.assertNotRegex(text, r"[\w.+-]+@[\w-]+\.[\w.]+", rel)        # email
            self.assertNotRegex(text, r"\+?\d[\d ()-]{9,}\d", rel)           # phone-like

    def test_scripts_menu_and_reveal_are_separate(self):
        for lang in LANGS:
            for page in PAGES:
                html = read(f"{lang}/{page}.html")
                self.assertRegex(html, r'<script src="/assets/menu\.js\?v=\w+"></script>', f"{lang}/{page}")
                self.assertRegex(html, r'<script src="/assets/reveal\.js\?v=\w+"></script>', f"{lang}/{page}")
        menu = (DIST / "assets/menu.js").read_text(encoding="utf-8")
        reveal = (DIST / "assets/reveal.js").read_text(encoding="utf-8")
        self.assertNotIn("IntersectionObserver", menu)
        self.assertIn("IntersectionObserver", reveal)
        self.assertIn("prefers-reduced-motion: reduce", reveal)

    def test_htaccess(self):
        ht = (DIST / ".htaccess").read_text(encoding="utf-8")
        self.assertIn("ErrorDocument 404 /404.html", ht)
        self.assertIn("R=301", ht)
        # review F9: check the real rules, not only two substrings
        self.assertIn("RewriteCond %{HTTPS} off", ht)
        self.assertIn("RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]", ht)
        for header in ("X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy",
                       "Permissions-Policy", "Content-Security-Policy"):
            self.assertRegex(ht, rf"(?m)^\s+Header always set {header} ", header)
        self.assertIn("object-src 'none'", ht)
        self.assertNotRegex(ht, r"(?m)^\s+Header always set Strict-Transport-Security")

    def test_kazakh_pages_preload_cyrillic_ext(self):
        """review F11: Kazakh letters live in the cyrillic-ext font file."""
        html = (DIST / "kk/index.html").read_text(encoding="utf-8")
        self.assertIn('href="/assets/fonts/inter-cyrillic-ext.woff2"', html)
        self.assertIn('href="/assets/fonts/inter-cyrillic.woff2"', html)

    def test_lang_switch_visible_label_in_name(self):
        """review F5: visible ҚАЗ/РУС/ENG text is part of the accessible name."""
        html = (DIST / "ru/index.html").read_text(encoding="utf-8")
        self.assertIn('ҚАЗ<span class="visually-hidden"> (Қазақша)</span></a>', html)
        self.assertNotIn('class="brand" href="/ru/" aria-label', html)


class GuardTest(unittest.TestCase):
    """review F7: the build guards must really stop the build."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT))
        import build
        cls.b = build

    def content(self):
        return self.b.load_content()

    def test_missing_key_in_one_language(self):
        c = self.content()
        del c["ru"]["nav_plans"]
        with self.assertRaisesRegex(self.b.BuildError, "nav_plans"):
            self.b.validate_keys(c)

    def test_list_length_differs(self):
        c = self.content()
        c["kk"]["subjects"].pop()
        with self.assertRaises(self.b.BuildError):
            self.b.validate_keys(c)

    def test_unknown_placeholder(self):
        with self.assertRaises(self.b.BuildError):
            self.b.fill("<p>{{no_such_key}}</p>", {}, {}, self.content(), "test")

    def test_http_project_link_rejected(self):
        t = self.content()["en"]
        p = dict(t["projects"][0], link="http://example.org", link_label="x")
        with self.assertRaisesRegex(self.b.BuildError, "https"):
            self.b.render_project(p, t)

    def test_release_needs_site_url(self):
        env = {k: v for k, v in __import__("os").environ.items() if k != "SITE_URL"}
        r = subprocess.run([sys.executable, str(ROOT / "build.py"), "--release"],
                           capture_output=True, text=True, env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("SITE_URL", r.stderr)


if __name__ == "__main__":
    unittest.main()
