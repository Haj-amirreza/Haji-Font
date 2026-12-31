"""Generate static OFL studies. All coordinates are fractions of upstream ink boxes."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from shutil import copyfile
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from check import fetch, inputs, inspect_font, shape, hb

OUT = Path('prototypes')
# family / source / weight / corner cut / dot width ratio / digit stem ratio
STUDIES = [
    ('Haji Kadr', 'Vazirmatn', 620, .18, .78, .27),
    ('Haji Zarb', 'Vazirmatn', 880, .06, .87, .355),
    ('Haji Rava', 'Parastoo', 650, .39, .93, .225),
]


def polygon(pen, box, points, reverse=False):
    x, y, w, h = box
    pts = [(round(x + u*w), round(y + v*h)) for u, v in points]
    if reverse:
        pts.reverse()
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()


def tile(pen, box, c, reverse=False):
    polygon(pen, box, [(0,c), (0,1-c), (c,1), (1-c,1), (1,1-c),
                       (1,c), (1-c,0), (c,0)], reverse)


def redraw(t, cut, scale, stem):
    gly = t['glyf']
    # Some initial and medial forms have their dots baked into the outline.
    # Match diamond contours to the font's own dot sizes, leaving strokes intact.
    sizes = {}
    for n in ['arabic_dot', 'arabic_2dots', 'arabic_3dots']:
        g = gly[n]
        xs = [x for x, y in g.coordinates[:4]]
        width = max(xs) - min(xs)
        sizes[width] = min(width*scale, (g.yMax-g.yMin)*.42) if n == 'arabic_3dots' else width*scale
    for name in t.getGlyphOrder():
        g = gly[name]
        if g.numberOfContours <= 0 or not name.startswith(('uni06','uniFE','uniFB','arabic_')):
            continue
        rec = RecordingPen()
        g.draw(rec, gly)
        pen = TTGlyphPen(None)
        changed = False
        start = 0
        for index, (op, _) in enumerate(rec.value):
            if op != 'closePath':
                continue
            contour = rec.value[start:index+1]
            start = index+1
            if [cmd for cmd, args in contour] == ['moveTo'] + ['lineTo']*3 + ['closePath']:
                xs, ys = zip(*(args[0] for _, args in contour[:-1]))
                w, h = max(xs)-min(xs), max(ys)-min(ys)
                match = min(sizes, key=lambda width: abs(width-w))
                if (abs(w-match) <= 2 and abs(h-match) <= 2
                        and min(abs(xs[0]-xs[2]), abs(ys[0]-ys[2])) <= 2):
                    size = sizes[match]
                    box = ((max(xs)+min(xs)-size)/2, (max(ys)+min(ys)-size)/2, size, size)
                    tile(pen, box, cut)
                    changed = True
                    continue
            for cmd, args in contour:
                getattr(pen, cmd)(*args)
        if changed:
            gly[name] = pen.glyph()
            gly[name].recalcBounds(gly)
            t['hmtx'][name] = (t['hmtx'][name][0], gly[name].xMin)
    for name in [t.getBestCmap()[ord(c)] for c in '۰۷۸']:
        g = gly[name]
        x, y = g.xMin, g.yMin
        w, h = g.xMax - x, g.yMax - y
        pen = TTGlyphPen(None)
        if name == t.getBestCmap()[ord('۰')]:
            tile(pen, (x,y,w,h), cut)
            inset = stem*.88
            tile(pen, (x+w*inset,y+h*inset,w*(1-2*inset),h*(1-2*inset)), cut, True)
        else:
            pts = [(0,1), (stem,1), (.5,.29+stem*.38), (1-stem,1),
                   (1,1), (.5+stem*.49,0), (.5-stem*.49,0)]
            if name == t.getBestCmap()[ord('۸')]:
                pts = [(1-a,1-b) for a,b in pts]
            polygon(pen, (x,y,w,h), pts)
        gly[name] = pen.glyph()
        gly[name].recalcBounds(gly)
        t['hmtx'][name] = (t['hmtx'][name][0], gly[name].xMin)
    # Changes in dot components can shift the ink bounds of composite glyphs.
    for n in t.getGlyphOrder():
        g = gly[n]
        if g.isComposite():
            g.recalcBounds(gly)
            t['hmtx'][n] = (t['hmtx'][n][0], g.xMin)


def apply_sources(t, family):
    """Editable y-down SVG strip. Preserve original advances and Unicode names."""
    path = Path('sources') / (family.replace(' ', '') + '.svg')
    units = t['head'].unitsPerEm
    gly = t['glyf']
    digits = [t.getBestCmap()[ord(c)] for c in '۰۷۸']
    if '--seed' in sys.argv and not path.exists():
        svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg',
                         viewBox=f'0 0 {3*units} {units}')
        for i, name in enumerate(digits):
            pen = SVGPathPen(None)
            gly[name].draw(TransformPen(pen, (1,0,0,-1,i*units,round(units*.8))), gly)
            group = ET.SubElement(svg, 'g', id='layer-'+name)
            ET.SubElement(group, 'path', id=name, d=pen.getCommands())
        ET.indent(svg)
        ET.ElementTree(svg).write(path, encoding='utf-8')
    svg = ET.parse(path).getroot()
    if any('transform' in node.attrib for node in svg.iter()):
        raise ValueError(f'Flatten SVG transforms in {path}')
    for i, name in enumerate(digits):
        pen = TTGlyphPen(None)
        element = svg.find(f".//{{*}}path[@id='{name}']")
        parse_path(element.attrib['d'], TransformPen(pen, (1,0,0,-1,-i*units,round(units*.8))))
        g = pen.glyph()
        g.recalcBounds(gly)
        width = t['hmtx'][name][0]
        if not (0 <= g.xMin < g.xMax <= width and g.numberOfContours == (2 if i == 0 else 1)):
            raise ValueError(f'Check contours and side bearings in {path}: {name}')
        gly[name] = g
        t['hmtx'][name] = (width, g.xMin)


def generate(family, source, weight, cut, scale, stem):
    folder = fetch(inputs()[source])
    copyfile(folder/'OFL.txt', OUT/f'{source}-OFL.txt')
    t = TTFont(folder/'source.ttf', recalcTimestamp=False)
    instantiateVariableFont(t, {'wght': weight}, inplace=True)
    t.save(Path('build') / (family + '-base.ttf'))
    redraw(t, cut, scale, stem)
    apply_sources(t, family)
    if 'STAT' in t:
        del t['STAT']
    ps = family.replace(' ', '') + '-Regular'
    names = t['name']
    for n in [1, 2, 3, 4, 5, 6, 8, 16, 17, 25]:
        names.removeNames(nameID=n)
    values = {1: family, 2: 'Regular', 3: '0.100;HAJI;' + ps, 4: family + ' Regular',
              5: 'Version 0.100', 6: ps, 8: 'Haji Font project',
              10: f'Modified {source} at weight {weight} by Haji Font. New dots and Persian 0, 7, 8. '
                  + (names.getDebugName(10) or 'See accompanying notices.')}
    for key, value in values.items():
        names.setName(value, key, 3, 1, 0x409)
    t['head'].fontRevision = .1
    t['head'].macStyle &= ~3
    t['OS/2'].fsSelection = (t['OS/2'].fsSelection & ~33) | 64
    t['OS/2'].achVendID = 'HAJI'
    path = OUT / (ps+'.ttf')
    t.save(path)
    with TTFont(path, checkChecksums=2) as final:
        final.ensureDecompiled()
        assert 'fvar' not in final and final['name'].getDebugName(1) == family
        assert all(final['name'].getDebugName(i) for i in (0, 13, 14))
    assert inspect_font(path) == ['', '', '', True, True]
    f = hb.Font(hb.Face(path.read_bytes()))
    assert set(shape(f, '۰۱۲۳۴۵۶۷۸۹')).isdisjoint(shape(f, '0123456789'))
    print(path, 'passed')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    Path('build').mkdir(exist_ok=True)
    for study in STUDIES:
        generate(*study)
