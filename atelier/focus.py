"""Five bilingual trials. All paths originate in Press or pinned OFL sources."""

import csv
import json
import string
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import ots
import uharfbuzz as hb
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from .audit import AR, EN, FA, shape, width
from .bundle import pack
from .ink import box, cut, dots, glyph_for
from .model import STYLES
from .press import OUT
from .redraw import outline

SOURCES = json.loads(Path("sources/focus/inputs.json").read_text())
# Latin font, target cap height, tracking, space scale, weight-matched Arabic point shape
FIVE = {
    "Boresh": ("barlowcondensed", 0.705, 0.008, 0.97, "slash"),
    "Rava": ("lora", 0.585, 0.009, 1.015, "diamond"),
    "Kadr": ("inter", 0.677, 0.008, 0.98, "disc"),
    "Zarb": ("archivo", 0.708, 0.004, 0.96, "cut"),
    "Pixel": ("oxanium", 0.65625, 0.016, 1.035, None),
}
ALPHABET = string.ascii_letters + string.digits


def fetch(key):
    for name, meta in SOURCES[key]["files"].items():
        p = Path(".cache/focus") / name
        p.parent.mkdir(parents=True, exist_ok=True)
        data = p.read_bytes() if p.exists() else urlopen(meta["url"], timeout=45).read()
        assert sha256(data).hexdigest() == meta["sha256"]
        if not p.exists():
            p.write_bytes(data)
        yield p


def kerning(t, src, scale):
    buf = BytesIO()
    src.save(buf)
    f = hb.Font(hb.Face(buf.getvalue()))

    def advance(text):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(f, b, {"liga": False, "calt": False, "clig": False})
        return sum(p.x_advance for p in b.glyph_positions)

    widths = {c: advance(c) for c in ALPHABET}
    pairs = []
    for a in ALPHABET:
        for b in ALPHABET:
            diff = round(scale * (advance(a + b) - widths[a] - widths[b]))
            if diff:
                pairs.append(f"pos hf{a} hf{b} {diff};")
    if pairs:
        tmp = TTFont()
        tmp.setGlyphOrder(t.getGlyphOrder()[:])
        addOpenTypeFeaturesFromString(
            tmp, "feature kern {\n" + "\n".join(pairs) + "\n} kern;"
        )
        table = t["GPOS"].table
        first = len(table.LookupList.Lookup)
        table.LookupList.Lookup.extend(tmp["GPOS"].table.LookupList.Lookup)
        table.LookupList.LookupCount = len(table.LookupList.Lookup)
        ids = list(range(first, table.LookupList.LookupCount))
        for rec in table.FeatureList.FeatureRecord:
            if rec.FeatureTag == "kern" and first not in rec.Feature.LookupListIndex:
                rec.Feature.LookupListIndex.extend(ids)
                rec.Feature.LookupCount = len(rec.Feature.LookupListIndex)
    return len(pairs)


def change(t, family, w, paths):
    source, cap, track, space, style = FIVE[family]
    filename = next(
        p
        for p in paths
        if p.suffix == ".ttf"
        and (
            source != "barlowcondensed"
            or p.name.endswith("-" + STYLES[w] + "Italic.ttf")
        )
    )
    src = TTFont(filename, recalcTimestamp=False)
    if "fvar" in src:
        axes = {
            a.axisTag: {"opsz": 14, "wdth": 109, "wght": w}[a.axisTag]
            for a in src["fvar"].axes
        }
        instantiateVariableFont(src, axes, inplace=True)
    up = t["head"].unitsPerEm
    scale = up * cap / src["OS/2"].sCapHeight
    gly = t["glyf"]
    mtx = t["hmtx"]
    base = src.getBestCmap()
    m = t.getBestCmap()

    def put(g, path, adv):
        gly[g] = glyph_for(path)
        gly[g].recalcBounds(gly)
        mtx[g] = (round(adv), gly[g].xMin)

    if style:
        points = {
            "arabic_dot": 1,
            "arabic_2dots": 2,
            "arabic_3dots": 3,
            "arabic_3dots_a": -3,
        }
        if family == "Boresh":
            points = {
                "twodotshorizontalabovear": 2,
                "twodotshorizontalbelowar": 2,
                "threedotsupabovear": 3,
                "threedotsdownbelowar": -3,
            }
        for g, n in points.items():
            l, b, r, h = outline(t, g).bounds
            if family == "Boresh" and n == -3:
                # The original uses a tall pair of joined bars here. Three narrow
                # copies lose their gaps at reel sizes. Keep the centre/vertical box.
                centre = (l + r) / 2
                span = (h - b) * 1.10
                l, r = centre - span / 2, centre + span / 2
            put(g, dots(style, abs(n), l, b, r - l, h - b, n < 0), mtx[g][0])
    else:
        # Keep Pixel letter connections exactly on their grid. Enlarge the hollow zero.
        u = up / 32
        for c in "۰٠":
            g = m[ord(c)]
            adv = mtx[g][0]
            x = round((adv / u - 10) / 2) * u
            a = 2 if w < 600 else 3
            put(
                g,
                cut(
                    box(x, 2 * u, 10 * u, 12 * u),
                    box(x + a * u, (2 + a) * u, (10 - 2 * a) * u, (12 - 2 * a) * u),
                ),
                adv,
            )
    for name in {m[cp] for cp in (32, 160) if cp in m}:
        a, l = mtx[name]
        mtx[name] = (round(a * space), l)
    for ch in ALPHABET:
        gid = base[ord(ch)]
        g = "hf" + ch
        assert g not in mtx.metrics
        path = outline(src, gid).transform(scale, 0, 0, scale, track * up / 2, 0)
        if family == "Boresh" and ch == "0":
            # A condensed O and the donor zero nearly coincide at 14 px.
            # Cut an oblique, chamfered counter with a diagonal bridge.
            from .ink import merge, polygon

            adv = src["hmtx"][gid][0] * scale + track * up
            height = cap * up
            width = adv - 0.095 * up
            ink = (0.090 + 0.00016 * (w - 600)) * up
            shell = box(0, 0, width, height, 0.115 * up, True)
            opening = box(ink, ink, width - 2 * ink, height - 2 * ink, 0.040 * up, True)
            divider = polygon(
                (ink * 0.65, height * 0.36),
                (ink * 0.65, height * 0.48),
                (width - ink * 0.65, height * 0.64),
                (width - ink * 0.65, height * 0.52),
            )
            path = merge(cut(shell, opening), divider).transform(
                1, 0, 0.117, 1, (adv - width - height * 0.117) / 2, 0
            )
        put(g, path, src["hmtx"][gid][0] * scale + track * up)
        for sub in t["cmap"].tables:
            if sub.isUnicode() and sub.format in (4, 12):
                sub.cmap[ord(ch)] = g
    t.setGlyphOrder(list(gly.glyphOrder))
    pairs = kerning(t, src, scale)
    for n in t["name"].names:
        if n.nameID in (1, 3, 4, 5, 6, 16):
            n.string = (
                n.toUnicode()
                .replace("Press", "Focus")
                .replace("0.310", "0.400")
                .encode(n.getEncoding())
            )
    t["name"].setName(
        t["name"].getDebugName(0) + " / " + src["name"].getDebugName(0), 0, 3, 1, 1033
    )
    t["head"].fontRevision = 0.4
    t["OS/2"].sCapHeight = gly["hfH"].yMax
    t["OS/2"].sxHeight = gly["hfx"].yMax
    t["OS/2"].recalcAvgCharWidth(t)
    return filename.name, pairs


def main():
    with ZipFile(OUT / "Haji-Press.zip") as z:
        data = {n: z.read(n) for n in z.namelist() if n.startswith("licenses/")}
        data["licenses/foreign.json"] = Path("sources/focus/inputs.json").read_bytes()
        data["README.txt"] = (
            z.read("README.txt")
            + b"\nFocus 0.400, modified dot groups or zero and spacing. Latin companions for ASCII letters and digits, see focus.csv and licenses/foreign.json for attribution. OFL 1.1.\n"
        )
        report = StringIO()
        write = csv.writer(report, lineterminator="\n")
        write.writerow(
            [
                "family",
                "weight",
                "font",
                "latin_input",
                "pairs",
                "fa_before_px",
                "fa_after_px",
                "ar_before_px",
                "ar_after_px",
                "en_before_px",
                "en_after_px",
                "ttf_sha256",
                "woff2_sha256",
            ]
        )
        catalog = []
        for k in FIVE:
            family = next(x for x in json.loads(z.read("catalog.json")) if x["id"] == k)
            src = FIVE[k][0]
            paths = list(fetch(src))
            data["licenses/latin-" + src + "-OFL.txt"] = next(
                p.read_bytes() for p in paths if p.suffix == ".txt"
            )
            for w, original in family["files"].items():
                before = z.read(original)
                t = TTFont(BytesIO(before), recalcTimestamp=False)
                latin, pairs = change(t, k, int(w), paths)
                name = original.replace("Press", "Focus")
                family["files"][w] = name
                for ext in ("ttf", "woff2"):
                    t.flavor = None if ext == "ttf" else ext
                    p = Path("build/focus") / name.replace("ttf", ext)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    t.save(p)
                    ots.sanitize(str(p), capture_output=True)
                    data[p.name] = p.read_bytes()
                raw = data[name]
                web = data[name.replace("ttf", "woff2")]
                tt = TTFont(BytesIO(web), checkChecksums=2)
                tt.ensureDecompiled()
                tt.flavor = None
                stream = BytesIO()
                tt.save(stream)
                for s, lang in [
                    (FA, "fa"),
                    (AR, "ar"),
                    (EN, "en"),
                    ("گچ‌پژوهی ۰۷۸ ٠٧٨ Hello! 12:08", "fa"),
                    (ALPHABET, "en"),
                ]:
                    assert shape(raw, s, lang) == shape(stream.getvalue(), s, lang)
                for word, lang in [
                    ("پچژگکی", "fa"),
                    ("خانهٔ", "fa"),
                    ("می‌روم", "fa"),
                    ("مُحَمَّدٌ", "ar"),
                    ("العَرَبِيَّةُ", "ar"),
                ]:
                    assert shape(before, word, lang) == shape(raw, word, lang), (
                        name,
                        word,
                    )
                assert shape(raw, "ب‌ب") != shape(raw, "بب")
                assert len(shape(raw, ALPHABET, "en")) == 62
                write.writerow(
                    [
                        k,
                        w,
                        name,
                        latin,
                        pairs,
                        *[
                            width(b, text, lang)
                            for text, lang in [(FA, "fa"), (AR, "ar"), (EN, "en")]
                            for b in (before, raw)
                        ],
                        sha256(raw).hexdigest(),
                        sha256(web).hexdigest(),
                    ]
                )
                print(name, pairs, flush=True)
            catalog.append(family)
    data["focus.csv"] = report.getvalue()
    data["catalog.json"] = json.dumps(catalog, ensure_ascii=False, indent=2)
    (OUT / "focus.csv").write_text(report.getvalue())
    pack(OUT / "Haji-Focus.zip", data)


if __name__ == "__main__":
    main()
