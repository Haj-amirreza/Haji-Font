from pathlib import Path
import unittest
import uharfbuzz as hb
from fontTools.ttLib import TTFont


def shape(font, text, enabled):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = 'fa'
    hb.shape(font, buf, {'tnum': enabled})
    return [g.codepoint for g in buf.glyph_infos], [p.x_advance for p in buf.glyph_positions]


class TabularTest(unittest.TestCase):
    def test_persian_counters(self):
        for family in ['Kadr', 'Zarb', 'Rava']:
            with self.subTest(family=family):
                path = Path(f'prototypes/Haji{family}-Regular.ttf')
                font = hb.Font(hb.Face(path.read_bytes()))
                with TTFont(path) as t:
                    cells = set()
                    for ch in '۰۱۲۳۴۵۶۷۸۹':
                        gids, widths = shape(font, ch, True)
                        self.assertEqual(len(gids), 1)
                        self.assertNotIn(0, gids)
                        cells.update(widths)
                        if ch in '۰۷۸':
                            glyph = t['glyf'][t.getGlyphName(gids[0])]
                            self.assertEqual([c.glyphName for c in glyph.components],
                                             [t.getBestCmap()[ord(ch)]])
                            self.assertGreaterEqual(glyph.xMin, 0)
                            self.assertLessEqual(glyph.xMax, widths[0])
                    self.assertEqual(len(cells), 1)
                    self.assertGreater(len(set(shape(font, '۰۱۲۳۴۵۶۷۸۹', False)[1])), 1)
                    cell = cells.pop()
                    for i in range(100):
                        label = chr(0x6f0 + i//10) + chr(0x6f0 + i%10)
                        ids, advances = shape(font, label, True)
                        self.assertNotIn(0, ids)
                        self.assertEqual(advances, [cell, cell], label)
