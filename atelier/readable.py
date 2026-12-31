"""Build the readable branch without rewriting a single Studio 0.200 file."""

import json
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from urllib.request import urlopen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from .builder import add_file_style, COPYRIGHT
from .model import STYLES
from .ink import box, polygon, glyph_for, cut
from .redraw import outline
from .transform import Layout
from .play import proof, paint

OLD = Path("docs/studio/fonts")
PRO = Path("build/readable")
BASE = json.loads((OLD / "manifest.json").read_text())
SPECS = {
    # width, height, slant delta, space factor, zero height, zero corner, description
    "Kadr": (102, 101, 0, 1.08, 0.315, 0.35, "کادر · منو و داشبورد"),
    "Rava": (103, 100, 0, 1.13, 0.345, 0.5, "روا · متن و زیرنویس"),
    "Pixel": (100, 100, 0, 1.15, 0.3125, 0, "پیکسل · بازی"),
    "Zarb": (105, 98, 0, 1.04, 0.34, 0.15, "ضرب · کاور و تیتر"),
    "Boresh": (95, 104, -3, 1.08, 0.34, 0.18, "برش · ریلز"),
    "Moj": (106, 98, 2, 1.05, 0.32, 0.5, "موج · موشن"),
    "Pocket": (105, 104, 0, 1.16, 0.35, 0.47, "جیبی · موبایل"),
    "Code": (100, 100, 0, 1, 0.31, 0.2, "کد · ویرایشگر"),
    "Proof": (102, 101, 0, 1.08, 0.315, 0.35, "نگارش · آزمایشی"),
    "SignalCode": (100, 100, 0, 1, 0.31, 0.2, "کد رنگی · آزمایشی"),
}
MONO_URL = "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/jetbrainsmono/"
MONO_FILES = {
    "JetBrainsMono%5Bwght%5D.ttf": "48715a42ec242c21e9f02692891e147d022299a52e48d5e413e1a942193ffeda",
    "OFL.txt": "b2fe5e8987594e9ffd1d2ca52a2f5d73eb8335243893c5d6254b5ad69269591d",
}


def mono(t, w):
    for name, digest in MONO_FILES.items():
        p = Path(".cache/mono") / name
        p.parent.mkdir(exist_ok=True, parents=True)
        if not p.exists():
            with urlopen(MONO_URL + name, timeout=30) as resp:
                p.write_bytes(resp.read())
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    src = TTFont(Path(".cache/mono") / next(iter(MONO_FILES)))
    instantiateVariableFont(src, {"wght": w}, inplace=True)
    scale = t["head"].unitsPerEm / src["head"].unitsPerEm
    for cp in range(32, 127):
        old = src.getBestCmap()[cp]
        g = t.getBestCmap()[cp]
        path = outline(src, old)
        t["glyf"][g] = (
            glyph_for(path.transform(scale, 0, 0, scale, 0, 0)) if len(path) else glyph_for(path)
        )
        t["hmtx"][g] = (round(src["hmtx"][old][0] * scale), 0)
    # Disable proportional Latin kerning and discretionary ligatures only.
    for table, tag in [("GSUB", "liga"), ("GPOS", "kern")]:
        for rec in t[table].table.FeatureList.FeatureRecord:
            if rec.FeatureTag == tag:
                rec.Feature.LookupListIndex = []
                rec.Feature.LookupCount = 0
    return src["name"].getDebugName(0)


def numerals(t, key, w):
    up = t["head"].unitsPerEm
    spec = SPECS[key]
    m = t.getBestCmap()
    z = m[ord("۰")]
    adv = t["hmtx"][z][0]
    h = spec[4] * up
    k = h * spec[5]
    thick = h * (0.207 + (w - 400) * 0.000146)
    cy = 0.255 * up
    if key == "Pixel":
        grid = up / 32
        thick = grid * (2 if w < 600 else 3)
        cy = grid * 8
    outer = box((adv - h) / 2, cy - h / 2, h, h, k, key in ("Zarb", "Boresh", "Code", "SignalCode"))
    inner = box(
        (adv - h) / 2 + thick,
        cy - h / 2 + thick,
        h - 2 * thick,
        h - 2 * thick,
        max(0, k - thick * 0.86),
        key in ("Zarb", "Boresh"),
    )
    t["glyf"][z] = glyph_for(cut(outer, inner))
    for ch in "۷۸":
        g = m[ord(ch)]
        width = t["hmtx"][g][0]
        H = up * (0.5625 if key == "Pixel" else 0.58)
        W = min(width * 0.91, up * 0.55)
        a = 0.17 + (w - 400) * 0.000235
        pts = [
            (0, 1),
            (a, 1),
            (0.5, 0.23 + (w - 400) * 0.00026),
            (1 - a, 1),
            (1, 1),
            (0.60, 0),
            (0.40, 0),
        ]
        if key == "Pixel":
            pts = []
            for j in range(6):
                pts += [(j, 18 - j * 3), (j, 15 - j * 3)]
            pts += [(11, 0)]
            for j in range(6):
                pts += [(11 + j, 3 * j), (11 + j, 3 * j + 3)]
            for j in range(6):
                pts += [(12 - j, 18 - j * 2), (12 - j, 16 - j * 2)]
            for j in range(6):
                pts += [(9 - j, 6 + j * 2), (9 - j, 8 + j * 2)]
            pts = [(x / 16, y / 18) for x, y in pts]
            W = up / 2
        t["glyf"][g] = glyph_for(
            polygon(*[((width - W) / 2 + x * W, H * (y if ch == "۷" else 1 - y)) for x, y in pts])
        )
    if key == "Pocket":
        names = [m[ord(c)] for c in "۰۱۲۳۴۵۶۷۸۹"]
        cell = max(t["hmtx"][n][0] for n in names)
        for g in names:
            shift = round((cell - t["hmtx"][g][0]) / 2)
            if shift:
                t["glyf"][g] = glyph_for(outline(t, g).transform(1, 0, 0, 1, shift, 0))
                t["hmtx"][g] = (cell, 0)


def complete(t, key):
    from .ink import merge

    gly = t["glyf"]
    m = t.getBestCmap()

    def put(cp, name, path, adv):
        gly[name] = glyph_for(path)
        gly[name].recalcBounds(gly)
        t["hmtx"][name] = (adv, gly[name].xMin)
        for sub in t["cmap"].tables:
            if sub.isUnicode() and sub.format in (4, 12):
                sub.cmap[cp] = name

    if key == "Rava":
        # The source maps schwa to an empty uppercase. Match its lowercase design.
        name = m[0x259]
        scale = t["OS/2"].sCapHeight / gly[name].yMax
        put(
            0x18F,
            "uni018F",
            outline(t, name).transform(scale, 0, 0, scale, 0, 0),
            round(t["hmtx"][name][0] * scale),
        )
        for name in list(t.getGlyphOrder()):
            g = gly[name]
            if g.isComposite() and any(gly[c.glyphName].isComposite() for c in g.components):
                gly[name] = glyph_for(outline(t, name))
    if key == "Boresh":
        # U+FBB2–FBC1 are spacing symbols. Leave the marks that form Arabic letters alone.
        for cp in range(0xFBB2, 0xFBC2):
            if cp not in m:
                continue
            path = outline(t, m[cp])
            x, y, r, v = path.bounds
            put(cp, f"sym{cp:04X}", path.transform(1, 0, 0, 1, 55 - x, 0), round(r - x + 110))
        for cp, letter, accent in [
            (0x1EAA, "Â", "tilde.cap"),
            (0x1EC4, "Ê", "tilde.cap"),
            (0x1ED6, "Ô", "tilde.cap"),
            (0x1EB1, "ă", "grave"),
        ]:
            base = m[ord(letter)]
            body = outline(t, base)
            mark = outline(t, accent)
            l, b, r, h = mark.bounds
            adv = t["hmtx"][base][0]
            x = (adv - l - r) / 2
            y = body.bounds[3] + 30 - b
            put(cp, f"uni{cp:04X}", merge(body, mark.transform(1, 0, 0, 1, x, y)), adv)
    t.setGlyphOrder(list(gly.glyphOrder))


def make(key, base, w):
    t = TTFont(OLD / base, recalcTimestamp=False)
    width, height, lean, space, *_ = SPECS[key]
    notice = t["name"].getDebugName(0)
    if key in ("SignalCode", "Code"):
        notice += "\n" + mono(t, w)
    numerals(t, key, w)
    complete(t, key)
    for n in {t.getBestCmap().get(i) for i in [32, 160]} - {None}:
        adv, side = t["hmtx"][n]
        t["hmtx"][n] = (round(adv * space), side)
    layout = SimpleNamespace(width=width, height=height, lean=lean, family="Haji " + key + " Next")
    Layout(layout).apply(t)
    if key == "Proof":
        proof(t)
    if key == "SignalCode":
        paint(t)
    if key in ("Pocket", "Rava"):
        for table, field in [("hhea", "lineGap"), ("OS/2", "sTypoLineGap")]:
            setattr(t[table], field, max(getattr(t[table], field), round(t["head"].unitsPerEm * 0.08)))
    t["name"].setName(notice + "\n" + COPYRIGHT + " (modifications)", 0, 3, 1, 0x409)
    add_file_style(
        t, layout, w, "Readable experiment based on " + base + " with new Persian figures and spacing."
    )
    # Smart dropout control for unhinted outlines, identical to the Kadr source.
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables.ttProgram import Program

    t["prep"] = newTable("prep")
    t["prep"].program = Program()
    t["prep"].program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"])
    cmap = t.getBestCmap()
    if 160 in cmap:
        t["hmtx"][cmap[160]] = t["hmtx"][cmap[32]]
    t["OS/2"].fsType = 0
    t["post"].italicAngle = 0
    t["name"].removeNames(platformID=1)
    if not t["glyf"][".notdef"].numberOfContours:
        em = t["head"].unitsPerEm
        t["glyf"][".notdef"] = glyph_for(
            cut(box(0.05 * em, 0, 0.49 * em, 0.7 * em), box(0.11 * em, 0.06 * em, 0.37 * em, 0.58 * em))
        )
        t["hmtx"][".notdef"] = (round(0.59 * em), round(0.05 * em))
    if key in ("SignalCode", "Code"):
        t["OS/2"].panose.bFamilyType = 2
        t["OS/2"].panose.bProportion = 9
    for sub in t["cmap"].tables:
        if sub.isUnicode():
            for cp in (0x18F, 0x393, 0x3A0):
                if cp in sub.cmap and not t["glyf"][sub.cmap[cp]].numberOfContours:
                    del sub.cmap[cp]

    t["OS/2"].usWinAscent = max(
        t["OS/2"].usWinAscent, max(getattr(t["glyf"][g], "yMax", 0) for g in t.getGlyphOrder())
    )
    t["OS/2"].usWinDescent = max(
        t["OS/2"].usWinDescent, -min(getattr(t["glyf"][g], "yMin", 0) for g in t.getGlyphOrder())
    )
    name = "Haji" + key + "Next-" + STYLES[w] + ".ttf"
    t.save(PRO / name)

    return name


def main():
    PRO.mkdir(parents=True, exist_ok=True)
    catalog = []
    for key, spec in SPECS.items():
        family = next(f for f in BASE if f["id"] == (key if key in {x["id"] for x in BASE} else "Kadr"))
        files = {}
        for w, base in family["files"].items():
            if key in ("SignalCode", "Proof") and w != "400":
                continue
            files[w] = make(key, base, int(w))
            print(key, w, flush=True)
        # Identical Win metrics for every weight prevent line jumps during UI changes.
        faces = [TTFont(PRO / f, recalcTimestamp=False) for f in files.values()]
        for field in ("usWinAscent", "usWinDescent"):
            limit = max(getattr(t["OS/2"], field) for t in faces)
            for t in faces:
                setattr(t["OS/2"], field, limit)
        for t, name in zip(faces, files.values()):
            t.save(PRO / name)
            t.flavor = "woff2"
            t.save(PRO / name.replace(".ttf", ".woff2"))
        catalog.append(
            dict(id=key, label=spec[-1], files=files, origin=family["id"], base=family["base"])
        )
    (PRO / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
