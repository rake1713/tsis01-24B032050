"""Smoke tests for the built site. Run: python3 -m unittest discover -s tests -v"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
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
        for rel in ("index.html", "404.html", ".htaccess", "assets/style.css"):
            self.assertTrue((DIST / rel).exists(), rel)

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
                self.assertRegex(html, r'<script src="/assets/reveal\.js\?v=\w+" defer></script>', f"{lang}/{page}")
        menu = (DIST / "assets/menu.js").read_text(encoding="utf-8")
        reveal = (DIST / "assets/reveal.js").read_text(encoding="utf-8")
        self.assertNotIn("IntersectionObserver", menu)
        self.assertIn("IntersectionObserver", reveal)
        self.assertIn("prefers-reduced-motion: reduce", reveal)

    def test_htaccess(self):
        ht = (DIST / ".htaccess").read_text(encoding="utf-8")
        self.assertIn("ErrorDocument 404 /404.html", ht)
        self.assertIn("R=301", ht)


if __name__ == "__main__":
    unittest.main()
