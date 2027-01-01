"""Press 0.310. Use only our published Next kit. Do not fetch any commercial files."""

import csv
import json
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile

import ots
from fontTools.ttLib import TTFont

from .audit import AR, EN, FA, shape
from .bundle import pack
from .ink import box, cut, glyph_for, merge
from .redraw import outline

OUT = Path("docs/desk")
BASE = Path("docs/next/Haji-Next.zip")
# zero width / height (em), corner radius ratio, shear, period (em), 7/8 height scale
DESIGN = {
    "Kadr": (0.302, 0.318, 0.32, 0, 0.112, 1.00),
    "Rava": (0.298, 0.348, 0.50, 0, 0.106, 0.98),
    "Pixel": (0.3125, 0.3125, 0, 0, 0.125, 1),
    "Zarb": (0.37, 0.354, 0.17, 0, 0.154, 1.03),
    "Boresh": (0.280, 0.371, 0.12, 0.17, 0.134, 1.04),
    "Moj": (0.354, 0.315, 0.50, -0.13, 0.124, 0.97),
    "Pocket": (0.354, 0.366, 0.37, 0, 0.132, 1.045),
    "Code": (0.294, 0.340, 0.19, 0, 0.112, 1.00),
}


def recut(t, key, w):
    key = {"Proof": "Kadr", "SignalCode": "Code"}.get(key, key)
    up = t["head"].unitsPerEm
    m = t.getBestCmap()
    gly = t["glyf"]
    metrics = t["hmtx"]
    x, y, r, slant, d, stretch = DESIGN[key]

    def width(c):
        return metrics[m[ord(c)]][0]

    def setpath(c, path):
        g = m[ord(c)]
        gly[g] = glyph_for(path)
        gly[g].recalcBounds(gly)
        metrics[g] = (width(c), gly[g].xMin)

    def center(c, path, dy=0):
        l, _b, x, _h = path.bounds
        return path.transform(1, 0, 0, 1, (width(c) - x - l) / 2, dy)

    for c in "۰٠":
        a = min(x * up, (width(c) - up * 0.018) / (1 + abs(slant)))
        b = y * up
        if key == "Pixel":
            a = b = 10 * up / 32
        thick = min(a, b) * (0.185 + (w - 400) * 0.00014)
        if key == "Pixel":
            thick = (2 if w < 600 else 3) * up / 32
        corner = min(a, b) * r
        outer = box(0, 0, a, b, corner, key in ("Zarb", "Code"))
        inner = box(
            thick,
            thick,
            a - 2 * thick,
            b - 2 * thick,
            max(0, corner - 0.75 * thick),
            key == "Zarb",
        )
        symbol = cut(outer, inner).transform(1, 0, slant, 1, 0, 0)
        setpath(c, center(c, symbol, up * (0.25 if key == "Pixel" else 0.263) - b / 2))
    for fa, ar in zip("۷۸", "٧٨"):
        path = outline(t, m[ord(fa)])
        left, _bot, right, _top = path.bounds
        scale = min(1, (min(width(fa), width(ar)) - 0.025 * up) / (right - left))
        if key == "Pixel":
            scale = 1
        path = path.transform(scale, 0, 0, stretch, 0, 0)
        for c in (fa, ar):
            setpath(c, center(c, path))
    for c in ".:":
        sz = up * (d + (w - 400) * 0.000065)
        if key == "Pixel":
            sz = up / 32 * (4 if w <= 500 else 5)
        dot = box(0, 0, sz, sz, sz * r, key in ("Zarb", "Code"))
        path = (
            dot
            if c == "."
            else merge(
                dot.transform(1, 0, 0, 1, 0, up * 0.052),
                dot.transform(1, 0, 0, 1, 0, up * 0.385),
            )
        )
        setpath(c, center(c, path.transform(1, 0, slant, 1, 0, 0)))
    for n in t["name"].names:
        if n.nameID in (1, 3, 4, 5, 6, 16):
            n.string = (
                n.toUnicode()
                .replace("Next", "Press")
                .replace("0.300", "0.310")
                .encode(n.getEncoding())
            )
    t["head"].fontRevision = 0.31


def main():
    report = StringIO()
    rows = csv.writer(report, lineterminator="\n")
    rows.writerow(
        [
            "family",
            "weight",
            "ttf",
            "base_sha256",
            "ttf_sha256",
            "woff2_sha256",
            "fa_glyphs",
            "ar_glyphs",
            "en_glyphs",
            "mixed_glyphs",
            "spacing_matches",
            "zero_contours",
            "period_contours",
        ]
    )
    samples = [
        (FA, "fa"),
        (AR, "ar"),
        (EN, "en"),
        ("پچژگکی می‌نویسم. ۷۸ ٧٨ ٠۰ A7:80! حُبّ", "fa"),
    ]
    with ZipFile(BASE) as z:
        files = {n: z.read(n) for n in z.namelist() if n.startswith("licenses/")}
        files["README.txt"] = (
            z.read("README.txt")
            + b"\nPress 0.310 experimental, based on Next 0.300. Modified punctuation and Persian/Arabic figures. Keep the included licenses.\n"
        )
        catalog = json.loads(z.read("catalog.json"))
        for family in catalog:
            for w, name in family["files"].items():
                before = z.read(name)
                font = TTFont(BytesIO(before), recalcTimestamp=False)
                recut(font, family["id"], int(w))
                new = name.replace("Next", "Press")
                family["files"][w] = new
                for ext in ("ttf", "woff2"):
                    buf = BytesIO()
                    font.flavor = None if ext == "ttf" else ext
                    font.save(buf)
                    files[new.replace("ttf", ext)] = buf.getvalue()
                raw = files[new]
                web = files[new.replace("ttf", "woff2")]
                t = TTFont(BytesIO(web), checkChecksums=2)
                t.ensureDecompiled()
                t.flavor = None
                buf = BytesIO()
                t.save(buf)
                for text, lang in samples:
                    ref = shape(before, text, lang)
                    assert (
                        ref
                        == shape(raw, text, lang)
                        == shape(buf.getvalue(), text, lang)
                    ), (name, text)
                for lang in ("fa", "ar"):
                    assert shape(raw, "بب", lang) != shape(raw, "ب‌ب", lang)
                m = t.getBestCmap()
                assert all(t["glyf"][m[ord(c)]].numberOfContours == 2 for c in "٠۰")
                assert t["glyf"][m[46]].numberOfContours == 1
                temp = Path("build/press") / new
                temp.parent.mkdir(exist_ok=True, parents=True)
                for file, content in [(temp, raw), (temp.with_suffix(".woff2"), web)]:
                    file.write_bytes(content)
                    ots.sanitize(str(file), capture_output=True)
                rows.writerow(
                    [
                        family["id"],
                        w,
                        new,
                        *[sha256(b).hexdigest() for b in (before, raw, web)],
                        *[len(shape(raw, s, l)) for s, l in samples],
                        True,
                        2,
                        1,
                    ]
                )
                print(new, flush=True)
    files["catalog.json"] = json.dumps(catalog, ensure_ascii=False, indent=2)
    files["proof.csv"] = report.getvalue()
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "proof.csv").write_text(report.getvalue())
    pack(OUT / "Haji-Press.zip", files)


if __name__ == "__main__":
    main()
