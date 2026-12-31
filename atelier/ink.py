"""Geometry in design units. Curves are constructed before converting to TrueType."""

from pathops import Path, PathOp, LineCap, LineJoin, op
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen


def draw_path(points, close=False):
    path = Path()
    for i, p in enumerate(points):
        if i == 0:
            path.moveTo(*p)
        elif len(p) == 2:
            path.lineTo(*p)
        elif len(p) == 4:
            path.quadTo(*p)
        else:
            path.cubicTo(*p)
    if close:
        path.close()
    return path


def polygon(*points):
    p = draw_path(points, True)
    if not p.clockwise:
        p.reverse()
    return p


def stroke(points, width, cap="flat", join="round", closed=False):
    path = draw_path(points, closed)
    caps = {"flat": LineCap.BUTT_CAP, "round": LineCap.ROUND_CAP, "square": LineCap.SQUARE_CAP}
    joins = {"round": LineJoin.ROUND_JOIN, "bevel": LineJoin.BEVEL_JOIN, "miter": LineJoin.MITER_JOIN}
    path.stroke(width, caps[cap], joins[join], 2.2)
    path.convertConicsToQuads(0.35)
    return path


def combine(a, b, operation=PathOp.UNION):
    if not len(a):
        return b if operation == PathOp.UNION else a
    if not len(b):
        return a
    return op(a, b, operation, clockwise=True)


def merge(*paths):
    result = Path()
    for piece in paths:
        result = combine(result, piece)
    return result


def cut(a, b):
    return combine(a, b, PathOp.DIFFERENCE)


def box(x, y, w, h, r=0, chamfer=False):
    r = max(0, min(w / 2, h / 2, r))
    if r < 1:
        return polygon((x, y), (x, y + h), (x + w, y + h), (x + w, y))
    right = x + w
    top = y + h
    if chamfer:
        return polygon(
            (x, y + r),
            (x, top - r),
            (x + r, top),
            (right - r, top),
            (right, top - r),
            (right, y + r),
            (right - r, y),
            (x + r, y),
        )
    k = 0.55228475 * r
    return polygon(
        (x, y + r),
        (x, top - r),
        (x, top - r + k, x + r - k, top, x + r, top),
        (right - r, top),
        (right - r + k, top, right, top - r + k, right, top - r),
        (right, y + r),
        (right, y + r - k, right - r + k, y, right - r, y),
        (x + r, y),
        (x + r - k, y, x, y + r - k, x, y + r),
    )


def circle(x, y, r):
    return box(x - r, y - r, 2 * r, 2 * r, r)


def glyph_for(path, err=0.8):
    pen = TTGlyphPen(None)
    if len(path):
        path.convertConicsToQuads(0.5)
        path.simplify(clockwise=True)
        path.draw(Cu2QuPen(pen, max_err=err, reverse_direction=False))
    return pen.glyph()


def dot_shape(style, x, y, w, h):
    """One mark in an exact bounding rectangle, including optional internal counter."""

    def outline(*coords):
        return polygon(
            *[tuple((x + w * v if i % 2 == 0 else y + h * v) for i, v in enumerate(p)) for p in coords]
        )

    if style in ("diamond", "lozenge"):
        if style == "lozenge":
            y += h * 0.09
            h *= 0.82
        return outline((0, 0.5), (0.5, 1), (1, 0.5), (0.5, 0))
    if style in ("cut", "tile"):
        return box(x, y, w, h, min(w, h) * (0.25 if style == "cut" else 0.135), True)
    if style == "slash":
        return outline((0, 0), (0.27, 1), (1, 1), (0.73, 0))
    if style == "triangle":
        return outline((0, 0), (0.5, 1), (1, 0))
    if style == "flag":
        return outline((0, 0.08), (0, 1), (1, 0.54))
    if style == "leaf":
        return outline((0, 0), (0, 1, 1, 1), (1, 0, 0, 0))
    if style == "seed":
        return outline(
            (0, 0.41), (0, 0.88, 0.4, 1, 0.96, 1), (1, 0.6, 1, 0, 0.45, 0), (0.16, 0, 0, 0.12, 0, 0.41)
        )
    if style == "drop":
        return outline(
            (0.78, 1),
            (0.84, 0.8, 1, 0.66, 1, 0.42),
            (1, -0.13, 0, -0.13, 0, 0.42),
            (0, 0.63, 0.28, 0.82, 0.78, 1),
        )
    if style == "ring":
        return cut(
            box(x, y, w, h, 0.5 * min(w, h)),
            box(x + w * 0.322, y + h * 0.322, w * 0.356, h * 0.356, 0.5 * min(w, h)),
        )
    if style in ("disc", "arch", "bar", "wave"):
        return box(x, y, w, h, 0.5 * min(w, h))
    if style == "block":
        return outline((0, 0), (0.08, 0.88), (0.25, 1), (1, 1), (0.91, 0.1), (0.82, 0))
    if style == "stitch":
        return outline((0, 0.11), (0.1, 1), (0.9, 0.89), (1, 0))
    return box(x, y, w, h)


def dots(style, count, x, y, w, h, below=False):
    """Redraw the whole group, not merely the bounding box of every dot."""
    if count == 1:
        return dot_shape(style, x, y, w, h)
    if count == 2:
        if style == "bar":
            return box(x, y + h * 0.12, w, h * 0.76, h * 0.21)
        if style in ("block", "stitch"):
            point = 0.46 if style == "block" else 0.28
            return polygon(
                (x, y),
                (x + w * 0.065, y + h),
                (x + w * 0.47, y + h),
                (x + w * 0.475, y + h * (1 - point)),
                (x + w * 0.56, y + h),
                (x + w, y + h),
                (x + w * 0.93, y),
                (x + w * 0.53, y),
                (x + w * 0.53, y + h * point),
                (x + w * 0.43, y),
            )
        if style in ("arch", "wave"):
            q = 1 if style == "arch" else -1
            return stroke(
                [
                    (x + h * 0.27, y + h * (0.5 - q * 0.19)),
                    (x + w * 0.5, y + h * (0.5 + q * 0.56), x + w - h * 0.27, y + h * (0.5 - q * 0.19)),
                ],
                h * 0.61,
                "round",
            )
        d = 0.454 * w if style not in ("diamond", "lozenge") else 0.483 * w
        return merge(dot_shape(style, x, y, d, h), dot_shape(style, x + w - d, y, d, h))
    d = h * 0.47
    return merge(
        dots(style, 2, x, y + h - d if below else y, w, d, below),
        dot_shape(style, x + 0.285 * w, y if below else y + h - d, 0.43 * w, d),
    )


def cap(x, y, w, style, direction=1):
    """Upper terminal; the shaft ends at y-w/2."""
    r = w / 2
    if style == "ball":
        return circle(x, y - r, r)
    if style == "slab":
        return box(x - r * 1.21, y - w * 0.62, w * 1.21, w * 0.62)
    if style in ["slash", "beak", "peak", "needle"]:
        if style == "peak":
            return polygon(
                (x - r, y - w * 0.63),
                (x - r, y - r * 0.72),
                (x, y),
                (x + r, y - r * 0.72),
                (x + r, y - w * 0.63),
            )
        a = direction * r
        return polygon((x - a, y - w * 0.62), (x - a, y - 0.37 * w), (x + a, y), (x + a, y - w * 0.62))
    return box(x - r, y - w * 0.6, w, w * 0.6, w * 0.18 if style == "bevel" else 0, True)
