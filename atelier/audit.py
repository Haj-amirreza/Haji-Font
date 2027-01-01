"""Write live results, keeping warnings from upstream or incomplete checks visible."""

import csv, json
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import ots
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from .readable import PRO, OLD, BASE
from scripts.check import inspect_font

FA = "مِهْرِ خانهٔ ما، پژوهشگر می‌رود. پ چ ژ گ ک ی ۰۷۸ ۱۴۰۵"
AR = "اللُّغَةُ العَرَبِيَّةُ، فِي بَيْتِي أَهْلًا وَسَهْلًا ٠١٢٣٤٥٦٧٨٩؟"
EN = "Editor 0O 1lI AV To 0123456789"
REPORT = Path("docs/next")


def shape(data, s, lang="fa", calt=1):
    f = hb.Font(hb.Face(data))
    b = hb.Buffer()
    b.add_str(s)
    b.guess_segment_properties()
    b.language = lang
    hb.shape(f, b, {"calt": calt})
    assert b.glyph_infos and all(i.codepoint != 0 for i in b.glyph_infos), (lang, s)
    return [
        (g.codepoint, p.x_advance, p.x_offset, p.y_offset)
        for g, p in zip(b.glyph_infos, b.glyph_positions)
    ]


def width(data, s, lang):
    return round(sum(p[1] for p in shape(data, s, lang)) * 16 / hb.Face(data).upem, 2)


def run():
    REPORT.mkdir(exist_ok=True, parents=True)
    records = []
    for fam in json.loads((PRO / "catalog.json").read_text()):
        src = next(f for f in BASE if f["id"] == fam["origin"])
        for w, name in fam["files"].items():
            file = PRO / name
            old = (OLD / src["files"][w]).read_bytes()
            data = file.read_bytes()
            assert inspect_font(file) == ["", "", "", True, True], name
            for path in (file, file.with_suffix(".woff2")):
                ots.sanitize(str(path), capture_output=True)
            t = TTFont(file, checkChecksums=2)
            t.ensureDecompiled()
            assert t["OS/2"].usWeightClass == int(w)
            web = TTFont(file.with_suffix(".woff2"))
            web.flavor = None
            stream = BytesIO()
            web.save(stream)
            dual = stream.getvalue()
            for lang, text in [
                ("fa", FA),
                ("ar", AR),
                ("en", EN),
                ("fa", "یکی 12 A! می‌رسد؛ ۰. ۷۸"),
                ("fa", "خانۀ کوچک"),
            ]:
                assert shape(data, text, lang) == shape(dual, text, lang), (name, text)
            for lang in ["fa", "ar"]:
                assert shape(data, "بب", lang) != shape(data, "ب‌ب", lang)
            for s in ["۰.۷۸", "٠.٧٨"]:
                assert len(set(t.getBestCmap()[ord(c)] for c in s)) == 4
            if fam["id"] == "Pocket":
                assert len({i[1] for i in shape(data, "۰۱۲۳۴۵۶۷۸۹")}) == 1
            if "Code" in fam["id"]:
                chars = "".join(map(chr, range(32, 127))) + " if (a == b) => ffi() /* */ !== vs 01lI"
                pos = shape(data, chars, "en")
                assert len(chars) == len(pos) and len({i[1] for i in pos}) == 1
            if fam["id"] == "SignalCode":
                assert t["COLR"].version == 1 and "CPAL" in t
                for pair in ("==", "!=", "=>", "&&", "||", "//"):
                    assert shape(data, pair, "en") != shape(data, pair, "en", 0)
            if fam["id"] == "Proof":
                for text in ["من  تو", "من ،"]:
                    before = shape(data, text, calt=0)
                    after = shape(data, text)
                    assert before != after and [p[1:] for p in before] == [p[1:] for p in after]
                for text in [AR, FA, "می‌روم پَچْ ژِ گُ"]:
                    assert shape(data, text) == shape(
                        (PRO / "HajiKadrNext-Regular.ttf").read_bytes(), text
                    )
            records.append(
                [
                    name,
                    w,
                    sha256(old).hexdigest(),
                    sha256(data).hexdigest(),
                    sha256(file.with_suffix(".woff2").read_bytes()).hexdigest(),
                    len(t.getGlyphOrder()),
                    *(
                        width(font, text, lang)
                        for text, lang in [(FA, "fa"), (AR, "ar"), (EN, "en")]
                        for font in [old, data]
                    ),
                ]
            )
            print(name, flush=True)
    with (REPORT / "proof.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [
                [
                    "face",
                    "weight",
                    "old_sha",
                    "new_sha",
                    "web_sha",
                    "glyphs",
                    "fa_old_px",
                    "fa_new_px",
                    "ar_old_px",
                    "ar_new_px",
                    "en_old_px",
                    "en_new_px",
                ],
                *records,
            ]
        )


def bakery(folder=Path("build/bakery"),expected=10,target=None):
    result = {}
    for path in sorted(folder.glob("*.json")):
        r = json.loads(path.read_text())
        counts = Counter()
        for section in r["sections"]:
            for check in section["checks"]:
                if check["result"] in ("WARN", "FAIL", "ERROR"):
                    counts[check["result"] + " " + check["key"][1].split(":")[-1].strip(">")] += 1
        result[path.stem] = dict(counts=r["result"], findings=counts)
    assert len(result) == expected
    (target or REPORT / "bakery.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    run()
