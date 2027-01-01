"""Re-cut Persian point groups on the original mark attachment boxes."""

import re

from .ink import Path, dots, glyph_for

AXES = {
    "72": {"DSTY": 2.45},
    "08": {"DSTY": 1.28},
    "15": {"wdth": 104},
    "27": {"DSTY": 1.28, "KSHD": 106},
    "39": {"DSTY": 0.85, "KSHD": 118},
    "41": {"DSTY": 2.25, "KSHD": 104},
}

# Position of the third dot is independent of the final placement of a mark.
DOT_IDS = {
    "Mikhak": {"uniE000": 1, "uniE001": 2, "uniE002": -3, "uniE003": 3},
    "Arad": {
        "symboldotaccentmod-arab": 1,
        "symboldotbelowmod-arab": 1,
        "symboltwodotsabovemod-arab": 2,
        "symboltwodotsbelowmod-arab": 2,
        "symbolthreedotsabovemod-arab": 3,
        "symbolthreedotspointingdownwardsbelowmod-arab": -3,
    },
    "firjar": {f"uniFBB{i}": n for i, n in enumerate((1, 1, 2, 2, 3, 3, -3, -3), start=2)},
}
COMMON = re.compile(
    r"^(dot|twodotshorizontal|threedotsup|threedotsdown)(above|below|center)[_.]?ar(\.(alt|small|yeh))?$"
)
URDU = re.compile(r"^(OneDot|TwoDots|ThreeDotsUp|ThreeDotsDown)(Above|Below|Encl)(T|Alt)?(NS|YB)$")


def dot_code(key, glyph):
    if key in DOT_IDS:
        return DOT_IDS[key].get(glyph, 0)
    match = COMMON.match(glyph.lower())
    if match:
        return {"dot": 1, "twodotshorizontal": 2, "threedotsup": 3, "threedotsdown": -3}[match[1]]
    if key == "notonastaliqurdu":
        match = URDU.match(glyph)
        if match:
            return {"OneDot": 1, "TwoDots": 2, "ThreeDotsUp": 3, "ThreeDotsDown": -3}[match[1]]
    if key == "kufam" and glyph == "dotar":
        return 1
    return 0


def outline(t, glyph):
    pen = Path()
    t["glyf"][glyph].draw(pen.getPen(t.getGlyphSet()), t["glyf"])
    return pen


def cut_embedded(t, d):
    # Beiruti contains flattened contours instead of reusing its point glyphs.
    # Match their actual dimensions and direction, not all small contours.
    glyf = t["glyf"]
    probes = {i for i in ("uni0628", "uni062A", "uni062B", "uni067E", "uni0646") if i in glyf}
    sizes = []
    for name in probes:
        for path in outline(t, name).contours:
            x, y, u, v = path.bounds
            if u - x < 220 and v - y < 220 and path.clockwise:
                sizes.append((u - x, v - y))
    changed = 0
    for name in t.getGlyphOrder():
        if not name.startswith(("uni06", "uniFE", "uniFB")) or glyf[name].numberOfContours < 2:
            continue
        original = outline(t, name)
        replacement = Path()
        count = 0
        for path in original.contours:
            x, y, u, v = path.bounds
            if path.clockwise and any(abs(u - x - w) < 2 and abs(v - y - h) < 2 for w, h in sizes):
                size = min(v - y, (u - x) * 1.12)
                path = dots(d.dots, 1, (x + u - size) / 2, (y + v - size) / 2, size, size)
                count += 1
            replacement.addPath(path)
        if count:
            glyf[name] = glyph_for(replacement)
            changed += 1
    return changed


def replace_points(t, d):
    glyphs = t["glyf"]
    boxes = {}
    for name in t.getGlyphOrder():
        code = dot_code(d.base, name)
        if code:
            g = glyphs[name]
            # Read all bounds before modifying components (some are nested).
            if g.numberOfContours:
                g.recalcBounds(glyphs)
                boxes[name] = (code, g.xMin, g.yMin, g.xMax - g.xMin, g.yMax - g.yMin)
    for name, (code, x, y, w, h) in boxes.items():
        # Broaden headline and play points, preserve clearance in stacked writing.
        sx, sy = {
            "headline": (1.03, 1.04),
            "claw": (0.96, 1.0),
            "bubble": (1.04, 1.03),
            "quill": (1.02, 0.94),
            "archway": (0.94, 0.94),
            "play": (1.08, 1.0),
            "ink": (0.93, 0.94),
            "rise": (1.05, 1.05),
            "gold": (0.96, 0.96),
        }.get(d.accent, (1, 1))
        glyphs[name] = glyph_for(
            dots(
                d.dots,
                abs(code),
                x - w * (sx - 1) * 0.5,
                y - h * (sy - 1) * 0.5,
                w * sx,
                h * sy,
                code < 0,
            )
        )
    changed = len(boxes)
    if d.base == "beiruti":
        changed += cut_embedded(t, d)
    if not changed:
        raise ValueError(f"No points found for {d.id}")
    return changed
