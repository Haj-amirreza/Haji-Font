"""OpenType construction, weight registration and coverage for original families."""

from collections import defaultdict
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from .arabic import Arabic, GROUP, forms, glyph_name, hamza
from .ink import Path, box, circle, cut, merge, stroke
from .ink import glyph_for
from .model import DIRS, PROJECT, SITE, STYLES, VERSION, OUT

COPYRIGHT = f"Copyright 2026 The {PROJECT} Authors ({SITE})"
OFL = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
EPOCH = 3881520000


def names(direction, weight, description=""):
    style = STYLES[weight]
    family = direction.family
    legacy = family if weight in (400, 700) else family + " " + style
    ps = family.replace(" ", "") + "-" + style
    return {
        1: legacy,
        2: "Bold" if weight == 700 else "Regular",
        3: f"{VERSION};HAJI;{ps}",
        4: family + " " + style,
        5: "Version " + VERSION,
        6: ps,
        8: PROJECT,
        10: description,
        11: SITE,
        16: family,
        17: style,
    }


def add_file_style(t, d, weight, description):
    name = t["name"]
    for i in (1, 2, 3, 4, 5, 6, 8, 10, 11, 16, 17, 18, 21, 22, 25):
        name.removeNames(nameID=i)
    for k, v in names(d, weight, description).items():
        name.setName(v, k, 3, 1, 0x409)
    # Keep naming consistent on modern Windows, Apple and localized font menus.
    os = t["OS/2"]
    os.usWeightClass = weight
    os.achVendID = "HAJI"
    os.fsSelection = (os.fsSelection & ~(97 | 512)) | (32 if weight == 700 else 64)
    t["head"].macStyle = (t["head"].macStyle & ~3) | int(weight == 700)
    t["head"].fontRevision = float(VERSION)
    t["head"].created = t["head"].modified = EPOCH
    t.recalcTimestamp = False


def marks(a):
    """Spacing-independent marks with top and bottom positioning anchors."""
    k = 28 + a.s * 0.11
    V = stroke([(-58, k), (58, k + 31)], k)
    ham = hamza(0, 0, 148)
    curl = stroke(
        [(-73, k), (-19, k), (-48, 99, 0, 99), (48, 97, 47, k, 0, k), (-27, 1, -69, 0)], k, "round"
    )
    ring = cut(circle(0, 59, 52), circle(0, 59, 22))
    shadda = stroke(
        [(-64, 96), (-52, 31), (8, 43), (5, 100), (8, 43), (68, 55), (59, 115)], k, "round", "round"
    )
    tilde = stroke([(-97, 12), (-46, 78, 3, 54), (59, 28, 103, 84)], k, "round")
    return {
        "َ": V,
        "ُ": curl,
        "ِ": V,
        "ّ": shadda,
        "ْ": ring,
        "ٓ": tilde,
        "ٔ": ham,
        "ٕ": ham,
        "ٰ": box(-15, 0, 30, 109),
        "ً": merge(V, V.transform(1, 0, 0, 1, 0, k + 25)),
        "ٍ": merge(V, V.transform(1, 0, 0, 1, 0, k + 25)),
        "ٌ": merge(curl, curl.transform(1, 0, 0, 1, 0, 130)),
    }


class Foundry:
    def __init__(self, direction, weight):
        self.d = direction
        self.weight = weight
        self.ar = Arabic(direction, weight)
        self.paths = {}
        self.cmap = {}
        self.widths = {}
        self.alts = defaultdict(dict)
        self.anchors = {}
        self.groups = defaultdict(list)
        self.substitutions = defaultdict(dict)
        self.mark_types = {}
        self.kern = []

    def put(self, name, path, width, char=None):
        if name in self.paths:
            raise ValueError(name)
        self.paths[name] = path
        self.widths[name] = round(width)
        if char:
            self.cmap[ord(char)] = name

    def add_ar(self, ch, form, lig=False):
        a = self.ar
        adv, variants = a.compose(ch, form, lig)
        name = ("lam_" + glyph_name(ch, form)) if lig else glyph_name(ch, form)
        if not lig and form != "isol":
            self.substitutions[form][glyph_name(ch)] = name
        self.put(name, variants["base"], adv, ch if form == "isol" and not lig else None)
        for feature, path in variants.items():
            if feature == "base":
                continue
            alt = name + "." + feature
            self.put(alt, path, adv)
            self.alts[feature][name] = alt
        for key, path in variants.items():
            slot = name if key == "base" else name + "." + key
            x0, y0, x1, y1 = path.bounds
            center = adv / 2
            if a.requests:
                center = max(42, min(adv - 42, center + (a.requests[0][1] - (x1 - x0) / 2) * 0.58))
            self.anchors[slot] = (
                round(center + max(y1, 0) * a.slant * 0.55),
                round(y1) + 51,
                round(center + min(0, y0) * a.slant * 0.55),
                round(y0) - 54,
            )

    def arabic(self):
        for ch in GROUP:
            for form in forms(ch):
                self.add_ar(ch, form)
        for ch in "اأإآ":
            for form in ("isol", "fina"):
                self.add_ar(ch, form, True)
        for ch, path in marks(self.ar).items():
            name = glyph_name(ch)
            self.put(name, path, 0, ch)
            self.mark_types[name] = "lower" if ch in "ٍِٕ" else "upper"

    def features(self):
        fea = [
            "languagesystem DFLT dflt;",
            "languagesystem arab dflt;",
            "languagesystem arab FAR;",
            "languagesystem arab ARA;",
            "languagesystem latn dflt;",
        ]
        for name, cls in self.mark_types.items():
            x0, y0, x1, y1 = self.paths[name].bounds
            fea.append(f"markClass {name} <anchor 0 {round(y0 if cls == 'upper' else y1)}> @{cls};")
        for tag, subs in self.substitutions.items():
            fea.append(f"feature {tag} {{")
            fea.extend(f"sub {key} by {val};" for key, val in subs.items())
            fea.append(f"}} {tag};")
        fea.append("feature rlig { lookupflag IgnoreMarks;")
        for ch in "اأإآ":
            for first, lig in [("init", "isol"), ("medi", "fina")]:
                fea.append(
                    f"sub {glyph_name('ل', first)} {glyph_name(ch, 'fina')} by lam_{glyph_name(ch, lig)};"
                )
        fea.append("} rlig;")
        for tag, mapping in self.alts.items():
            fea.append(f"feature {tag} {{")
            fea.extend(f"sub {k} by {v};" for k, v in mapping.items())
            fea.append(f"}} {tag};")
        fea.append("feature mark {")
        for glyph, (a, b, c, d) in self.anchors.items():
            anchors = f"<anchor {a} {b}> mark @upper <anchor {c} {d}> mark @lower"
            if glyph.startswith("lam_"):
                fea.append(f"pos ligature {glyph} {anchors} ligComponent {anchors};")
            else:
                fea.append(f"pos base {glyph} {anchors};")
        fea.append("} mark;")
        fea.append("feature mkmk {")
        for name, cls in self.mark_types.items():
            x0, y0, x1, y1 = self.paths[name].bounds
            v = round(y1 + 18 if cls == "upper" else y0 - 18)
            fea.append(f"pos mark {name} <anchor 0 {v}> mark @{cls};")
        fea.append("} mkmk;")
        if self.kern:
            fea.extend(["feature kern {", *self.kern, "} kern;"])
        return "\n".join(fea)

    def draw(self):
        self.put(".notdef", cut(box(51, 0, 425, 644), box(100, 50, 327, 544)), 530)
        self.put("space", Path(), 237, " ")
        self.cmap[160] = "space"
        for c in "\u200b\u200c\u200d\u200e\u200f\u061c\u2060\ufeff":
            self.put(glyph_name(c), Path(), 0, c)
        self.arabic()
        from .numbers import Figures

        figures = Figures(self.ar)
        figures.figures(self)
        figures.punctuation(self)
        from .latin import Latin

        Latin(self.ar).alphabet(self)
        return self

    def build(self):
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder(list(self.paths))
        fb.setupCharacterMap(self.cmap)
        gly = {k: glyph_for(p) for k, p in self.paths.items()}
        fb.setupGlyf(gly)
        fb.setupHorizontalMetrics({k: (self.widths[k], getattr(g, "xMin", 0)) for k, g in gly.items()})
        up = max(1030, max(getattr(g, "yMax", 0) for g in gly.values()) + 152)
        low = max(455, -min(getattr(g, "yMin", 0) for g in gly.values()) + 117)
        fb.setupHorizontalHeader(ascent=1100, descent=-530, lineGap=0)
        fb.setupNameTable(
            {0: COPYRIGHT, 9: PROJECT, 13: OFL, 14: "https://openfontlicense.org/"}, mac=False
        )
        fb.setupOS2(
            version=4,
            sTypoAscender=1100,
            sTypoDescender=-530,
            sTypoLineGap=0,
            usWinAscent=max(up, 1100),
            usWinDescent=max(low, 530),
            sxHeight=self.ar.H,
            sCapHeight=self.ar.A,
            usWeightClass=self.weight,
            fsSelection=128,
        )
        fb.setupPost()
        fb.setupMaxp()
        t = fb.font
        add_file_style(
            t,
            self.d,
            self.weight,
            f"Original Haji Atlas study {self.d.id}. Drawn from modular paths and optical cuts. Persian, Arabic and Latin.",
        )
        addOpenTypeFeaturesFromString(t, self.features())
        return t


def render_face(d, weight):
    return Foundry(d, weight).draw().build()


if __name__ == "__main__":
    import sys

    OUT.mkdir(parents=True, exist_ok=True)
    for key in sys.argv[1:]:
        d = DIRS[key]
        for w in d.weights:
            print(key, w, flush=True)
            render_face(d, w).save(OUT / d.filename(w))
