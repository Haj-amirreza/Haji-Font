import csv
from pathlib import Path
import unittest


def read(name):
    with Path('data', name + '.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))


class IranCatalogTest(unittest.TestCase):
    def test_rasters_and_reviews(self):
        rows = read('iran')
        for field in ('image', 'slug', 'sha256'):
            self.assertEqual(len(rows), len({r[field] for r in rows}))
        pages = {row['slug']: row['source'] for row in rows}
        for row in rows:
            self.assertRegex(row['sha256'], '^[a-f0-9]{64}$')
            self.assertRegex(row['image'], r'(?i)^https://fontiran\.com/storage/uploads/images/.+\.(png|jpe?g|webp)$')
            self.assertEqual(row['source'], 'https://fontiran.com/fonts/' + row['slug'])
        for row in read('feedback'):
            self.assertEqual(pages[row['slug']], row['source'])

    def test_master_coverage(self):
        rendered = {r['name'] for r in read('masters') if r['render_url']}
        self.assertEqual(rendered, {r['name'] for r in read('persian_checks')})

    def test_visual_index(self):
        from scripts.gallery import ALLOWED, specimens
        rows = list(specimens())
        keys = {r['slug'] for r in rows}
        self.assertEqual(len(rows), len(keys))
        self.assertEqual(len(rows), len(read('visual')))
        self.assertEqual(len(rows), len({r['sha256'] for r in rows}))
        for row in rows:
            self.assertTrue(row['image'].startswith(ALLOWED))
            self.assertNotIn(' ', row['source'] + row['image'])
            self.assertRegex(row['sha256'], '^[0-9a-f]{64}$')
            self.assertIn(row['trial'], {'برند', 'بازی', 'پوستر', 'زیرنویس', 'موشن', 'ریلز', 'بازبینی'})

    def test_portable_gallery(self):
        from html.parser import HTMLParser
        from scripts.gallery import specimens

        class Links(HTMLParser):
            def __init__(self):
                super().__init__()
                self.links = []

            def handle_starttag(self, tag, attrs):
                if tag == 'a':
                    self.links.append(dict(attrs)['href'])
                if tag == 'img':
                    raise AssertionError('Portable gallery should load images on demand')

        parser = Links()
        parser.feed(Path('docs/gallery.html').read_text(encoding='utf8'))
        expected = [r[key] for r in specimens() for key in ('image', 'source')]
        self.assertCountEqual(parser.links, expected)
