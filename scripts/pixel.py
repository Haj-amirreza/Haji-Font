"""Trace the covered cells of a static master into grid-aligned TTF contours."""
from io import BytesIO
import freetype
from fontTools.pens.ttGlyphPen import TTGlyphPen


def pixelize(font):
    data = BytesIO()
    font.save(data)
    face = freetype.Face.from_bytes(data.getvalue())
    face.set_pixel_sizes(0,32)
    step = font['head'].unitsPerEm // 32
    gly = font['glyf']
    for i,name in enumerate(font.getGlyphOrder()):
        face.load_glyph(i, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_RENDER)
        image = face.glyph.bitmap
        buf = image.buffer
        threshold = min(110,max(buf,default=0))
        pen = TTGlyphPen(None)
        for j in range(image.rows):
            row = buf[j*image.pitch:j*image.pitch+image.width]
            start = None
            for col,value in enumerate([*row,0]):
                if value and value>=threshold:
                    if start is None:
                        start=col
                elif start is not None:
                    x=(face.glyph.bitmap_left+start)*step
                    end=(face.glyph.bitmap_left+col)*step
                    y=(face.glyph.bitmap_top-j-1)*step
                    pen.moveTo((x,y))
                    pen.lineTo((x,y+step))
                    pen.lineTo((end,y+step))
                    pen.lineTo((end,y))
                    pen.closePath()
                    start=None
        gly[name]=pen.glyph()
        gly[name].recalcBounds(gly)
        font['hmtx'][name]=(font['hmtx'][name][0],gly[name].xMin)
    for table in ['fpgm','prep','cvt ','hdmx','VDMX','LTSH']:
        if table in font:
            del font[table]
