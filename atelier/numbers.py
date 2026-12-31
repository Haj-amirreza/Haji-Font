"""Three separately encoded numeral sets and punctuation for the constructed families."""

from .ink import box, circle, cut, dots, merge, stroke
from .arabic import glyph_name
from math import sin, cos, pi


class Figures:
    def __init__(self, style):
        self.a = style
        self.s = min(style.s * 0.92, 148)
        self.r = self.s / 2
        self.h = max(575, style.A * 0.92)
        self.w = self.h * 0.751
        self.round = style.soft
        self.cap = "round" if self.round else "flat"
        self.join = style.join
        self.g = style.gap + 4

    def warp(self, p, advance):
        if not len(p):
            return p, advance
        x, y, x1, y1 = p.bounds
        mid = (x + x1) * 0.5
        return p.transform(
            self.a.width, 0, self.a.slant, 1, advance / 2 - mid * self.a.width, 0
        ), advance

    def line(self, *pts, ratio=1, cap=None, join=None):
        return stroke(pts, self.s * ratio, cap or self.cap, join or self.join)

    def ring(self, x, y, w, h, weight=1):
        r = min(w, h) * (0.5 if self.round else 0.32 if self.a.angled else 0.12)
        knee = self.a.angled
        a = min(self.s * weight, (min(w, h) - 64) / 2)
        return cut(
            box(x, y, w, h, r, knee), box(x + a, y + a, w - 2 * a, h - 2 * a, max(0, r - a * 0.53), knee)
        )

    def arabic(self, n, fa):
        s, r, h, w = self.s, self.r, self.h, self.w
        y = h - r
        arm = h * 0.64
        if n == 0:
            # The empty Persian counter and the solid Arabic zero must not be collapsed.
            k = 125 + s * 1.13
            if fa:
                return self.ring(0, (h - k) * 0.5, k, k, 0.56)
            return dots(
                "diamond" if self.a.angled else "disc", 1, 0, h * 0.46, s * 1.2 + 26, s * 1.2 + 26
            )
        if n == 1:
            if self.a.press in ("wire", "circuit", "window", "tower"):
                return box(0, 0, s, h)
            return self.line((r, y if self.round else h), (r + s * 0.34, r if self.round else 0))
        if n in (2, 3):
            z = max(h * 0.325, s + 55)
            step = s + max(55, 100 - s * 0.26)
            end = r + step * (n - 1)
            leg = self.line((r, y), (r, z), (r + s * 0.27, r if self.round else 0))
            if self.round:
                head = self.line((r, z * 1.46), (end, z * 1.42, end, y))
            else:
                head = self.line(
                    (r, arm), (end - r * 0.62, arm), (end, arm + r * 0.62), (end, h), cap="flat"
                )
            if n == 3:
                return merge(leg, head, self.line((r + step, arm), (r + step, y)))
            return merge(leg, head)
        if n == 4:
            if not fa:
                return self.line(
                    (w * 0.88, y),
                    (r, h * 0.75),
                    (w * 0.48, h * 0.56),
                    (r, h * 0.34),
                    (w - r, r),
                    ratio=0.89,
                )
            # A Persian open curl, distinct from the three upright teeth of ۳.
            stem = self.line((r, y), (r, h * 0.60), (r + s * 0.32, r if self.round else 0))
            curl = self.line(
                (w - r, h * 0.81),
                (w * 0.48, h * 1.04, w * 0.37, h * 0.71),
                (w * 0.29, h * 0.45, w - r, h * 0.52),
                ratio=0.81,
            )
            return merge(stem, curl, self.line((r, h * 0.51), (w * 0.63, h * 0.51), ratio=0.85))
        if n == 5:
            if not fa:
                return self.ring(0, h * 0.095, w, h * 0.79, 1)
            left = self.line(
                (w * 0.47, y),
                (r, h * 0.58),
                (r, h * 0.23),
                (w * 0.25, r),
                (w * 0.5, h * 0.31),
                ratio=0.8,
            )
            return merge(left, left.transform(-1, 0, 0, 1, w, 0))
        if n == 6:
            if not fa:
                return self.line((r, y), (w - r, y), (w - r, r))
            return self.line(
                (w * 0.61, y),
                (r, y, r, h * 0.69),
                (r, h * 0.48, w - r, h * 0.57),
                (w * 0.63, h * 0.23),
                (r, r),
                ratio=0.88,
            )
        if n in (7, 8):
            a = max(w, 3.82 * s)
            p = self.line(
                (r, h - r if self.round else h - 14),
                (a * 0.50, r if self.round else r * 1.54),
                (a - r, h - r if self.round else h - 14),
                ratio=0.95,
            )
            return p if n == 7 else p.transform(1, 0, 0, -1, 0, h)
        k = max(2 * s + 60, h * 0.57)
        return merge(
            self.ring(0, h - k, w, k, 0.88),
            self.line((w - r, y * 0.76), (w - r, r if self.round else 0)),
        )

    def european(self, n):
        _s, r, h, w = self.s, self.r, self.h, self.w
        top = h - r
        h * 0.5
        l, x = r, w - r
        if n == 0:
            return self.ring(0, 0, w, h)
        if n == 1:
            return merge(
                self.line((l, h * 0.72), (w * 0.56, top), (w * 0.56, r)),
                self.line((0, r), (w, r), cap="flat"),
            )
        if n == 2:
            return self.line(
                (l, h * 0.71),
                (l, top, w * 0.48, top),
                (x, top, x, h * 0.69),
                (x, h * 0.57, l, r * 1.46),
                (l, r),
                (x, r),
                ratio=0.92,
            )
        if n == 3:
            return self.line(
                (l, top),
                (x, top),
                (w * 0.54, h * 0.58),
                (x, h * 0.58, x, h * 0.32),
                (x, r, w * 0.55, r),
                (l, r),
                ratio=0.89,
            )
        if n == 4:
            return merge(
                self.line(
                    (x - 12, r), (x - 12, top), (w * 0.61, top), (l, h * 0.36), (w, h * 0.36), ratio=0.83
                )
            )
        if n == 5:
            return self.line(
                (x, top),
                (l, top),
                (l, h * 0.56),
                (x, h * 0.62, x, h * 0.32),
                (x, r, w * 0.55, r),
                (l, r),
                ratio=0.9,
            )
        if n in (6, 9):
            p = merge(
                self.ring(0, 0, w, h * 0.60, 0.84),
                self.line((l, h * 0.33), (l, top, w * 0.7, top), (x, top), ratio=0.91),
            )
            return p if n == 6 else p.transform(-1, 0, 0, -1, w, h)
        if n == 7:
            return self.line((8, top), (x, top), (w * 0.32, r), ratio=0.96)
        return merge(
            self.ring(0, 0, w, h * 0.572, 0.77), self.ring(11, h * 0.435, w - 22, h * 0.565, 0.77)
        )

    def figures(self, f):
        tab = []
        for start in (48, 0x0660, 0x06F0):
            for n in range(10):
                c = chr(start + n)
                name = glyph_name(c)
                p = self.european(n) if start == 48 else self.arabic(n, start == 0x06F0)
                advance = round((p.bounds[2] - p.bounds[0] + self.g * 2) * self.a.width)
                tab.append((c, name, p))
                f.put(name, *self.warp(p, advance), c)
                if start == 48:
                    f.alts["ss03"][name] = glyph_name(chr(0x06F0 + n))
        full = max(f.widths[n] for _, n, p in tab)
        for c, name, p in tab:
            f.put(name + ".tnum", *self.warp(p, full))
            f.alts["tnum"][name] = name + ".tnum"

    def punctuation(self, f):
        h, r, s, w = self.h, self.r, self.s, self.w
        b = h * 0.41
        z = max(72, s)
        mark = dots("disc" if self.round else "tile", 1, 0, 0, z, z)
        comma = merge(mark, self.line((z * 0.8, z * 0.53), (z * 0.51, -25, z * 0.07, -74), ratio=0.42))
        arab = comma.transform(-1, 0, 0, -1, z, 31)
        colon = merge(mark, mark.transform(1, 0, 0, 1, 0, h * 0.43))
        bang = merge(mark, box(0, z + 54, z, h - z - 54, z / 2 if self.round else 0))
        query = merge(
            self.line(
                (0, h * 0.77),
                (0, h - r * 0.6, w * 0.42, h - r * 0.6),
                (0.82 * w, h - r * 0.6, 0.82 * w, h * 0.695),
                (0.82 * w, h * 0.58, 0.39 * w, h * 0.41),
                (0.39 * w, z + 49),
                ratio=0.81,
            ),
            mark.transform(1, 0, 0, 1, 0.39 * w - z / 2, 0),
        )
        slash = self.line((0, -37), (w * 0.78, h + 36), ratio=0.63)
        plus = merge(box(0, b - s * 0.35, w, s * 0.7), box(w * 0.5 - s * 0.35, b - w * 0.5, s * 0.7, w))
        quote = self.line((0, h * 0.74), (0, h), ratio=0.64)
        quotes = merge(quote, quote.transform(1, 0, 0, 1, s + 35, 0))
        paren = self.line((164, h + 66), (0, h * 0.73, 0, b), (0, 60, 164, -125), ratio=0.6)
        bracket = self.line((168, h + 49), (4, h + 49), (4, -114), (168, -114), ratio=0.61)
        chevron = self.line((151, b + 161), (4, b), (151, b - 161), ratio=0.68)
        brace = self.line(
            (141, h + 38),
            (46, h + 11),
            (46, b + 48),
            (0, b),
            (46, b - 48),
            (46, -96),
            (141, -118),
            ratio=0.6,
        )
        guillemet = merge(chevron, chevron.transform(1, 0, 0, 1, 182, 0))
        pieces = {
            ".": mark,
            ",": comma,
            "،": arab,
            ":": colon,
            ";": merge(comma, mark.transform(1, 0, 0, 1, 0, h * 0.44)),
            "؛": merge(mark, arab.transform(1, 0, 0, 1, 0, h * 0.51)),
            "!": bang,
            "?": query,
            "؟": query.transform(-1, 0, 0, 1, w, 0),
            "/": slash,
            "\\": slash.transform(-1, 0, 0, 1, w, 0),
            "+": plus,
            "×": plus.transform(0.71, 0.71, -0.71, 0.71, w * 0.5, -h * 0.17),
            "'": quote,
            '"': quotes,
            "-": box(0, b - s * 0.24, w * 0.80, s * 0.5),
            "_": box(0, -131, w, 49),
            "|": box(0, -50, 50, h + 100),
            "=": merge(box(0, b + 49, w, s * 0.54), box(0, b - 72 - s * 0.54, w, s * 0.54)),
            "…": merge(
                mark, mark.transform(1, 0, 0, 1, z * 1.65, 0), mark.transform(1, 0, 0, 1, z * 3.30, 0)
            ),
            "–": box(0, b - s * 0.25, w, s * 0.5),
            "—": box(0, b - s * 0.25, w * 1.6, s * 0.5),
            "•": circle(0, b, 102),
            "٫": comma,
            "٬": arab.transform(1, 0, 0, 1, 0, h * 0.63),
            "·": mark.transform(1, 0, 0, 1, 0, b),
        }
        for first, second, p in [
            ("(", ")", paren),
            ("[", "]", bracket),
            ("{", "}", brace),
            ("«", "»", guillemet),
            ("<", ">", chevron),
        ]:
            pieces[first] = p
            pieces[second] = p.transform(-1, 0, 0, 1, 185, 0)
        pct = self.ring(-69, h - 219, 214, 214, 0.47)
        percent = merge(pct, pct.transform(1, 0, 0, 1, w * 0.84, -h + 219), slash)
        pieces["%"] = pieces["٪"] = percent
        star = merge(
            *(
                box(-27, -160, 54, 320).transform(
                    cos(i * pi / 3), sin(i * pi / 3), -sin(i * pi / 3), cos(i * pi / 3), 0, h * 0.76
                )
                for i in range(3)
            )
        )
        pieces["*"] = star
        hashpath = merge(
            *(box(x, 0, s * 0.55, h).transform(1, 0, 0.12, 1, 0, 0) for x in [51, w * 0.55]),
            *(box(0, y, w, s * 0.56) for y in [h * 0.26, h * 0.61]),
        )
        pieces["#"] = hashpath
        pieces["~"] = stroke([(0, b), (w * 0.3, b + 142, w * 0.7, b - 136, w, b)], s * 0.65)
        pieces["^"] = chevron.transform(0, -1, 1, 0, 0, h)
        pieces["@"] = merge(
            self.ring(0, -52, h + 82, h + 82, 0.47),
            self.ring(h * 0.29, h * 0.18, h * 0.52, h * 0.54, 0.45),
            box(h * 0.68, h * 0.20, h * 0.36, s * 0.5),
        )
        pieces["&"] = merge(
            self.ring(w * 0.21, b, w * 0.63, h - b, 0.68),
            self.ring(0, 0, w * 0.91, b + 60, 0.6),
            self.line((w * 0.23, h * 0.66), (w + 0.33 * s, r), ratio=0.64),
        )
        pieces["$"] = merge(
            self.line((w, h - r), (0, h - r), (0, h / 2), (w, h / 2), (w, r), (0, r), ratio=0.68),
            box(w * 0.47, -50, s * 0.42, h + 100),
        )
        pieces["`"] = quote.transform(1, 0, -0.25, 1, 0, 0)
        pieces["÷"] = merge(
            box(0, b - s * 0.26, w, s * 0.52), circle(w / 2, b + 141, 49), circle(w / 2, b - 141, 49)
        )
        for c, p in pieces.items():
            width = (p.bounds[2] - p.bounds[0] + self.g * 2) * self.a.width
            f.put(glyph_name(c), *self.warp(p, round(width)), c)
        for c, equivalent in zip("“”‘’−", "\"\"''-"):
            f.cmap[ord(c)] = f.cmap[ord(equivalent)]
