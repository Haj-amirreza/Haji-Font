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
