import json
from pathlib import Path
import unittest
import zipfile

from fontTools.ttLib import TTFont
import uharfbuzz as hb
from scripts.check import inspect_font, shape


class StudioTest(unittest.TestCase):
    def test_studio_fonts(self):
        root = Path('docs/studio/fonts')
        manifest = json.loads((root/'manifest.json').read_text())
        self.assertEqual(len(manifest), 6)
        names = set()
        with zipfile.ZipFile(root.parent/'Haji-Studio.zip') as archive:
            self.assertIsNone(archive.testzip())
            for family in manifest:
                self.assertTrue((root/(family['base']+'-OFL.txt')).exists())
                self.assertEqual(len(family['files']),4)
                for weight, filename in family['files'].items():
                    path = root/filename
                    self.assertEqual(path.read_bytes(),archive.read('Haji-Studio/'+filename))
                    self.assertEqual(inspect_font(path),['','','',True,True])
                    with TTFont(path,checkChecksums=2) as t:
                        t.ensureDecompiled()
                        self.assertEqual(t['OS/2'].usWeightClass,int(weight))
                        names.add(t['name'].getDebugName(6))
                    font = hb.Font(hb.Face(path.read_bytes()))
                    for line in ['مِثْلِ آسمان','خانۀ پویا','پاییز ۱۴۰۵','ریلز ۷ / Reel 7']:
                        self.assertNotIn(0,shape(font,line))
        self.assertEqual(len(names),24)

    def test_complete_kit(self):
        root = Path('docs/studio')
        with zipfile.ZipFile(root/'Haji-All.zip') as archive:
            self.assertIsNone(archive.testzip())
            catalog = json.loads((root/'catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
            self.assertEqual(len(catalog),11)
            expected = []
            for f in catalog:
                folder = 'references' if f['usage']=='مرجع' else 'fonts'
                for weight,name in f['files'].items():
                    key = folder+'/'+name
                    expected.append(key)
                    self.assertEqual(archive.read(key),(root/key).read_bytes())
                    with TTFont(root/key) as face:
                        self.assertEqual(face['OS/2'].usWeightClass,int(weight))
                        self.assertTrue(all(ord(ch) in face.getBestCmap() for ch in 'پچژگکی'))
            self.assertEqual(len(expected),60)
            self.assertCountEqual(expected,[n for n in archive.namelist() if n.endswith('.ttf')])
