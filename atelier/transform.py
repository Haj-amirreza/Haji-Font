"""Transform outlines, cursive anchors, mark attachments and spacing together."""

from math import radians, tan
from fontTools.misc.fixedTools import otRound as rnd
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.ttVisitor import TTVisitor


class Layout(TTVisitor):
    def __init__(self, d):
        self.width = d.width / 100
        self.height = d.height / 100
        self.slant = tan(radians(d.lean)) * self.height
        self.seen = set()

    def xy(self, x, y):
        return rnd(x * self.width + y * self.slant), rnd(y * self.height)

    def horizontal(self, x):
        return rnd(x * self.width)

    def vertical(self, y):
        return rnd(y * self.height)

    def once(self, obj):
        # Fonts may share subtables or anchors across many contextual forms.
        if id(obj) in self.seen:
            return False
        self.seen.add(id(obj))
        return True

    def apply(self, t):
        for tag in ("GPOS", "GDEF"):
            if tag in t:
                self.visit(t[tag])
        glyf = t["glyf"]
        # Flatten components with a local matrix before applying a different basis.
        for name in t.getGlyphOrder():
            g = glyf[name]
            if g.isComposite() and any(
                hasattr(c, "transform") or hasattr(c, "firstPt") for c in g.components
            ):
                coords, ends, flags = g.getCoordinates(glyf)
                new = Glyph()
                new.numberOfContours = len(ends)
                new.coordinates = coords
                new.endPtsOfContours = ends
                new.flags = flags
                new.removeHinting()
                glyf[name] = new
        for name in t.getGlyphOrder():
            g = glyf[name]
            g.removeHinting()
            if g.isComposite():
                for c in g.components:
                    c.x, c.y = self.xy(c.x, c.y)
                    c.flags &= ~0x200  # use each glyph's adjusted hmtx
            elif g.numberOfContours:
                coords = g.coordinates
                for i, (x, y) in enumerate(coords):
                    coords[i] = self.xy(x, y)
        metrics = t["hmtx"].metrics
        for name in t.getGlyphOrder():
            g = glyf[name]
            g.recalcBounds(glyf)
            metrics[name] = self.horizontal(metrics[name][0]), getattr(g, "xMin", 0)
            if "vmtx" in t:
                t["vmtx"].metrics[name] = tuple(self.vertical(n) for n in t["vmtx"].metrics[name])
        for tag, attrs in [
            (
                "OS/2",
                "ySubscriptYSize ySubscriptYOffset ySuperscriptYSize ySuperscriptYOffset yStrikeoutSize yStrikeoutPosition sTypoAscender sTypoDescender sTypoLineGap usWinAscent usWinDescent sxHeight sCapHeight",
            ),
            ("hhea", "ascent descent lineGap"),
            ("post", "underlinePosition underlineThickness"),
        ]:
            for attr in attrs.split():
                if hasattr(t[tag], attr):
                    setattr(t[tag], attr, self.vertical(getattr(t[tag], attr)))
        for attr in "ySubscriptXSize ySubscriptXOffset ySuperscriptXSize ySuperscriptXOffset".split():
            setattr(t["OS/2"], attr, self.horizontal(getattr(t["OS/2"], attr)))
        if self.slant:
            t["hhea"].caretSlopeRise = 1000
            t["hhea"].caretSlopeRun = rnd(self.slant / self.height * 1000)
        t["OS/2"].recalcAvgCharWidth(t)
        t["head"].flags &= ~0x1C
        for tag in ("DSIG", "STAT", "prep", "fpgm", "cvt ", "hdmx", "LTSH", "VDMX", "gasp"):
            if tag in t:
                del t[tag]


@Layout.register(ot.Anchor)
def visit(visitor, obj):  # noqa: F811
    if visitor.once(obj):
        obj.XCoordinate, obj.YCoordinate = visitor.xy(obj.XCoordinate, obj.YCoordinate)
    return False


@Layout.register(ot.CaretValue)
def visit(visitor, obj):  # noqa: F811
    if hasattr(obj, "Coordinate") and visitor.once(obj):
        obj.Coordinate = visitor.horizontal(obj.Coordinate)
    return False


@Layout.register(ot.ValueRecord)
def visit(visitor, obj):  # noqa: F811
    if visitor.once(obj):
        for x, y in (("XAdvance", "YAdvance"), ("XPlacement", "YPlacement")):
            a, b = visitor.xy(getattr(obj, x, 0), getattr(obj, y, 0))
            if hasattr(obj, x):
                setattr(obj, x, a)
            if hasattr(obj, y):
                setattr(obj, y, b)
    return False
