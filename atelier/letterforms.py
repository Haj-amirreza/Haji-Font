"""Display and text studies for the uploaded references."""

import csv
import json
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import ots
from fontTools.ttLib import TTFont

from .arabic import ABOVE, Arabic
from .audit import AR, EN, FA, inspect_font, shape
from .builder import Foundry
from .bundle import pack
from .derivatives import render_face
from .ink import box, cut, dots, merge, polygon, stroke
from .model import ROOT, Direction
from .sign_details import poster, standalone
from .sources import SOURCES

OUT = Path("build/letterforms")
WEB = Path("docs/letterforms")


def directions():
    with open("sources/letterforms/directions.csv", encoding="utf8") as f:
        for row in csv.DictReader(f):
            for k in ("start", "end", "width", "height", "lean"):
                row[k] = int(row[k])
            yield Direction(**row)


SERIES = tuple(directions())


class Signs(Arabic):
    def __init__(self, d, w):
        super().__init__(d, w)
        self.gap = {
            "brick": 27,
            "edge": 47,
            "link": 34,
            "sprout": 51,
            "autumn": 34,
        }.get(self.press, 40)
        if self.press == "brick":
            self.diameter = round(0.73 * self.s)
            self.A += 65
        if self.press == "autumn":
            self.diameter = round(0.78 * self.s)
            self.T += 28

    def draw_points(self, style, n, x, y, w, h, down):
        if style != self.d.dots:
            return dots(style, n, x, y, w, h, down)

        # Unit-space point clusters. Retain the original attachment boxes.
        def cluster(*points):
            return polygon(*points).transform(
                w, 0, 0, -h if down else h, x, y + h if down else y
            )

        if self.press == "autumn":
            if n == 1:
                return cluster((0, 0), (0.04, 1), (1, 0.91), (0.96, 0.18))
            blocks = merge(
                *(
                    cluster((i, 0), (i + 0.04, 0.68), (i + 0.49, 0.62), (i + 0.46, 0))
                    for i in [0, 0.54]
                )
            )
            return (
                blocks
                if n == 2
                else cluster(
                    (0, 0),
                    (0.09, 0.64),
                    (0.58, 0.64),
                    (0.8, 0.96),
                    (1, 0.46),
                    (0.94, 0.03),
                )
            )
        if self.press in ("column", "link", "carpet") and n == 3:
            return cluster(
                (0, 0),
                (0, 0.48),
                (0.58, 0.88 if self.press == "carpet" else 0.48),
                (0.58, 0.91),
                (1, 0.91),
                (1, 0),
            )
        if self.press in ("carpet", "link") and n == 1:
            return box(x, y, w, h)
        if self.press == "carpet" and n == 2:
            return box(x, y + h * 0.09, w, h * 0.78)
        if self.press == "sprout":
            upper = cluster(
                (0, 0),
                (0.18, 0.63, 0.74, 0.66),
                (1, 0.64, 1, 0.28),
                (0.99, 0.06),
                (0.62, 0.16, 0.0, 0),
            )
            if n == 1:
                return dots("leaf", n, x, y, w, h, down)
            if n == 2:
                return upper
            return cluster(
                (0, 0),
                (0, 0.61, 0.8, 0.55),
                (1, 0.56, 1, 0.3),
                (1, -0.17, 0.65, -0.27),
                (0.38, -0.31, 0.39, -0.06),
                (0.78, -0.06, 0.81, 0.11),
                (0.37, 0.14, 0, 0),
            )
        return dots(style, n, x, y, w, h, down)

    def post(self, x, y0, top, terminal=None, width=None):
        w = width or self.s
        a, b = x - w / 2, x + w / 2
        if top - y0 > w * 0.5 and self.press in ("edge", "autumn", "sprout"):
            p = {
                "edge": [(a, top - w * 0.18), (a + w * 0.18, top), (b, top)],
                "autumn": [(a, top + w * 0.06), (b, top - w * 0.045)],
                "sprout": [(a, top - w * 0.49), (a, top, b, top), (b, top - w * 0.35)],
            }[self.press]
            self.add(polygon((a, y0), *p, (b, y0)))
        else:
            super().post(x, y0, top, terminal, width)

    def make_beh(self):
        if (
            self.press not in ("sprout", "autumn", "carpet", "column", "link")
            or not self.L
        ):
            return super().make_beh()
        # Curve the advance from the lane up to the first tooth.
        w = super().make_beh()
        if not self.R:
            x = self.parts[0].bounds[2] - self.r
            self.parts.pop(0)
            radius = min(x * 0.71, self.r * 0.85)
            self.parts[0] = cut(
                self.parts[0], box(x - self.r - 1, -1, self.s + 2, self.r + radius + 1)
            )
            self.line(
                (-10, self.r),
                (x - radius, self.r),
                (x, self.r, x, self.r + radius),
                (x, self.T - self.r * 0.48),
                join="round",
            )
        return w

    make_nun = make_yeh = make_beh

    def set_dot(self, n, x, edge, below=False):
        if self.press == "sprout" and n == 3:
            edge += (-1 if below else 1) * self.diameter * 0.56
        super().set_dot(n, x, edge, below)

    def make_alef(self):
        w = super().make_alef()
        if self.press == "brick" and self.ch == "ا":
            s = self.s
            curl = stroke(
                [
                    (0, 0),
                    (0.05, 0.46, 0.88, 0.39, 0.69, 0.89),
                    (0.53, 1.26, 0.15, 0.87, 0.42, 0.71),
                ],
                0.09,
                "round",
            )
            self.parts[0] = cut(
                self.parts[0], curl.transform(s, 0, 0, s, 0, self.A - s * 1.72)
            )
        return w

    def make_reh(self):
        if self.press not in ("sprout", "carpet", "column", "autumn", "edge"):
            return super().make_reh()
        r, s = self.r, self.s
        y = -self.low + r
        x = {"carpet": 440, "edge": 245, "column": 237, "sprout": 358, "autumn": 310}[
            self.press
        ]
        self.post(x, r, self.T)
        if self.press == "edge":
            self.line(
                (x, s), (x, y + s * 0.68), (x - s * 0.68, y), (0, y), join="miter"
            )
        elif self.press == "carpet":
            self.line((x, s), (x, -30, x * 0.78, -59), (10, y))
        else:
            self.line((x, s), (x, y * 0.62, x * 0.6, y), (r * 0.34, y - r * 0.2))
        if self.R:
            self.base(x, x + r + 10)
        self.set_dot(ABOVE.get(self.ch, 0), x - r * 0.26, self.T)
        self.diacritic(self.ch, x * 0.5, self.T)
        return x + r

    def make_waw(self):
        if self.press not in ("sprout", "column"):
            return super().make_waw()
        w = self.main_ring
        x = w - self.r
        self.ring(0, 0, w, self.H)
        self.line(
            (x, self.H * 0.49),
            (
                x,
                -self.low * 0.35,
                w * (0.41 if self.press == "column" else 0.13),
                -self.low + self.r * 0.54,
            ),
        )
        # Trim the inner edge of the tail to the circular aperture.
        if self.press == "column":
            self.parts[-1] = cut(self.parts[-1], box(0, self.s * 0.89, w, self.H))
        self.lane(w)
        self.diacritic(self.ch, w * 0.5, self.H)
        return w

    def ring(self, x, y, w, h, style=None):
        if self.press not in ("dome", "link"):
            return super().ring(x, y, w, h, style)

        def contour(l, b, u, v, inner):
            if self.press == "link":
                return box(l, b, u, v, 0 if inner else min(u, v) * 0.29)
            return polygon(
                (0, 0.17),
                (0.17, 0),
                (0.83, 0),
                (1, 0.17),
                (1, 0.68),
                (0.62, 1),
                (0.38, 1),
                (0, 0.68),
            ).transform(u, 0, 0, v, l, b)

        a, b = min(self.s * 0.91, (w - 68) / 2), min(self.s, (h - 70) / 2)
        self.add(
            cut(
                contour(x, y, w, h, False),
                contour(x + a, y + b, w - 2 * a, h - 2 * b, True),
            )
        )

    def turn(self, x0, x1, top0, top1, base=0, rise=0):
        if self.press != "brick":
            return super().turn(x0, x1, top0, top1, base, rise)
        self.add(box(x0 - self.r, base, x1 - x0 + self.s, self.s))
        self.post(x0, base, top0)
        self.post(x1, base, top1)

    def make_ain(self):
        if not (self.press == "dome" and self.R and self.L):
            return super().make_ain()
        w = self.H * 1.21
        cx = w * 0.5
        cy = self.H * 0.64
        a = self.H * 0.23
        roof = polygon((0, cy), (cx, self.H * 1.22), (w, cy), (cx, self.s * 0.19))
        self.add(
            cut(roof, polygon((cx - a, cy), (cx, cy + a), (cx + a, cy), (cx, cy - a)))
        )
        self.base(-10, w + 10)
        self.set_dot(ABOVE.get(self.ch, 0), cx, self.H * 1.22)
        return w

    def make_heh(self):
        if self.press != "link" or not self.L or self.R:
            return super().make_heh()
        size = self.main_ring
        w = size * 1.82
        self.ring(0, 0, size, self.H)
        self.ring(w - size, 0, size, self.H)
        self.base(-10, self.s)
        self.add(box(self.r, self.H - self.s, w - size, self.s))
        return w

    def make_kaf(self):
        if self.press != "edge" or self.ch == "ك":
            return super().make_kaf()
        s = self.s
        w = 520 + s
        h = self.A * 0.52
        self.base(-10 if self.L else 0, w - self.r)
        if self.R:
            self.base(w - self.r, w + 10)
        if not self.L:
            self.post(self.r, 0, self.T)
        a = w * 0.28
        self.line((w - self.r, self.r), (w - self.r, h), (a, h), join="miter")
        self.add(
            polygon(
                (a, h),
                (a, h + s * 0.82),
                (a + self.A * 0.39, self.A),
                (a + self.A * 0.39 + s, self.A),
                (a + s, h),
            )
        )
        if self.ch == "گ":
            self.add(
                polygon((a, h + s * 1.22), (a, self.A), (a + self.A * 0.26, self.A))
            )
        return w

    def make_seen(self):
        if self.press not in ("sprout", "column", "carpet", "link"):
            return super().make_seen()
        x = self.bowl_lead()
        pitch = self.s + (93 if self.press == "link" else 115)
        w = x + pitch * 2 + self.r
        if self.L:
            self.base(-10, x)
        if self.R:
            self.base(w - self.r, w + 10)
        middle = self.T * (0.76 if self.press == "carpet" else 0.96)
        self.turn(x, x + pitch, self.T, middle)
        self.turn(x + pitch, x + pitch * 2, middle, self.T)
        self.set_dot(ABOVE.get(self.ch, 0), x + pitch, self.T)
        return w


def raster(t):
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables.ttProgram import Program

    t["prep"] = newTable("prep")
    t["prep"].program = Program()
    t["prep"].program.fromAssembly(
        ["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"]
    )


def face(d, w):
    if d.base == "grid":
        builder = Foundry(d, w)
        builder.ar = Signs(d, w)
        t = builder.draw().build()
    else:
        t = render_face(d, w)
        poster(t, d, w)
    raster(t)
    if d.base == "grid":
        t["OS/2"].ulCodePageRange1 = 1 << 6  # Arabic
    t.recalcTimestamp = False
    standalone(t, d)
    return t


def verify(d, w, p):
    data = p.read_bytes()
    checks = inspect_font(p)
    assert checks == ["", "", "", True, True], (p, checks)
    web = p.with_suffix(".woff2")
    for path in (p, web):
        ots.sanitize(str(path), capture_output=True, check=True)
        with TTFont(path, checkChecksums=2) as t:
            t.ensureDecompiled()
            assert (
                t["OS/2"].usWeightClass == w and t["name"].getDebugName(16) == d.family
            )
            assert {"GSUB", "GPOS"} <= set(t.keys())
    b = BytesIO()
    t = TTFont(web, recalcTimestamp=False)
    t.flavor = None
    t.save(b)
    cases = [
        (s, "fa")
        for s in (
            d.persian,
            d.phrase,
            FA,
            "بب",
            "ب‌ب",
            "گچ‌پژوهی",
            "۰.۷۸ ٠٧٨ 078",
            "نسخه ۲ UI 2026",
        )
    ] + [(AR, "ar"), (EN, "en")]
    for text, lang in cases:
        assert shape(data, text, lang) == shape(b.getvalue(), text, lang), (p, text)
    assert shape(data, "بب") != shape(data, "ب‌ب")
    return [
        p.name,
        w,
        len(t.getBestCmap()),
        len(cases),
        sha256(data).hexdigest(),
        sha256(web.read_bytes()).hexdigest(),
    ]


def draw_family(d):
    faces = [face(d, w) for w in d.weights]
    if d.latin == "Nabz":
        for table, attr, op in [
            ("OS/2", "sTypoAscender", max),
            ("OS/2", "sTypoDescender", min),
            ("hhea", "ascent", max),
            ("hhea", "descent", min),
        ]:
            extent = op(getattr(t[table], attr) for t in faces)
            for t in faces:
                setattr(t[table], attr, extent)
    for field, bound, sign in [
        ("usWinAscent", "yMax", 1),
        ("usWinDescent", "yMin", -1),
    ]:
        high = max(
            sign * getattr(t["glyf"][g], bound, 0)
            for t in faces
            for g in t.getGlyphOrder()
        )
        for t in faces:
            setattr(
                t["OS/2"],
                field,
                max(high + 32, max(getattr(font["OS/2"], field) for font in faces)),
            )
    for w, t in zip(d.weights, faces, strict=True):
        p = OUT / d.filename(w)
        t.save(p)
        t.flavor = "woff2"
        t.save(p.with_suffix(".woff2"))


def main(rebuild=None):
    OUT.mkdir(parents=True, exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    rows = []
    designs = set()
    for d in SERIES:
        print(d.family, flush=True)
        files = {}
        if not rebuild or d.latin in rebuild:
            draw_family(d)
        for w in d.weights:
            p = OUT / d.filename(w)
            rows.append(verify(d, w, p))
            for path in [p, p.with_suffix(".woff2")]:
                files[path.name] = path.read_bytes()
            # Catch renamed cuts with unchanged outlines.
            designs.add(sha256(TTFont(p).getTableData("glyf")).hexdigest())
        src = SOURCES.get(d.base)
        files["OFL.txt"] = ((src.folder if src else ROOT) / "OFL.txt").read_bytes()
        files["README.txt"] = (
            "حاجی "
            + d.persian
            + " · نسخهٔ آزمایشی برای تیتر و نشان\n"
            + d.design
            + "\nبرداشت مستقل از نمونهٔ ارسالی. برای نصب از فایل TTF و برای وب از WOFF2 استفاده کنید.\n"
            + json.dumps(
                {
                    "direction": asdict(d),
                    "source": asdict(src)
                    if src
                    else "Haji Font Project / atelier.letterforms.Signs",
                    "weights": d.weights,
                },
                ensure_ascii=False,
                indent=2,
            )
        ).encode()
        pack(WEB / f"Haji-{d.latin}.zip", files)
    assert len(designs) == len(rows) == 48
    with (WEB / "proof.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [
                [
                    "font",
                    "weight",
                    "cmap",
                    "matching_runs",
                    "ttf_sha256",
                    "woff2_sha256",
                ],
                *rows,
            ]
        )


if __name__ == "__main__":
    main()
