"""Compass and straightedge constructions in a 1000-unit em."""

from .arabic import ABOVE
from .ink import box, circle, cut, polygon
from .letterforms import Signs

# outer corner radius, inner radius (as fractions of the shorter dimension),
# minimum clear counter, clear sidebearing on unjoined faces, overshoot
PROFILES = {
    "wedge": (0.26, 0.19, 114, 49, 0),
    "vault": (0.50, 0.5, 114, 42, 7),
    "moon": (0.50, 0.5, 122, 41, 10),
    "brick": (0, 0, 115, 35, 0),
    "autumn": (0.34, 0.18, 121, 40, 7),
    "column": (0.50, 0.46, 120, 46, 9),
    "edge": (0.21, 0.13, 114, 55, 0),
    "sprout": (0.50, 0.47, 120, 52, 11),
    "carpet": (0.28, 0.145, 111, 48, 6),
    "dome": (0.22, 0.16, 125, 43, 0),
    "link": (0.30, 0.075, 115, 42, 5),
}


def vault(x, y, w, h):
    r = min(w / 2, h)
    k = 0.5522847498 * r
    return polygon(
        (x, y),
        (x, y + h - r),
        (x, y + h - r + k, x + r - k, y + h, x + r, y + h),
        (x + w - r, y + h),
        (x + w - r + k, y + h, x + w, y + h - r + k, x + w, y + h - r),
        (x + w, y),
    )


class Compass(Signs):
    def __init__(self, d, w, small=False):
        super().__init__(d, w)
        self.small = small
        self.outside, self.inside, self.clear, self.gap, self.over = PROFILES[
            self.press
        ]
        # A 4-unit modular grid controls vertical proportions; inky weights
        # reserve counter space rather than simply inflating the centreline.
        if small:
            self.clear += 40
            self.gap += 20
            self.diameter = round(self.diameter * 1.115)
            if self.press != "moon":
                self.width *= 1.035
            self.over = 4
        else:
            self.diameter = round(self.diameter * 0.965)

        def grid(x):
            return 4 * round(x / 4)

        self.H = grid(
            max(
                452 * d.height / 100 + (30 if small else 0),
                1.96 * self.s + self.clear + 5,
            )
        )
        self.A = grid(
            max(
                708 * d.height / 100 + (36 if self.press == "brick" else 0),
                self.H + 146,
            )
        )
        self.T = grid(max(0.50 * self.A + (20 if small else 0), self.s + 145))
        self.low = grid(max(0.30 * self.A + 0.22 * self.s, self.s + 80))
        self.main_ring = self.H
        self.s = int(self.s)
        self.r = self.s / 2

    def post(self, x, y0, top, terminal=None, width=None):
        super().post(x, y0, top, terminal, width)
        if self.press == "wedge" and top - y0 > self.s * 1.45:
            # Triangular chisel terminal and a smaller left shoulder.
            w = width or self.s
            reach = (0.19 if self.small else 0.34) * w
            self.add(
                polygon(
                    (x - w / 2 - reach, top),
                    (x + w / 2 + reach * 0.6, top),
                    (x + w / 2, top - w * 0.28),
                    (x - w / 2, top - w * 0.78),
                )
            )
        elif self.press == "vault" and top - y0 > self.s * 1.8 and not self.small:
            # A stepped capital above the column.
            self.add(
                box(
                    x - self.r * 1.31, top - self.s * 0.26, self.s * 1.31, self.s * 0.26
                )
            )

    def compose(self, char, form="isol", ligature=False):
        self.eyes = []
        return super().compose(char, form, ligature)

    def ring(self, x, y, w, h, style=None):
        if style or min(w, h) < 210:
            return super().ring(x, y, w, h, style)
        over = self.over
        cy = y + h / 2
        cx = x + w / 2
        if self.press == "moon" and abs(h - w) < 1:
            # Two true concentric circles before conversion to quadratic splines.
            radius = w / 2 + over
            inner = max(self.clear / 2, radius - 0.985 * self.s)
            self.eyes.append(circle(cx, cy, inner))
            self.add(circle(cx, cy, radius))
            return
        dx = min(0.95 * self.s, (w - self.clear) / 2)
        dy = min(0.89 * self.s, (h - self.clear) / 2)

        def contour(x, y, w, h, inside):
            # Construct in final coordinates to keep the circular arc and
            # the diagonal cuts true after the family width transform.
            if self.press in ("vault", "wedge"):
                scale = self.width
                if self.press == "vault":
                    part = vault(x * scale, y, w * scale, h)
                else:
                    r = min(w * scale, h) * (self.inside if inside else self.outside)
                    part = box(x * scale, y, w * scale, h, r, True)
                return part.transform(1 / scale, 0, 0, 1, 0, 0)
            if self.press == "dome":
                peak = h * (0.21 if inside else 0.27)
                bevel = 0.13 * min(w, h)
                return polygon(
                    (x, y + bevel),
                    (x + bevel, y),
                    (x + w - bevel, y),
                    (x + w, y + bevel),
                    (x + w, y + h - peak),
                    (x + w * 0.57, y + h),
                    (x + w * 0.43, y + h),
                    (x, y + h - peak),
                )
            r = min(w, h) * (self.inside if inside else self.outside)
            return box(x, y, w, h, r, self.press == "edge")

        outer = contour(x, y - over, w, h + 2 * over, False)
        self.eyes.append(contour(x + dx, y + dy, w - 2 * dx, h - 2 * dy, True))
        self.add(outer)

    def make_waw(self):
        if self.press not in ("moon", "vault", "wedge"):
            return super().make_waw()
        w = self.main_ring
        r = self.r
        x = w - r
        if self.press == "moon":
            # Match the rightmost point and vertical tangent of the outer
            # circle. The counter is recut in finish after the tail is joined.
            x += self.over
            self.line(
                (x, self.H * 0.5),
                (x, -self.low * 0.42, w * 0.68, -self.low + r, r, -self.low + r),
                capstyle="round",
            )
        elif self.press == "wedge":
            self.line(
                (x, self.H * 0.48),
                (x, -self.low * 0.2),
                (x * 0.56, -self.low + r),
                (0, -self.low + r),
                join="miter",
            )
        else:
            self.line((x, self.H * 0.45), (x, -self.low + r, r * 0.35, -self.low + r))
        # Retain the eye even where its descending tail rejoins the bowl.
        if self.press != "moon":
            self.parts[-1] = cut(self.parts[-1], box(-1, self.s * 0.8, w + 1, self.H))
        self.ring(0, 0, w, self.H)
        self.lane(w)
        self.diacritic(self.ch, w / 2, self.H)
        return w

    def make_seen(self):
        if self.press not in ("moon", "vault", "wedge"):
            return super().make_seen()
        lead = self.bowl_lead()
        pitch = self.s + (138 if self.small else 108)
        w = lead + pitch * 2 + self.r
        if self.L:
            self.base(-10, lead)
        if self.R:
            self.base(w - self.r, w + 10)
        mid = self.T * (0.83 if self.press == "wedge" else 0.94)
        self.turn(lead, lead + pitch, self.T, mid)
        self.turn(lead + pitch, lead + pitch * 2, mid, self.T)
        self.set_dot(ABOVE.get(self.ch, 0), lead + pitch, self.T)
        return w

    def finish(self, base, w):
        # Allow more air beside stems than next to a curved extremum. Joining
        # sides still have zero bearing and the original overlap.
        # Cut after union, so the horizontal connecting stroke cannot leave
        # a ledge in the aperture of meem, feh or waw.
        for eye in self.eyes:
            base = cut(base, eye)
        prior = self.gap
        if self.ch in "اآأإل":
            self.gap += 8
        elif self.ch in "ورزژه" and self.soft:
            self.gap -= 6
        try:
            return super().finish(base, w)
        finally:
            self.gap = prior
