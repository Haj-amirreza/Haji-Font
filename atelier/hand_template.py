"""Generate constant sfnt tables for the offline pen, excluding mutable metrics."""

from base64 import b64encode
from io import BytesIO
from json import dumps

from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont

from .builder import EPOCH
from .ink import box, glyph_for
from .letterforms import raster


def tables():
    chars = " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    cmap = {ord(c): f"uni{ord(c):04X}" for c in chars}
    names = [".notdef", *cmap.values()]
    cmap[160] = cmap[32]
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf({name: glyph_for(box(0, 0, 320, 640)) for name in names})
    fb.setupHorizontalMetrics({name: (510 + i, 0) for i, name in enumerate(names)})
    fb.setupHorizontalHeader(ascent=900, descent=-320)
    fb.setupNameTable(
        {
            1: "Haji Ink 00000000",
            2: "Regular",
            3: "1.000;HAJI;HajiInk00000000",
            4: "Haji Ink 00000000 Regular",
            5: "Version 1.000",
            6: "HajiInk00000000-Regular",
            10: "Local stroke study. Tiny Handwriting Diffusion, shaunikm (MIT).",
        }
    )
    fb.setupOS2(
        version=4,
        sTypoAscender=900,
        sTypoDescender=-320,
        usWinAscent=900,
        usWinDescent=320,
        fsSelection=192,
        sCapHeight=640,
        sxHeight=435,
    )
    fb.setupPost(keepGlyphNames=False)
    fb.setupMaxp()
    fb.font["head"].created = fb.font["head"].modified = EPOCH
    fb.font.recalcTimestamp = False
    raster(fb.font)
    stream = BytesIO()
    fb.font.save(stream)
    t = TTFont(stream)
    return dumps(
        {
            k: b64encode(t.getTableData(k)).decode()
            for k in sorted(t.reader.keys())
            if k not in ("loca", "glyf", "hmtx")
        }
    )
