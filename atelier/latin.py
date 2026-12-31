"""Companion Latin drawn on the same stems, shoulders and counters as the Arabic."""

from .ink import polygon, box, dots, cap, merge, cut
from .arabic import glyph_name
from .numbers import Figures

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


class Latin(Figures):
    def __init__(self, style):
        super().__init__(style)
        self.h = max(style.A, 611)
        self.w = self.h * 0.788
        self.xh = max(self.s * 2.35 + 75, style.H * 1.08)
        self.little = self.w * 0.91
        self.s = min(157, style.s * 0.85)
        self.r = self.s / 2
        if self.a.body == "frame":
            self.cap = "flat"

    def bar(self, x, y, w):
        return box(x, y, w, self.s)

    def stem(self, x, y, h, term=False):
        s = self.s
        if term:
            return merge(box(x, y, s, h - s / 2 + 1), cap(x + s / 2, y + h, s, self.a.terminal))
        return box(x, y, s, h, s / 2 if self.round else 0)

    def upper(self, c):
        s, r, h, w = self.s, self.r, self.h, self.w
        y = h - r
        l, x = r, w - r
        mid = h * 0.50
        vert = self.stem
        bar = self.bar
        line = self.line
        ring = self.ring
        if c == "A":
            outer = w * 1.21
            right = outer - r
            if self.a.body in ["frame", "step"]:
                return merge(line((l, 0), (l, y), (x, y), (x, 0)), bar(l, mid - s * 0.68, w - s))
            if self.a.body in ["wide", "tech", "arch"] and not self.round:
                return merge(
                    line(
                        (l, r * 0.4), (l + 0.24 * outer, y), (right - 0.24 * outer, y), (right, r * 0.4)
                    ),
                    bar(l + 0.13 * outer, mid - s * 0.77, outer * 0.74 - s),
                )
            shell = merge(
                line(
                    (l, r if self.round else r * 0.43),
                    (outer * 0.50, y),
                    (right, r if self.round else r * 0.43),
                    join="round" if self.round else "bevel",
                ),
                box(outer * 0.21, h * 0.265, outer * 0.58, s * 0.83),
            )
            y0 = h * 0.265 + s * 0.83
            if s > h * 0.17:
                shell = cut(
                    shell,
                    polygon((outer * 0.5 - 51, y0), (outer * 0.5, y0 + 100), (outer * 0.5 + 51, y0)),
                )
            return shell
        if c == "B":
            return merge(
                vert(0, 0, h),
                ring(0, h * 0.439, w * 0.944, h * 0.561, 0.89),
                ring(0, 0, w, h * 0.568, 0.89),
            )
        if c == "C":
            return cut(ring(0, 0, w, h), box(w * 0.61, h * 0.31, w * 0.62, h * 0.38))
        if c == "D":
            return merge(vert(0, 0, h), ring(0, 0, w, h))
        if c in "EF":
            first = merge(vert(0, 0, h), bar(0, h - s, w), bar(0, mid - r, w * 0.79))
            return first if c == "F" else merge(first, bar(0, 0, w))
        if c == "G":
            return merge(
                self.upper("C"), vert(w - s, h * 0.24, h * 0.28), bar(w * 0.5, mid - s * 0.78, w * 0.5)
            )
        if c == "H":
            return merge(vert(0, 0, h, True), vert(w - s, 0, h, True), bar(r, mid - r, w - s))
        if c == "I":
            if self.a.press in ("ivy", "smile", "chip", "horizon"):
                return vert(0, 0, h, True)
            return merge(vert(w * 0.31 - r, 0, h), bar(0, 0, w * 0.62), bar(0, h - s, w * 0.62))
        if c == "J":
            stem = vert(w - s, h * 0.32, h * 0.68, True)
            return merge(cut(ring(0, 0, w, h * 0.68), box(-5, h * 0.34, w + 10, h)), stem)
        if c == "K":
            return merge(
                vert(0, 0, h, True), line((r, mid - r * 0.83), (x, y)), line((w * 0.40, mid), (x, r))
            )
        if c == "L":
            return merge(vert(0, 0, h, True), bar(0, 0, w * 0.88))
        if c == "M":
            x = w * 1.26 - r
            return line(
                (l, r if self.round else 0),
                (l, y),
                (w * 0.63, h * 0.36),
                (x, y),
                (x, r if self.round else 0),
                join="round" if self.round else "bevel",
            )
        if c == "N":
            return merge(vert(0, 0, h, True), vert(w - s, 0, h, True), line((l, y), (x, r), ratio=0.94))
        if c == "O":
            return ring(0, 0, w, h)
        if c in "PR":
            first = merge(vert(0, 0, h), ring(0, h * 0.34, w, h * 0.66, 0.95))
            return first if c == "P" else merge(first, line((w * 0.45, h * 0.405), (x, r)))
        if c == "Q":
            return merge(
                self.upper("O"), line((w * 0.54, h * 0.36), (w + s * 0.14, -r * 0.23), ratio=0.85)
            )
        if c == "S":
            if self.round:
                return line(
                    (x, h * 0.84),
                    (x, y, w * 0.5, y),
                    (l, y, l, h * 0.739),
                    (l, h * 0.574, w * 0.46, mid),
                    (x, h * 0.46, x, h * 0.244),
                    (x, r, w * 0.5, r),
                    (l, r, l, h * 0.183),
                )
            k = min(60, s * 0.49)
            return line(
                (w, y),
                (l + k, y),
                (l, y - k),
                (l, mid + k),
                (l + k, mid),
                (x - k, mid),
                (x, mid - k),
                (x, r + k),
                (x - k, r),
                (0, r),
                join="miter",
            )
        if c == "T":
            return merge(vert(w / 2 - r, 0, h), bar(0, h - s, w))
        if c == "U":
            if self.round:
                return line((l, y), (l, h * 0.297), (l, r, w * 0.5, r), (x, r, x, h * 0.297), (x, y))
            k = 0 if self.a.body in ["step", "frame"] else 79
            return line((l, h), (l, r + k), (l + k, r), (x - k, r), (x, r + k), (x, h), join="miter")
        if c == "V":
            return line(
                (l, y), (w * 0.52, r), (w * 1.04 - r, y), join="round" if self.round else "bevel"
            )
        if c == "W":
            return self.upper("M").transform(1, 0, 0, -1, 0, h)
        if c == "X":
            return merge(line((l, y), (x, r)), line((l, r), (x, y)))
        if c == "Y":
            return merge(line((l, y), (w * 0.5, mid), (x, y)), vert(w / 2 - r, 0, mid))
        if c == "Z":
            return line((0, y), (x, y), (l, r), (w, r), join="round" if self.round else "bevel")
        raise ValueError(c)

    def lower(self, c):
        a, s, r, H, w, h = self.a, self.s, self.r, self.h, self.little, self.xh
        vert, bar, line, ring = self.stem, self.bar, self.line, self.ring
        x = w - r
        y = h - r
        extension = 202
        if c in "abdpqgo":
            bowl = ring(0, 0, w, h, 0.96)
            if c == "o":
                return bowl
            if c == "g":
                if self.round:
                    tail = line(
                        (x, y),
                        (x, -37),
                        (x, -extension + r, w * 0.54, -extension + r),
                        (r * 1.26, -extension + r),
                        ratio=0.83,
                    )
                else:
                    tail = line((x, h), (x, -extension + r), (w * 0.12, -extension + r), ratio=0.83)
                return merge(bowl, tail)
            t = H if c in "bd" else h
            down = extension if c in "pq" else 0
            return merge(bowl, vert(0 if c in "bp" else w - s, -down, t + down, True))
        if c in "ce":
            if c == "c":
                return cut(ring(0, 0, w, h, 0.94), box(w * 0.56, h * 0.322, w * 0.53, h * 0.356))
            return merge(
                cut(ring(0, 0, w, h, 0.77), box(w * 0.62, h * 0.189, w * 0.55, h * 0.269)),
                box(s * 0.42, h * 0.45, w - s * 0.42, s * 0.65),
            )
        if c == "f":
            return merge(
                vert(w * 0.24, 0, H - s * 0.52), bar(w * 0.24, H - s, w * 0.58), bar(0, h - s, w * 0.8)
            )
        if c in "ij":
            point = dots(a.d.dots, 1, 0, h + 50, s, s)
            dotstem = vert(0, 0, h)
            if c == "j":
                dotstem = merge(dotstem, line((r, s), (r, -extension + r), (-s, -extension + r)))
            return merge(dotstem, point)
        if c == "k":
            return merge(
                vert(0, 0, H, True),
                line((s * 0.67, h * 0.41), (x, y)),
                line((w * 0.44, h * 0.51), (x, r)),
            )
        if c == "l":
            return vert(0, 0, H, True)
        if c in "mnhru":
            w = max(w, s * 2.12 + 97)
            if c == "m":
                w *= 0.876
            left = vert(0, 0, H if c == "h" else h, True)
            if self.round:
                shoulder = line(
                    (r, r), (r, h * 0.54), (r, y, w * 0.5, y), (w - r, y, w - r, h * 0.54), (w - r, r)
                )
            elif self.a.angled:
                shoulder = line(
                    (r, 0),
                    (r, y - 55),
                    (r + 55, y),
                    (w - r - 55, y),
                    (w - r, y - 55),
                    (w - r, 0),
                    join="miter",
                )
            else:
                shoulder = line((r, 0), (r, y), (w - r, y), (w - r, 0), join="miter")
            if c == "m":
                return merge(left, shoulder, shoulder.transform(1, 0, 0, 1, w - s, 0))
            if c == "u":
                return merge(left, shoulder).transform(-1, 0, 0, -1, w, h)
            if c == "r":
                return merge(left, cut(shoulder, box(w * 0.77 - s * 0.22, -20, w, h + 55)))
            return merge(left, shoulder)
        if c == "t":
            return merge(
                vert(w * 0.25, 0, H * 0.92, True), bar(0, h - s, w * 0.83), bar(w * 0.25, 0, w * 0.6)
            )
        if c == "y":
            outer = w * 1.04
            return merge(
                line((outer - r, y), (outer * 0.21, -extension + r)),
                line((r, y), (outer * 0.51, r * 0.9)),
            )
        return self.upper(c.upper()).transform(0.94, 0, 0, h / H, 0, 0)

    def alphabet(self, f):
        for c in LETTERS:
            p = self.upper(c) if c.isupper() else self.lower(c)
            width = round((p.bounds[2] - p.bounds[0] + self.g * 2) * self.a.width)
            f.put(glyph_name(c), *self.warp(p, width), c)
        for x, following in [
            ("A", "VWTY"),
            ("L", "TYV"),
            ("V", "Aaeo"),
            ("T", "oaeu"),
            ("Y", "Aaeo"),
            ("P", "Aa"),
            ("W", "A"),
        ]:
            for y in following:
                f.kern.append(f"pos {glyph_name(x)} {glyph_name(y)} -{round(self.g * 0.87)};")
