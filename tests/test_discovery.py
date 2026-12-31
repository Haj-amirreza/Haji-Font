"""Run from the project root with python3 -m unittest discover -s tests."""
import csv
import subprocess
import sys
import unittest
from pathlib import Path


class DiscoveryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, 'scripts/catalog.py'], check=True)
        cls.rows = []
        for table, platform in [('resources', 'web'), ('channels', 'telegram'),
                                ('lettering', 'lettering')]:
            with Path('data', table + '.csv').open(encoding='utf8') as stream:
                for row in csv.DictReader(stream):
                    cls.rows.append(dict(row, platform=platform))

        with Path('data/research.csv').open(encoding='utf8') as stream:
            for row in csv.DictReader(stream):
                cls.rows.append(dict(row, platform='github', lang='mul', url=row['evidence']))

    def test_evidence(self):
        self.assertEqual(len(self.rows), len({r['url'].lower() for r in self.rows}))
        for row in self.rows:
            self.assertNotIn(None, row)
            self.assertTrue(all(v for k, v in row.items() if k != "license_file"))
            self.assertTrue(row['url'].startswith('https://'))
            if row['platform'] == 'telegram':
                channel, post = row['url'].rsplit('/', 1)
                self.assertEqual(channel.lower(), 'https://t.me/' + row['handle'].lower())
                self.assertTrue(post.isdigit())

    def test_filters(self):
        for filters in [{}, {'platform':'github','kind':'مهارت'}, {'topic': 'lettering'}, {'platform': 'lettering', 'lang': 'fa'}, {'topic': 'subtitle'}, {'lang': 'ar'},
                        {'platform': 'web', 'topic': 'type'},
                        {'platform': 'telegram', 'scope': 'ai'}]:
            with self.subTest(filters=filters):
                args = [sys.executable, 'scripts/find.py']
                for key, value in filters.items():
                    args.extend(['--kind' if key == 'scope' else '--' + key, value])
                lines = subprocess.check_output(args, encoding='utf8').splitlines()
                expected = [r['url'] for r in self.rows if filters.items() <= r.items()]
                self.assertTrue(expected)
                self.assertCountEqual([line.split()[-1] for line in lines[::2]], expected)
