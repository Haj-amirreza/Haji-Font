"""Second cuts and inscription-inspired Persian families. Build from source."""

import csv
import json
import sys
from dataclasses import replace
from pathlib import Path

from .builder import Foundry, add_file_style
from .bundle import pack
from .letterforms import SERIES, face, raster, verify
from .model import ROOT, Direction
from .sources import SOURCES

OUT = Path("build/orbits")
WEB = Path("docs/orbits")
VERSION = "0.600"


def designs():
    with open("sources/orbits/series.csv", encoding="utf8") as src:
        for row in csv.DictReader(src):
            for key in ("start", "end", "width", "height", "lean"):
                row[key] = int(row[key])
            yield Direction(**row)


NEW = tuple(designs())

# Re-instantiate at optical weight limits, before mark replacement and GPOS scaling.
EDITS = {
    "Nabz": (
        598,
        869,
        104,
        98,
        0,
        "cut",
        "نقطهٔ هشت‌ضلعی و وزن سیاه کمی سبک‌تر برای بازتر ماندن چشم‌ها",
    ),
    "Hoosha": (400, 750, 100, 102, 0, "disc", "نقطهٔ گرد و کشیدگی عمودی بیشتر برای متن"),
    "Bogzar": (410, 624, 117, 96, 2, "seed", "نوک بذری و عرض کمتر برای سطرهای کوتاه‌تر"),
    "Ravaq": (
        406,
        665,
        100,
        110,
        0,
        "lozenge",
        "لوزی کم‌ارتفاع و فاصلهٔ عمودی فشرده‌تر برای ترکیب چندسطری",
    ),
}


def edition(d, small=False):
    if d in NEW:
        if not small:
            return d
        return replace(
            d,
            latin=d.latin + "Small",
            design="نسخهٔ ریز با نقطه‌های درشت‌تر، فاصلهٔ باز و جزئیات کمتر",
        )
    return replace(d, latin=d.latin + "V2")


def build_face(d, w, small):
    if d.base == "grid":
        from .compass import Compass

        builder = Foundry(d, w)
        builder.ar = Compass(d, w, small)
        t = builder.draw().build()
        raster(t)
        t["OS/2"].ulCodePageRange1 = 1 << 6
    else:
        start, end, width, height, lean, dots, _ = EDITS[d.latin]
        tuned = replace(
            d, start=start, end=end, width=width, height=height, lean=lean, dots=dots
        )
        assert tuned.weights == d.weights
        t = face(tuned, w)
    cut = edition(d, small)
    add_file_style(t, cut, w, t["name"].getDebugName(10) or "Haji Font Project")
    t["head"].fontRevision = float(VERSION)
    for key, value in [
        (5, "Version " + VERSION),
        (3, VERSION + ";HAJI;" + t["name"].getDebugName(6)),
    ]:
        t["name"].setName(value, key, 3, 1, 0x409)
    return t


def family(d, small=False):
    cut = edition(d, small)
    OUT.mkdir(exist_ok=True, parents=True)
    WEB.mkdir(exist_ok=True, parents=True)
    print("drawing", cut.latin, flush=True)
    faces = [build_face(d, w, small) for w in d.weights]
    # Reserve headroom for stacked vocalization and underdots measured from
    # the proof strings. Values are em fractions and consistent across weights.
    above, below = {
        "Parseh": (1.26, 0.73),
        "Taq": (1.20, 0.76),
        "Mahoor": (1.14, 0.70),
        "Ravaq": (1.82, 0.79),
        "Bogzar": (1.16, 0.49),
        "Nabz": (1.26, 0.60),
        "Hoosha": (1.26, 0.53),
        "IranBlock": (1.13, 0.87),
        "Paeiz": (1.13, 0.87),
        "Sazgar": (1.26, 0.71),
        "Pooya": (1.14, 0.76),
    }.get(d.latin, (1.14, 0.67))
    for t in faces:
        em = t["head"].unitsPerEm
        os = t["OS/2"]
        os.sTypoAscender = t["hhea"].ascent = max(
            os.sTypoAscender, t["hhea"].ascent, round(em * above)
        )
        os.sTypoDescender = t["hhea"].descent = min(
            os.sTypoDescender, t["hhea"].descent, -round(em * below)
        )
        os.usWinAscent = max(os.usWinAscent, os.sTypoAscender)
        os.usWinDescent = max(os.usWinDescent, -os.sTypoDescender)
    for table, key, op in [
        ("OS/2", "sTypoAscender", max),
        ("OS/2", "sTypoDescender", min),
        ("hhea", "ascent", max),
        ("hhea", "descent", min),
    ]:
        limit = op(getattr(t[table], key) for t in faces)
        for t in faces:
            setattr(t[table], key, limit)
    for field, bound, sign in [
        ("usWinAscent", "yMax", 1),
        ("usWinDescent", "yMin", -1),
    ]:
        high = max(
            sign * getattr(t["glyf"][g], bound, 0)
            for t in faces
            for g in t.getGlyphOrder()
        )
        limit = max(high + 32, max(getattr(t["OS/2"], field) for t in faces))
        for t in faces:
            setattr(t["OS/2"], field, limit)
    files = {}
    checks = []
    for w, t in zip(d.weights, faces, strict=True):
        p = OUT / cut.filename(w)
        t.save(p)
        t.flavor = "woff2"
        t.save(p.with_suffix(".woff2"))
        checks.append(verify(cut, w, p))
        for f in [p, p.with_suffix(".woff2")]:
            files[f.name] = f.read_bytes()
    src = SOURCES.get(d.base)
    files["OFL.txt"] = ((src.folder if src else ROOT) / "OFL.txt").read_bytes()
    note = EDITS[d.latin][-1] if d.latin in EDITS else cut.design
    if d not in NEW and d.base == "grid":
        note += "\nبازطراحی چشم، فاصله‌های کناری و نسبت ارتفاع و ضخامت در نسخهٔ دوم"
    files["README.txt"] = (
        cut.family
        + " · "
        + VERSION
        + "\n"
        + note
        + "\n"
        + d.phrase
        + "\nبرای نصب فایل TTF را باز کنید. برای وب از WOFF2 همان وزن استفاده کنید.\n"
        + (
            "Source: " + src.url
            if src
            else "Original construction: Haji Font Project / atelier.compass"
        )
    ).encode()
    pack(WEB / f"Haji-{cut.latin}.zip", files)
    (OUT / (cut.latin + ".json")).write_text(json.dumps(checks))
    print("verified", cut.latin, flush=True)


if __name__ == "__main__":
    for d in (*NEW, *SERIES):
        if not sys.argv[1:] or d.latin in sys.argv[1:]:
            family(d)
            if d in NEW:
                family(d, True)
