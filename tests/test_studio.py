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
