"""Checks for the public site. From the repository root:

    python3 -B -m unittest discover -s tests

The pages name the app's own labels in bold (<b>), with <i> standing in for a
name the app fills in. When the app's localization is available, every label
is checked against it, so the pages cannot drift from what the app says. It is
found in a sibling macpet-rebuilt checkout, or set MACPET_LOCALIZATION to the
path of its en.json. Bold text marked class="mac" names macOS, not the app.
"""
import json
import os
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://x0x888.github.io/macpet-rebuilt-public/'
PREFIX = urlsplit(SITE).path
# English pages and their Chinese twins. These paths are the App Store's
# marketing, privacy and support URLs and the app's Help menu link: they must
# not move.
TWINS = {
    'index.html': 'zh/index.html',
    'privacy/index.html': 'zh/privacy/index.html',
    'support/index.html': 'zh/support/index.html',
}
PAGES = [*TWINS, *TWINS.values(), '404.html']
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
# Labels the app shows the same way in both languages.
UNTRANSLATED = {'English', '中文'}


def normal(text):
    return re.sub(r'\s+', ' ', text.replace('’', "'")).strip()


def url_of(page):
    return SITE + page.removesuffix('index.html')


class Page(HTMLParser):
    """One page's structure, references and the app labels it names."""

    def __init__(self, relative):
        super().__init__(convert_charrefs=True)
        self.problems, self.open, self.ids, self.references = [], [], [], []
        self.labels, self.images, self.answers = [], [], []
        self.alternates, self.meta = {}, {}
        self.lang = self.canonical = None
        self.title, self.h1 = '', 0
        self._label = self._in_title = None
        self.feed((ROOT / relative).read_text(encoding='utf-8'))
        self.close()
        if self.open:
            self.problems.append('unclosed <' + '>, <'.join(self.open) + '>')

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.open.append(tag)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'html':
            self.lang = a.get('lang')
        elif tag == 'title':
            self._in_title = True
        elif tag == 'h1':
            self.h1 += 1
        elif tag == 'details':
            self.answers.append(a.get('id'))
        elif tag == 'a' and 'href' in a:
            self.references.append(('link', a['href']))
        elif tag == 'link':
            if a.get('rel') == 'canonical':
                self.canonical = a.get('href')
            elif a.get('rel') == 'alternate':
                self.alternates[a.get('hreflang')] = a.get('href')
            else:
                self.references.append(('load', a.get('href', '')))
        elif tag == 'meta' and (a.get('name') or a.get('property')):
            self.meta[a.get('name') or a.get('property')] = a.get('content', '')
        elif tag == 'b':
            self._label = ([], (a.get('class') or '').split())
        elif tag == 'i' and self._label:
            self._label[0].append('{0}')
        if tag in ('img', 'script') and a.get('src'):
            self.references.append(('load', a['src']))
        if tag in ('img', 'source') and a.get('srcset'):
            self.references += [('load', candidate.split()[0]) for candidate in (a.get('srcset') or '').split(',')]
        if tag == 'img':
            self.images.append(a)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.open or self.open[-1] != tag:
            self.problems.append(f'</{tag}> closes <{self.open[-1] if self.open else ""}>')
            while self.open and self.open.pop() != tag:
                pass
            return
        self.open.pop()
        if tag == 'title':
            self._in_title = False
        elif tag == 'b' and self._label:
            self.labels.append((''.join(self._label[0]), self._label[1]))
            self._label = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        # Text inside <i> stands for a placeholder, already recorded as {0}.
        if self._label and self.open[-1] != 'i':
            self._label[0].append(data)


def resolve(page, path):
    """The file a site-relative or page-relative path is served from."""
    if path.startswith(PREFIX):
        target = ROOT / path[len(PREFIX):]
    elif path.startswith('/'):
        return None
    else:
        target = (ROOT / page).parent / path if path else ROOT / page
    target = Path(os.path.normpath(target))
    return target / 'index.html' if path.endswith('/') or target.is_dir() else target


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {name: Page(name) for name in PAGES}

    def test_pages_are_well_formed(self):
        for name, page in self.pages.items():
            with self.subTest(page=name):
                self.assertEqual(page.problems, [])
                self.assertEqual(page.h1, 1, 'one main heading')
                self.assertTrue(page.title.strip())
                self.assertTrue(page.meta.get('description'))
                self.assertEqual(page.meta.get('viewport'), 'width=device-width, initial-scale=1')
                self.assertIn(page.lang, ('en', 'zh-Hans'))
                self.assertEqual(len(page.ids), len(set(page.ids)), 'ids are unique')
                self.assertNotIn(None, page.answers, 'every answer has an id to link to')

    def test_links_and_files_resolve(self):
        for name, page in self.pages.items():
            for kind, reference in page.references:
                with self.subTest(page=name, reference=reference):
                    parts = urlsplit(reference)
                    if parts.scheme or parts.netloc:
                        # The privacy policy promises the site loads nothing from other services.
                        self.assertEqual(kind, 'link', 'only links may leave the site')
                        self.assertEqual(parts.scheme, 'https')
                        continue
                    target = resolve(name, parts.path)
                    if target is None:
                        self.fail('absolute paths start with ' + PREFIX)
                    self.assertTrue(target.is_file(), f'{target} is missing')
                    if parts.fragment:
                        self.assertIn(parts.fragment, self.pages[target.relative_to(ROOT).as_posix()].ids)
            # Link previews fetch the share image from the published site.
            if 'og:image' in page.meta:
                with self.subTest(page=name, reference=page.meta['og:image']):
                    image = page.meta['og:image']
                    self.assertTrue(image.startswith(SITE) and (ROOT / image[len(SITE):]).is_file())

    def test_languages_mirror_each_other(self):
        for english, chinese in TWINS.items():
            en, zh = self.pages[english], self.pages[chinese]
            with self.subTest(page=english):
                self.assertEqual((en.lang, zh.lang), ('en', 'zh-Hans'))
                # The same sections and answers in the same order, so a link to
                # an answer works in either language.
                self.assertEqual(en.ids, zh.ids)
                expected = {'en': url_of(english), 'zh-Hans': url_of(chinese), 'x-default': url_of(english)}
                for page, url in ((en, url_of(english)), (zh, url_of(chinese))):
                    self.assertEqual(page.canonical, url)
                    self.assertEqual(page.meta.get('og:url'), url)
                    self.assertEqual(page.alternates, expected)

    def test_images_describe_themselves(self):
        for name, page in self.pages.items():
            for image in page.images:
                with self.subTest(page=name, image=image.get('src')):
                    self.assertIn('alt', image)
                    self.assertTrue(image.get('width') and image.get('height'), 'size reserved before loading')

    def test_app_labels_exist_in_the_app(self):
        path = Path(os.environ.get('MACPET_LOCALIZATION') or ROOT.parent / 'macpet-rebuilt/review/pet/localization/en.json')
        if not path.is_file():
            self.skipTest('app localization not found; set MACPET_LOCALIZATION to its en.json')
        messages = json.loads(path.read_text(encoding='utf-8'))
        known = {'en': {normal(value) for value in messages.values()}, 'zh-Hans': {normal(key) for key in messages}}
        for name, page in self.pages.items():
            for text, classes in page.labels:
                if 'mac' in classes:
                    continue
                with self.subTest(page=name, label=text):
                    self.assertTrue(normal(text) in known.get(page.lang or '', set()) or text in UNTRANSLATED, f'the app has no label "{text}"')


if __name__ == '__main__':
    unittest.main()
