"""Optical changes in design units of the final static cuts."""

from .ink import circle, cut, glyph_for, merge, polygon, stroke


def replace(t, name, path, width=None):
    g = glyph_for(path)
    g.recalcBounds(t["glyf"])
    t["glyf"][name] = g
    t["hmtx"][name] = (width or t["hmtx"][name][0], g.xMin)


def poster(t, d, w):
    if d.latin == "Hoosha":
        for name in {t.getBestCmap()[n] for n in (32, 160)}:
            t["hmtx"][name] = (round(t["head"].unitsPerEm * 0.246), 0)
        return
    k = d.weights.index(w) / 3
    if d.latin == "Bogzar":
        # The Naskh font builds gaf from kaf plus a separate anchored mark.
        # Keep the original left bearing and entrance height at both ends.
        for n in ("uni0643.medi", "uni0643.init"):
            g = t["glyf"][n]
            h = g.coordinates[4][1]
            width = 1180 if n.endswith("medi") else 1060
            ridge = 286 + 38 * k
            a = width - 208
            body = stroke(
                [
                    (-12, h / 2),
                    (308, h / 2, 582, h * 0.83, a - 131, h * 1.35),
                    (a + 66, h * 2.15, a + 14, ridge + 14, a - 126, ridge + 9),
                    (581, ridge + 2, 263, ridge - 8, 161, ridge + 8),
                    (90, ridge + 19, 209, ridge + 106, 571, 564),
                ],
                h,
                join="round",
            )
            if n.endswith("medi"):
                body = merge(
                    body,
                    stroke(
                        [
                            (a - 28, h * 2.0),
                            (a - 22, h / 2, a + 88, h / 2),
                            (width + 20, h / 2),
                        ],
                        h,
                        join="round",
                    ),
                )
            replace(t, n, body, width)
        return
    if d.latin != "Nabz":
        return
    for n in ("uni0627", "uni0627.fina"):
        g = t["glyf"][n]
        for j, (x, y) in enumerate(g.coordinates):
            if y > 620:
                g.coordinates[j] = (x, y - 49 + 0.16 * (x - 140))
    for n in ("uni06A9.init", "uni06A9.medi", "gafsarkashabovear"):
        g = t["glyf"][n]
        for j, (x, y) in enumerate(g.coordinates):
            if n == "gafsarkashabovear":
                g.coordinates[j] = (x, y * 0.82 - 57)
            elif y > 300:
                g.coordinates[j] = (x, 300 + (y - 300) * 0.85)
    width = 314
    r = 65 + k * 29
    stem = polygon(
        (153 - r, 231), (153 - r * 1.25, 671), (153 + r * 1.25, 671), (153 + r, 231)
    )
    replace(t, "exclam", merge(stem, circle(153, r - 4, r)), width)
    outer = polygon(
        (173, 508),
        (66, 381, 36, 255, 36, 182),
        (36, 40, 130, -6, 248, -6),
        (388, -6, 471, 59, 471, 207),
        (471, 346, 322, 452, 173, 508),
    )
    hole = polygon(
        (191 + 31 * k, 360 - 59 * k),
        (299, 319 - 43 * k, 349 - 38 * k, 226, 349 - 38 * k, 188),
        (349 - 38 * k, 132 + 41 * k, 262, 118 + 58 * k),
        (135 + 32 * k, 116 + 62 * k, 135 + 32 * k, 193 + 20 * k),
        (135 + 32 * k, 274, 191 + 31 * k, 360 - 59 * k),
    )
    replace(t, "uni0647", cut(outer, hole), 508)
    for n in ("uni0631", "uni0631.fina", "uni0648", "uni0648.fina"):
        g = t["glyf"][n]
        # Replace the diagonal end of the returning stroke with a wider vertical cut.
        x = 44 if "0648" in n else 40
        g.coordinates[0] = (x, -202 - 28 * k)
        g.coordinates[1] = (x, -85 + 35 * k)
        g.coordinates[2] = (126, -86 + 35 * k)
        g.recalcBounds(t["glyf"])
        t["hmtx"][n] = (t["hmtx"][n][0], g.xMin)


def standalone(t, d):
    """Supply outlines for engines without the source fonts' decomposition lookups."""
    import unicodedata
    from io import BytesIO

    import uharfbuzz as hb
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    if d.latin not in ("Hoosha", "Nabz", "Ravaq"):
        return
    glyf = t["glyf"]
    metrics = t["hmtx"]
    if d.latin == "Hoosha":
        # A combining component must keep its zero advance in shaped words.
        # Expose a separate spacing copy for independently typed symbol codepoints.
        for c, base in list(t.getBestCmap().items()):
            if 0xFBB2 <= c <= 0xFBC0 and not metrics[base][0]:
                name = f"symbol{c:04X}"
                g = glyf[base]
                pen = TTGlyphPen(None)
                g.draw(TransformPen(pen, (1, 0, 0, 1, 55 - g.xMin, 0)), glyf)
                glyf[name] = pen.glyph()
                metrics[name] = (110 + g.xMax - g.xMin, 55)
                for sub in t["cmap"].tables:
                    if sub.isUnicode() and c in sub.cmap:
                        sub.cmap[c] = name
        for n in list(t.getGlyphOrder()):
            g = glyf[n]
            if g.isComposite() and any(
                glyf[c.glyphName].isComposite() for c in g.components
            ):
                from fontTools.pens.recordingPen import DecomposingRecordingPen

                rec = DecomposingRecordingPen(t.getGlyphSet())
                t.getGlyphSet()[n].draw(rec)
                pen = TTGlyphPen(None)
                rec.replay(pen)
                glyf[n] = pen.glyph()
        t["post"].formatType = 3
    else:
        stream = BytesIO()
        t.save(stream)
        font = hb.Font(hb.Face(stream.getvalue()))
        glyphset = t.getGlyphSet()
        from fontTools.pens.recordingPen import DecomposingRecordingPen

        for code, name in t.getBestCmap().items():
            if glyf[name].numberOfContours or not unicodedata.category(
                chr(code)
            ).startswith("L"):
                continue
            buf = hb.Buffer()
            buf.add_str(chr(code))
            buf.guess_segment_properties()
            hb.shape(font, buf)
            x = 0
            pen = TTGlyphPen(None)
            for info, pos in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
                ref = t.getGlyphName(info.codepoint)
                rec = DecomposingRecordingPen(glyphset)
                glyphset[ref].draw(rec)
                rec.replay(
                    TransformPen(pen, (1, 0, 0, 1, x + pos.x_offset, pos.y_offset))
                )
                x += pos.x_advance
            fallback = pen.glyph()
            assert fallback.numberOfContours > 0, name
            fallback.recalcBounds(glyf)
            glyf[name] = fallback
            metrics[name] = (x, fallback.xMin)
    for name in t.getGlyphOrder():
        glyf[name].recalcBounds(glyf)
