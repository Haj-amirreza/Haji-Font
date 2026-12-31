from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import unittest
from scripts.applications import build


class ApplicationsTest(unittest.TestCase):
    def test_guide(self):
        subprocess.run([sys.executable,'scripts/catalog.py'],check=True,stdout=subprocess.PIPE)
        with sqlite3.connect('file:build/fonts.db?mode=ro',uri=True) as db:
            text = build(db)
            self.assertEqual(text, Path('docs/applications.md').read_text(encoding='utf8'))
            self.assertEqual(db.execute("SELECT count(*) FROM design_cases LEFT JOIN applications USING(trial) WHERE scenario IS NULL").fetchone()[0],0)
            self.assertEqual(db.execute("SELECT count(*) FROM channel_review").fetchone()[0],30)
            self.assertEqual(db.execute("SELECT count(*) FROM feedback").fetchone()[0],
                             Path('docs/gallery.html').read_text(encoding='utf8').count('<li><bdi>'))
        links = re.findall(r'\]\(([^)]+)\)',text)
        local = [Path('docs')/url for url in links if not url.startswith('https://')]
        for path in local:
            self.assertTrue(path.is_file(),path)
        self.assertCountEqual([p for p in local if p.suffix=='.jpg'],Path('docs/typo').glob('*.jpg'))
