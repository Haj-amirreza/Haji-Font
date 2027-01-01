"""Connected Persian and Arabic display lettering. All coordinates are drawn here.
For Arabic text, an initial form continues to the left, a final to the right.
The horizontal joining lane is [0, stroke] in every form of every family.
"""

from math import radians, tan

from .details import eyes, incisions
from .ink import box, cap, circle, cut, dots, merge, polygon, stroke

RECIPES = {
    "alef": "اآأإٱ",
    "beh": "بپتثٮ",
    "nun": "ن",
    "yeh": "يیىئ",
    "jeem": "جچحخ",
    "dal": "دذ",
    "reh": "رزژڕ",
    "seen": "سش",
    "sad": "صض",
    "tah": "طظ",
    "ain": "عغ",
    "feh": "فڤڡ",
    "qaf": "ق",
    "kaf": "کگك",
    "lam": "لڵ",
    "meem": "م",
    "heh": "هةۀہۂە",
    "waw": "وؤ",
    "hamza": "ء",
    "bar": "ـ",
}
GROUP = {c: key for key, letters in RECIPES.items() for c in letters}
RIGHT_ONLY = set("اآأإٱدذرزژڕوؤةۀە")
BELOW = {"ب": 1, "پ": 3, "ج": 1, "چ": 3}
ABOVE = {
    "ت": 2,
    "ث": 3,
    "ن": 1,
    "خ": 1,
    "ذ": 1,
    "ز": 1,
    "ژ": 3,
    "ش": 3,
    "ض": 1,
    "ظ": 1,
    "غ": 1,
    "ف": 1,
    "ڤ": 3,
    "ق": 2,
    "ة": 2,
}


def forms(char):
    if char in "ءـ":
        return ["isol"]
    if char in RIGHT_ONLY:
        return ["isol", "fina"]
    return ["isol", "init", "medi", "fina"]


def glyph_name(char, form="isol"):
    return f"uni{ord(char):04X}" + ("." + form if form != "isol" else "")


def hamza(x, y, width):
    """Small hamza, centered at x with its lowest point on y."""
    k = width
    return stroke(
        [
            (x + 0.31 * k, y + 0.52 * k),
            (x - 0.16 * k, y + 0.77 * k, x - 0.31 * k, y + 0.39 * k),
            (x - 0.26 * k, y + 0.19 * k, x + 0.005 * k, y + 0.17 * k),
            (x + 0.43 * k, y + 0.25 * k),
            (x - 0.46 * k, y + 0.1 * k),
        ],
        0.187 * k,
        "round",
    )


class Arabic:
    draw_points = staticmethod(dots)

    def __init__(self, direction, weight):
        self.d = direction
        self.s = s = direction.stroke(weight)
        self.r = s / 2
        self.body = kind = direction.body
        self.H = max(round(446 * direction.height / 100), round(2.17 * s + 61))
        self.A = max(round(696 * direction.height / 100), self.H + 134)
        self.T = max(round(342 * direction.height / 100), s + 167)
        self.low = round(max(185 * direction.height / 100 + 0.30 * s, s + 70))
        self.terminal = direction.terminal
        self.soft = kind in ("orbit", "arch")
        self.angled = kind in ("tech", "prism", "blade")
        self.join = "round" if self.soft else "bevel" if self.angled else "miter"
        self.press = direction.accent
        self.diameter = self.dot_size(direction.dots)
        self.main_ring = max(self.H, round(s * 2.21 + 66))
        self.width = direction.width / 100
        self.slant = tan(radians(direction.lean))
        self.gap = {
            "drift": 86,
            "wire": 49,
            "heavy": 24,
            "planet": 26,
            "runway": 32,
            "horizon": 42,
            "anvil": 32,
            "press": 39,
        }.get(self.press, 41) + round(max(0, s - 125) * 0.1)

    def dot_size(self, style):
        return max(
            66,
            round(
                (0.55 * self.s + 35)
                * (1.13 if style in ("ring", "leaf", "triangle") else 1.10 if style == "diamond" else 1)
            ),
        )

    def add(self, p):
        self.parts.append(p)

    def line(self, *points, factor=1, capstyle=None, join=None):
        self.add(stroke(points, self.s * factor, capstyle or "flat", join or self.join))

    def base(self, x1, x2):
        if x2 > x1:
            self.add(box(x1, 0, x2 - x1, self.s))

    def post(self, x, y0, top, terminal=None, width=None):
        term = terminal or self.terminal
        w = width or self.s
        r = w * 0.5
        if top - y0 < r:
            self.add(box(x - r, y0, w, top - y0))
            return
        self.add(box(x - r, y0, w, top - y0 - r + 1))
        self.add(cap(x, top, w, term))
        if self.press == "tread" and top > self.s * 1.2:
            self.parts[-1] = cut(
                self.parts[-1],
                polygon(
                    (x - r * 0.66, top + 2), (x + r * 0.12, top + 2), (x - r * 0.62, top - r * 0.79)
                ),
            )
        if self.press == "circuit" and top > self.s * 1.27:
            self.parts[-1] = cut(self.parts[-1], circle(x, top - r * 0.52, r * 0.27))
        if self.press == "shuttle":
            self.add(polygon((x, top - r), (x + r, top), (x + r, top + w * 0.20), (x, top - 0.08 * w)))
        if self.press == "stair" and top > self.H:
            self.add(box(x + r - 2, top - w * 0.52, w * 0.42, w * 0.52))
        if self.press == "scale" and top >= self.T * 0.7:
            self.add(polygon((x - r, top - w * 0.35), (x - 0.6 * r, top + w * 0.3), (x, top - w * 0.19)))

    def turn(self, x0, x1, top0, top1, base=0, rise=0):
        """Bowl bounded by two verticals; never close the aperture at heavy weights."""
        r, s = self.r, self.s
        b = base + r
        term = self.terminal
        dist = x1 - x0
        top0 = max(top0, b + r + 26)
        top1 = max(top1, b + r + 26)
        size = min(dist * 0.49, top0 - b - r, top1 - b - r)
        dy = max(
            0,
            min(
                size,
                {
                    "step": 0,
                    "frame": 8,
                    "wide": 43,
                    "blade": 66,
                    "tech": 62,
                    "prism": 114,
                    "arch": size * 0.80,
                    "orbit": size,
                }.get(self.body, 60),
            ),
        )
        if self.soft or self.body == "wide":
            rx = dist * 0.5 if self.body == "orbit" else dy
            self.line(
                (x0, top0 - r),
                (x0, b + dy),
                (x0, b, x0 + rx, b),
                (x1 - rx, b),
                (x1, b, x1, b + dy),
                (x1, top1 - r),
                join="round",
            )
        else:
            self.line(
                (x0, top0 - r),
                (x0, b + dy),
                (x0 + dy, b),
                (x1 - dy, b),
                (x1, b + dy),
                (x1, top1 - r),
                join="miter",
            )
        self.add(cap(x0, top0, s, term))
        self.add(cap(x1, top1, s, term))

    def ring(self, x, y, w, h, style=None):
        """Loop with separate counter drawing. Centerline-independent optical offsets."""
        style = style or self.body
        s = self.s
        a = min(w, h)
        radius = {
            "step": 0,
            "frame": 0,
            "tech": 0.2,
            "prism": 0.31,
            "blade": 0.22,
            "wide": 0.21,
            "orbit": 0.5,
            "arch": 0.39,
        }.get(style, 0.21)
        chamfer = style in ("tech", "prism", "blade")
        outer = box(x, y, w, h, a * radius, chamfer)
        sw = min(s * 0.94, (w - 68) / 2)
        sh = min(s * 0.89, (h - 69) / 2)
        ri = max(0, min(w - 2 * sw, h - 2 * sh))
        inner = box(
            x + sw,
            y + sh,
            w - 2 * sw,
            h - 2 * sh,
            0 if self.press in ["visor", "tower"] else ri * radius,
            chamfer,
        )
        if self.press in ["knot", "spear"] and ri > 90:
            spread = min((w - 2 * sw) * 0.47, 0.31 * w)
            inner = polygon(
                (x + w / 2 - spread, y + max(h * 0.25, sh)),
                (x + w * 0.5, y + h - sh),
                (x + w / 2 + spread, y + max(h * 0.25, sh)),
            )
        if a > 158:
            outer, inner = eyes(self.press, outer, inner, x, y, w, h, sw, sh)
        self.add(cut(outer, inner))

    def lane(self, w, left=True, right=True):
        if self.L and left:
            self.base(-10, self.r + 3)
        if self.R and right:
            self.base(w - self.r - 3, w + 10)

    def set_dot(self, n, x, edge, below=False):
        if n:
            self.requests.append((n, x, edge, below))

    def diacritic(self, ch, x, y):
        a = self.s
        w = min(222, 141 + 0.34 * a)
        if ch in "أؤئۀۂإ":
            self.add(hamza(x, y + 32 if ch != "إ" else y - 32 - w * 0.75, w))
        elif ch == "آ":
            self.line(
                (x - 146, y + 58),
                (x - 100, y + 137, x - 29, y + 105),
                (x + 89, y + 52, x + 145, y + 114),
                factor=min(0.6, 60 / a),
                capstyle="round",
            )
        elif ch == "ڕ":
            low = -self.low - 55
            self.line(
                (x - 72, low), (x, low - 61), (x + 72, low), factor=min(0.58, 45 / a), join="round"
            )
        elif ch == "ڵ":
            self.line((x - 72, y + 91), (x, y + 40), (x + 72, y + 91), factor=min(0.6, 46 / a))
        elif ch == "ٱ":
            self.ring(x - 49, y + 40, 145, 121, "orbit")
            self.line((x - 107, y + 56), (x, y + 56), factor=min(0.6, 32 / a))

    def tail(self, x, y, span, level):
        r = self.r
        end = level + r
        dr = min(span * 0.69, 180)
        if self.soft:
            self.line((x, y), (x, end, x + dr, end), (x + span, end), capstyle="round")
        elif self.angled:
            self.line((x, y), (x, end + dr * 0.6), (x + dr * 0.68, end), (x + span, end), join="miter")
        else:
            self.line((x, y), (x, end), (x + span, end), join="miter")

    def make_alef(self):
        s, r = self.s, self.r
        w = s + (55 if self.R else 0)
        self.post(r, 0, self.A)
        if self.R:
            self.base(r, w + 10)
        self.diacritic(self.ch, r, 0 if self.ch == "إ" else self.A)
        return w

    def make_beh(self):
        r, s, T = self.r, self.s, self.T
        ch = self.ch
        yeh = ch in "یيئى"
        upper = ABOVE.get(ch, 0)
        lower = BELOW.get(ch, 0)
        if yeh and ch != "ئ" and (self.L or ch == "ي"):
            lower = 2
        if self.L:
            t = max(s + 124, 248, self.diameter * 2 + 78 if max(upper, lower) > 1 else 0)
            x = t / 2 if self.R else t - r
            if not self.R and max(upper, lower) > 1:
                x = min(x, t - self.diameter - 10)
            self.base(-10, t + 10 if self.R else x + r)
            rise = {
                "stair": 1.13,
                "tower": 1.22,
                "sand": 0.88,
                "alley": 1.1,
                "chip": 1.12,
                "shuttle": 0.92,
            }.get(self.press, 1)
            self.post(x, 0, T * rise)
            self.set_dot(upper, x, T * rise)
            self.set_dot(lower, x, 0, True)
            if ch == "ئ":
                self.diacritic(ch, x, T)
            return t
        if ch == "ن":
            w = max(640, s * 2 + 180)
            self.turn(r, w - r, T * 0.86, T, base=-self.low)
            self.set_dot(1, w * 0.5, max(52, self.s - 0.53 * self.low))
        elif yeh:
            w = 681 + s * 0.61
            # A low open bowl with the upper counter folding back through the right stem.
            Y = -self.low + r
            x = w - r
            if self.R:
                self.base(w * 0.49, w + 10)
                self.line((r, T * 0.66), (r, Y, w * 0.31, Y), (x, Y, x, r), (w * 0.52, r), join="round")
            elif self.soft:
                self.line(
                    (r, T * 0.58),
                    (r, Y, w * 0.36, Y),
                    (x, Y, x, r),
                    (x, r + 66, w * 0.61, r + 66),
                    (w * 0.56, self.H, w - r, self.H - r),
                    capstyle="round",
                    join="round",
                )
            else:
                self.line(
                    (r, T * 0.64),
                    (r, Y + 69),
                    (r + 69, Y),
                    (x - 75, Y),
                    (x, Y + 72),
                    (x, r),
                    (w * 0.54, r),
                    (w * 0.54, self.H - r - 54),
                    (w * 0.54 + 60, self.H - r),
                    (x, self.H - r),
                    join="miter",
                )
            self.set_dot(lower, w * 0.5, -self.low, True)
            if ch == "ئ":
                self.diacritic(ch, w * 0.54, self.H if not self.R else s)
        else:
            w = 798 + s * 0.65
            self.turn(r, w - r, T * 0.85, T)
            if self.R:
                self.base(w * 0.5, w + 10)
            self.set_dot(upper, w * 0.5, max(T * 0.68, s + 30))
            self.set_dot(lower, w * 0.5, 0, True)
        self.lane(w)
        return w

    make_nun = make_yeh = make_beh

    def make_jeem(self):
        s, r, H = self.s, self.r, self.H
        w = 568 + 0.58 * s
        x = w - r
        top = H - r
        if self.soft:
            self.line(
                (r, top - 36),
                (w * 0.62, top + 68, x, top - 53),
                (x + 15, r, x - 72, r),
                (r, r),
                capstyle="round",
            )
        elif self.body in ("frame", "step"):
            self.line((0, top), (x, top), (x, r), (r, r), join="miter")
        else:
            self.line((8, top), (w * 0.53, top), (x, r + 26), (x, r), (r, r), join="miter")
        self.base(-10 if self.L else r, w + 10 if self.R else w - r)
        if not self.L:
            self.tail(r, s, w * 0.72, -self.low - max(64, 0.8 * s))
        self.set_dot(ABOVE.get(self.ch, 0), w * 0.44, H)
        n = BELOW.get(self.ch, 0)
        if n:
            self.set_dot(n, w * 0.52, 0 if self.L else -self.low - max(64, 0.8 * s), True)
        return w

    def make_dal(self):
        s, r, H = self.s, self.r, self.H
        w = 456 + 0.52 * s
        if self.soft:
            self.line(
                (r, r),
                (w * 0.79, r),
                (w - r, r, w - r, r * 1.35),
                (w - r, H - r, w * 0.32, H - r),
                capstyle="round",
            )
        elif self.body in ["frame", "step", "tech"]:
            a = 56 if self.angled else 0
            self.line(
                (0, r),
                (w - r, r),
                (w - r, H - r - a),
                (w - r - a, H - r),
                (w * 0.21, H - r),
                join="miter",
            )
        else:
            self.line((0, r), (w - r, r), (w - r, s), (w * 0.38, H - r), join="bevel")
        if self.R:
            self.base(w - r - 15, w + 10)
        self.set_dot(ABOVE.get(self.ch, 0), w * 0.5, H)
        return w

    def make_reh(self):
        s, r, T = self.s, self.r, self.T
        w = 312 + 0.5 * s
        x = w - r
        y = -self.low + r
        self.post(x, r, T)
        if self.press in ("alley", "anvil", "streak", "sand", "drift"):
            self.line(
                (x, s),
                (x, y + 0.28 * self.low),
                (0, y - 0.38 * r),
                join="bevel" if self.press == "drift" else "miter",
            )
        elif self.press in ("window", "stair"):
            self.line((x, s), (x, y), (r, y), (r, y + self.low * 0.53), join="miter")
        elif self.soft or self.body == "wide":
            self.line((x, s), (x, y, x * 0.68, y), (r * 0.75, y), capstyle="round")
        elif self.angled:
            self.line((x, s), (x, y + 72), (x - 83, y), (0, y), join="miter")
        else:
            self.line((x, s), (x, y), (0, y), join="miter")
        if self.R:
            self.base(x, w + 10)
        self.set_dot(ABOVE.get(self.ch, 0), x - r * 0.4, T)
        self.diacritic(self.ch, w * 0.49, T)
        return w

    def bowl_lead(self):
        r, s, T = self.r, self.s, self.T
        if self.L:
            return max(r + 74, 119)
        x = r + max(408, s + 151)
        self.turn(r, x, T * 0.62, T * 0.86, base=-self.low)
        return x

    def make_seen(self):
        r, s, T = self.r, self.s, self.T
        x = self.bowl_lead()
        pitch = s + max(72, 146 - s * 0.33)
        if self.press in ("alley", "stair", "rails", "wire", "streak"):
            pitch += 55
        w = x + pitch * 2 + r
        self.base(-10 if self.L else x - r, w + 10 if self.R else w)
        heights = {
            "alley": (1, 0.81, 1),
            "stair": (0.8, 0.96, 1.12),
            "scale": (0.81, 0.98, 1.12),
            "window": (0.92, 1.21, 0.92),
            "bridge": (1, 0.85, 1),
            "anvil": (0.87, 1.17, 0.87),
            "tread": (0.94, 1, 0.94),
            "tower": (1.1, 1.1, 1.1),
            "drift": (1, 0.8, 0.93),
            "ivy": (0.88, 0.93, 1.08),
            "heavy": (1, 1, 1),
            "planet": (0.89, 0.94, 1),
            "quadrat": (0.8, 1, 0.8),
            "chip": (0.93, 1.06, 1.1),
            "streak": (0.78, 0.86, 0.98),
            "visor": (0.82, 1.07, 0.82),
            "circuit": (1, 0.93, 1),
        }.get(self.press, (1, 1, 1))
        for i, rise in enumerate(heights):
            self.post(x + i * pitch, 0, T * rise)
        self.set_dot(ABOVE.get(self.ch, 0), x + pitch, T * max(heights))
        return w

    def make_sad(self):
        r, s, H = self.r, self.s, self.H
        tah = self.ch in "طظ"
        x = r + 46 if tah else self.bowl_lead()
        a = x + r + max(57, 111 - r * 0.5)
        w = a + 428 + s * 0.72
        if not tah:
            self.post(x, 0, self.T * 0.78)
        self.base(-10 if self.L else (0 if tah else x - r), w + 10 if self.R else w - r)
        if self.soft:
            self.line((a, r), (a, H - r, w * 0.77, H - r), (w - r, H - r, w - r, r), join="round")
        else:
            p = 0 if self.body in ("frame", "step") else 118
            self.line(
                (a, r),
                (a + p, H - r),
                (w - r - p * 0.45, H - r),
                (w - r, H - r - p * 0.48),
                (w - r, r),
                join="miter",
            )
        if tah:
            self.post(r, 0, self.A)
        self.set_dot(ABOVE.get(self.ch, 0), a + (w - a) / 2, H)
        return w

    make_tah = make_sad

    def make_ain(self):
        s, r, H = self.s, self.r, self.H
        w = 482 + 0.79 * s
        if self.R:
            # An inverted triangular eye replaces the circular medial meem-like shape.
            a, b = w * 0.5, s * 0.42
            if self.soft:
                roof = polygon(
                    (a, b),
                    (r * 0.28, H * 0.45, 0, H * 0.67),
                    (0, H, a, H),
                    (w, H, w, H * 0.67),
                    (w - r * 0.28, H * 0.45, a, b),
                )
            else:
                e = min(w * 0.22, 97)
                roof = polygon((a, b), (0, H - e), (e, H), (w - e, H), (w, H - e))
            thick = min(s * 0.82, H * 0.335)
            ym = max(s + 18, b + thick * 0.84)
            yt = max(ym + 94, H - thick)
            half = max(79, (w - 2 * thick) * 0.37)
            eye = polygon((a, ym), (a - half, yt), (a + half, yt))
            self.add(cut(roof, eye))
            self.base(-10 if self.L else r, w + 10)
        else:
            self.base(-10 if self.L else r, w - 5)
            if self.soft:
                self.line((w - r, H - r), (r, H - r, r, H / 2), (r, r, w * 0.58, r), capstyle="round")
            else:
                t = 91 if self.angled else 0
                self.line((w * 0.86, H - r), (r + t, H - r), (r, H - r - t), (r, r), join="miter")
        if not self.L:
            self.tail(r, self.s, w * 0.86, -self.low - 75)
        self.set_dot(ABOVE.get(self.ch, 0), w * 0.53, H)
        return w

    def make_feh(self):
        r, _s, L = self.r, self.s, self.L
        q = self.ch == "ق"
        w0 = self.main_ring
        x = 48 if L else (347 if q else 458)
        w = x + w0
        self.ring(x, 0, w0, self.H)
        if not L and q:
            self.turn(r, w - r, self.T * 0.66, self.H * 0.52, base=-self.low)
        elif not L:
            self.post(r, 0, self.T * 0.8)
            self.base(0, x + w0 / 2)
        else:
            self.base(-10, x + w0 / 2)
        if self.R:
            self.base(x + w0 / 2, w + 10)
        self.set_dot(ABOVE.get(self.ch, 0), x + w0 / 2, self.H)
        return w

    make_qaf = make_feh

    def make_kaf(self):
        s, r, A = self.s, self.r, self.A
        w = 610 + s * 0.98
        if self.ch == "ك" and not self.L:
            self.turn(r, w - r, self.T * 0.79, A)
            self.add(hamza(w * 0.46, s + 58, 233))
        else:
            self.base(-10 if self.L else 0, w + 10 if self.R else w - r)
            if not self.L:
                self.post(r, 0, self.T * 0.78)
            # Keep the interior of the elbow open, especially on short, heavy stems.
            ridge = A - r * 0.42
            top = max(self.H * 0.7, s + 85 + 0.43 * s)
            a = w * 0.26
            end = w - r
            if self.body in ("step", "frame"):
                self.line(
                    (end, r), (end, top), (a, top), (a, ridge), (end, ridge), factor=0.83, join="miter"
                )
                start = ridge
            elif self.soft:
                self.line(
                    (end, r), (end, top, end - 0.42 * w, top), (a, top), factor=0.89, capstyle="round"
                )
                self.line((a, top), (end, ridge), factor=0.83, capstyle="round")
                start = top
            else:
                self.line(
                    (end, r), (end, top - 82), (end - 85, top), (a, top), factor=0.92, join="miter"
                )
                self.line(
                    (a - r * 0.16, top - 4),
                    (end, ridge),
                    factor=0.82,
                    capstyle="round" if self.body == "prism" else "flat",
                )
                start = top
            if self.ch == "گ":
                up = 46 + s * (0.69 if self.body in ("step", "frame") else 0.78)
                self.line(
                    (a - r * 0.06, start + up),
                    (end, ridge + up),
                    factor=0.38,
                    capstyle="round" if self.soft else "flat",
                )
        self.lane(w)
        return w

    def make_lam(self):
        s, r, T = self.s, self.r, self.T
        w = s + 100 if self.L else max(570, s * 2 + 160)
        if self.L:
            self.post(w - r, 0, self.A)
            self.base(-10, w + 10 if self.R else w - r)
        else:
            self.turn(r, w - r, T * 0.64, self.A, base=-self.low)
        self.lane(w)
        self.diacritic(self.ch, w - r, self.A)
        return w

    def make_meem(self):
        s, r = self.s, self.r
        size = self.main_ring
        x = s * 0.36 if self.L else s * 0.74
        w = x + size
        self.ring(x, 0, size, self.H)
        self.base(-10 if self.L else 0, x + size / 2)
        if not self.L:
            if self.soft:
                self.line((x + s, r), (r, r, r, 0), (r, -self.low - r * 0.15), capstyle="round")
            else:
                self.line((x + s, r), (r, r), (r, -self.low - r * 0.75), join="miter")
        if self.R:
            self.base(x + size / 2, w + 10)
        return w

    def make_heh(self):
        s, r, H = self.s, self.r, self.H
        size = self.main_ring
        w = size + 26
        if self.L and self.R:
            w = size * 1.06
            low = max(self.low, s + 100)
            if self.soft:
                self.ring(w * 0.08, 0, w * 0.83, H * 0.95)
                self.line((w - r, r), (w - r, -low + r, r, -low + r), (r, r), factor=0.82, join="round")
            else:
                self.ring(0, -low, w, H + low)
            self.base(-10, w + 10)
        elif self.L:
            # Two visible counters, a round front eye and a smaller rear aperture.
            w = size * 1.45 + s * 0.67
            self.ring(s * 0.24, 0, size * 0.93, H * 0.90)
            rise = H + r * 0.68
            end = w - r
            if self.soft:
                self.line(
                    (size * 0.39, rise),
                    (end, rise * 0.68, end, r),
                    (r, r),
                    factor=0.82,
                    join="round",
                    capstyle="round",
                )
            else:
                self.line(
                    (size * 0.39, rise), (end, H * 0.58), (end, r), (0, r), factor=0.81, join="bevel"
                )
            self.base(-10, end)
        else:
            self.ring(0, 0, size, H)
            if self.R:
                self.base(size * 0.5, w + 10)
        self.set_dot(ABOVE.get(self.ch, 0), size * 0.5, H)
        self.diacritic(self.ch, size / 2, H)
        return w

    def make_waw(self):
        s, r = self.s, self.r
        w = self.main_ring
        self.ring(0, 0, w, self.H)
        Y = -self.low + r
        if self.soft:
            self.line(
                (w - r, max(s, self.H * 0.45)), (w - r, Y, w * 0.5, Y), (r * 0.87, Y), capstyle="round"
            )
        else:
            k = 84 if self.angled else 0
            self.line(
                (w - r, max(s, self.H * 0.45)), (w - r, Y + k), (w - r - k, Y), (1, Y), join="miter"
            )
        self.lane(w)
        self.diacritic(self.ch, w * 0.5, self.H)
        return w

    def make_hamza(self):
        w = 366
        self.add(hamza(w * 0.5, 0, w))
        return w

    def make_bar(self):
        w = 298
        self.base(-10, w + 10)
        return w

    def make_lamalef(self):
        s, r, A = self.s, self.r, self.A
        w = 550 + s * 0.86
        self.line((r, A - r), (w - r, r), (r, r), (w - r, A - r), factor=0.81, join="bevel")
        for x in [r, w - r]:
            self.add(cap(x, A, s, self.terminal))
        self.lane(w)
        self.diacritic(self.ch, r, 0 if self.ch == "إ" else A)
        return w

    def compose(self, char, form="isol", ligature=False):
        self.L = form in ["init", "medi"] or char == "ـ"
        self.R = form in ["medi", "fina"] or char == "ـ"
        self.ch = char
        self.requests = []
        self.parts = []
        w = self.make_lamalef() if ligature else getattr(self, "make_" + GROUP[char])()
        base = merge(*self.parts)
        self.ligature = ligature
        if ligature and self.s >= 118:
            y = self.s * 0.84
            mid = w * 0.5
            base = cut(base, polygon((mid - 75, y), (mid, self.A * 0.455), (mid + 75, y)))
        return self.finish(base, w)

    def finish(self, base, w):
        # Individual counters and stem details are cut out of the joined shape only.
        if not self.ligature and self.ch in "اآأإل" and self.A > self.s * 2:
            x = self.r if self.ch != "ل" else w - self.r
            r = self.r
            if self.press == "press":
                for height in (0.52, 0.75, 0.82):
                    y = height * self.A
                    base = cut(base, box(x - r - 4, y, r * 0.71, self.s * 0.085))
            elif self.press in ("parallel", "wing"):
                base = cut(base, box(x - r * 0.14, self.s * 1.18, r * 0.28, self.A - self.s * 1.78))
            elif self.press in ("window", "tread", "stamp"):
                base = cut(
                    base,
                    polygon(
                        (x - r - 2, self.A - r * 0.77),
                        (x - 0.21 * r, self.A - r * 1.42),
                        (x - r - 2, self.A - r * 1.67),
                    ),
                )
            elif self.press == "circuit":
                base = cut(base, circle(x, self.A - r * 1.28, r * 0.48))
            elif self.press in ("chip", "facet", "shuttle"):
                base = cut(
                    base,
                    polygon(
                        (x + r + 2, self.A - r * 0.92),
                        (x + r * 0.32, self.A - r * 0.81),
                        (x + r + 2, self.A - r * 1.64),
                    ),
                )
        s = self.s
        base = incisions(self.press, base, s, w, self.H, self.A, self.L, self.R)
        gap = self.gap
        left = 0 if self.L else gap
        right = 0 if self.R else gap
        if not self.L:
            left += max(0, -base.bounds[0])
        if not self.R:
            right += max(0, base.bounds[2] - w)
        advance = round((w + left + right) * self.width)
        variants = {}
        for key, style in [
            ("base", self.d.dots),
            ("ss01", "disc" if self.d.dots != "disc" else "tile"),
            ("ss02", "bar" if self.d.dots != "bar" else "block"),
        ]:
            if key != "base" and not self.requests:
                continue
            path = base
            for n, x, y, down in self.requests:
                d = self.diameter
                ygap = max(51, s * 0.32)
                h = d if n != 3 else d * 1.68
                dw = d if n == 1 else d * 2.04
                if style in ["diamond", "lozenge"]:
                    dw *= 1.04
                mark = self.draw_points(style, n, x - dw / 2, y - ygap - h if down else y + ygap, dw, h, down)
                path = merge(path, mark)
            variants[key] = path.transform(self.width, 0, self.slant, 1, left * self.width, 0)
        return advance, variants
