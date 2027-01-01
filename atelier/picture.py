"""Original OpenType word-to-landscape tiles, and numeric mini bars."""

import json
from base64 import b64encode
from io import BytesIO
from pathlib import Path as Folder
from string import ascii_lowercase

import ots
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from .audit import shape
from .builder import COPYRIGHT, EPOCH, OFL
from .bundle import pack
from .ink import Path, box, circle, cut, glyph_for, merge, stroke
from .ink import polygon as poly
from .letterforms import OUT, ROOT, WEB, raster

PALETTE = [
    "ffd976",
    "f68157",
    "fff5d6",
    "8598cc",
    "505681",
    "293555",
    "167e76",
    "72c69f",
    "d85448",
    "4eaec7",
]
PALETTES = [
    PALETTE,
    [
        "ffe592",
        "db644b",
        "fff4db",
        "bd7893",
        "8c456a",
        "441b43",
        "923654",
        "f39565",
        "cd404c",
        "a569a0",
    ],
    [
        "e7ffc1",
        "51b5b3",
        "f6feee",
        "6086ba",
        "405a8d",
        "132d50",
        "066462",
        "60bba4",
        "117c8e",
        "65c3cf",
    ],
]
LABELS = [
    "خورشید",
    "ماه",
    "ابر",
    "پرنده",
    "قله",
    "تپه",
    "کاج",
    "خانه",
    "برج",
    "دریا",
    "پل",
    "شهر",
]


def pine(x, y, h):
    return merge(
        box(x - 0.03 * h, y, 0.06 * h, h * 0.45),
        *(
            poly((x - w * h, y + b * h), (x, y + t * h), (x + w * h, y + b * h))
            for w, b, t in [(0.32, 0.16, 0.69), (0.25, 0.42, 0.84), (0.18, 0.64, 1)]
        ),
    )


def star(x, y, r):
    return poly(
        *[
            (x + a * r, y + b * r)
            for a, b in [
                (0, 1),
                (0.26, 0.27),
                (1, 0),
                (0.26, -0.27),
                (0, -1),
                (-0.26, -0.27),
                (-1, 0),
                (-0.26, 0.27),
            ]
        ]
    )


def bird(x, y, s):
    return stroke(
        [
            (x - s, y + s * 0.4),
            (x - s * 0.4, y + s * 0.4, x, y),
            (x + s * 0.4, y + s * 0.4, x + s, y + s * 0.4),
        ],
        s * 0.15,
        "round",
    )


def landscape():
    ground = poly((0, 0), (0, 194), (320, 100, 620, 300, 1000, 194), (1000, 0))
    windows = merge(
        *(box(x, y, 44, 64) for x in (148, 245, 495, 585, 816) for y in (268, 382, 496))
    )
    sky = merge(
        box(0, 0, 1000, 194),
        box(90, 120, 260, 485),
        box(425, 110, 260, 650),
        box(765, 135, 164, 431),
        box(548, 668, 17, 202),
    )
    scenes = {
        "sun": [
            (0, circle(499, 572, 325)),
            (1, poly((0, 190), (345, 478), (690, 192))),
            (8, poly((320, 190), (720, 351), (1000, 190))),
        ],
        "moon": [
            (0, cut(circle(487, 588, 271), circle(615, 691, 241))),
            (2, merge(star(773, 562, 73), star(146, 732, 42), star(716, 870, 41))),
        ],
        "cloud": [
            (
                2,
                merge(
                    box(94, 461, 802, 191, 91),
                    circle(374, 638, 180),
                    circle(627, 587, 122),
                ),
            ),
            (3, merge(box(270, 371, 439, 27, 13), box(455, 288, 272, 23, 10))),
        ],
        "bird": [
            (5, merge(bird(279, 560, 147), bird(692, 681, 183), bird(611, 407, 87)))
        ],
        "peak": [
            (3, poly((0, 192), (285, 641), (675, 180))),
            (4, poly((65, 170), (585, 907), (1000, 189))),
            (
                2,
                poly(
                    (399, 643),
                    (585, 907),
                    (727, 661),
                    (610, 714),
                    (559, 626),
                    (521, 687),
                ),
            ),
        ],
        "hill": [
            (7, poly((0, 194), (55, 510, 380, 695, 763, 149))),
            (6, poly((274, 141), (628, 633, 961, 481, 1000, 194))),
        ],
        "pine": [
            (6, merge(pine(219, 165, 465), pine(775, 129, 487))),
            (5, pine(502, 162, 684)),
        ],
        "home": [
            (5, box(673, 465, 65, 245)),
            (2, poly((217, 140), (217, 497), (500, 757), (783, 497), (783, 140))),
            (8, stroke([(157, 459), (500, 754), (847, 459)], 69)),
            (
                4,
                merge(
                    box(418, 144, 164, 280, 67),
                    box(623, 330, 87, 95),
                    box(291, 330, 87, 95),
                ),
            ),
        ],
        "tower": [
            (
                2,
                merge(
                    poly((322, 151), (412, 689), (588, 689), (675, 151)),
                    box(371, 664, 258, 141),
                ),
            ),
            (
                8,
                merge(
                    poly((334, 794), (500, 957), (666, 794)),
                    poly((370, 425), (391, 543), (611, 543), (632, 425)),
                ),
            ),
            (5, merge(box(349, 633, 302, 42), box(445, 699, 110, 94, 22))),
        ],
        "sea": [
            (9, poly((0, 185), (219, 799, 533, 36, 1000, 300), (1000, 110), (0, 110))),
            (
                2,
                merge(
                    poly((561, 420), (561, 782), (371, 420)),
                    poly((612, 420), (612, 692), (751, 420)),
                ),
            ),
            (1, poly((320, 381), (811, 381), (733, 286), (404, 286))),
        ],
        "bridge": [
            (
                4,
                cut(
                    box(0, 165, 1000, 287),
                    merge(*(circle(x, 171, 124) for x in (172, 500, 828))),
                ),
            ),
            (1, box(0, 450, 1000, 42)),
        ],
        "city": [(4, sky), (0, windows)],
    }
    return {key: layers + [(5, ground)] for key, layers in scenes.items()}


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    glyphs = {
        ".notdef": glyph_for(cut(box(80, 130, 570, 735), box(145, 195, 440, 605))),
        "space": glyph_for(Path()),
    }
    cmap = {32: "space", 160: "space"}
    letters = [
        "25755",
        "65656",
        "34443",
        "65556",
        "74647",
        "74644",
        "34553",
        "55755",
        "72227",
        "11152",
        "55655",
        "44447",
        "57755",
        "57775",
        "25552",
        "65644",
        "25573",
        "65655",
        "34216",
        "72222",
        "55557",
        "55552",
        "55775",
        "55255",
        "55222",
        "71247",
    ]
    for ch, bitmap in zip(ascii_lowercase, letters):
        glyphs[ch] = glyph_for(
            merge(
                *(
                    box(x * 110 + 35, 200 + (4 - y) * 110, 110, 110)
                    for y, row in enumerate(bitmap)
                    for x in range(3)
                    if int(row) & (4 >> x)
                )
            )
        )
        cmap[ord(ch)] = cmap[ord(ch.upper())] = ch
    tiles = landscape()
    rules = []
    layers = {}
    for key, parts in tiles.items():
        name = "view." + key
        rules.append(f"sub {' '.join(key)} by {name};")
        layers[name] = []
        glyphs[name] = glyph_for(merge(*(p for _, p in parts)))
        for i, (color, p) in enumerate(parts):
            layer = name + f".l{i}"
            glyphs[layer] = glyph_for(p)
            layers[name].append((layer, color))
    for i in range(10):
        name = f"bar{i}"
        for code in [48, 0x660, 0x6F0]:
            cmap[code + i] = name
        glyphs[name] = glyph_for(box(20, 0, 168, 62 + 95 * i, 23))
        layers[name] = [(name, 6 if i < 6 else 1 if i < 9 else 8)]
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {
            n: (
                1000 if n.startswith("view.") else 210 if n.startswith("bar") else 400,
                getattr(g, "xMin", 0),
            )
            for n, g in glyphs.items()
        }
    )
    fb.setupHorizontalHeader(ascent=1000, descent=0)
    fb.setupNameTable(
        {
            0: COPYRIGHT,
            1: "Haji Picture",
            2: "Regular",
            3: "1.000;HAJI;HajiPicture-Regular",
            4: "Haji Picture Regular",
            5: "Version 1.000",
            6: "HajiPicture-Regular",
            13: OFL,
            14: "https://openfontlicense.org/",
        },
        mac=False,
    )
    fb.setupOS2(
        version=4,
        sTypoAscender=1000,
        sTypoDescender=0,
        usWinAscent=1000,
        usWinDescent=0,
        fsSelection=192,
    )
    fb.setupPost()
    fb.setupMaxp()
    t = fb.font
    raster(t)
    t["head"].created = t["head"].modified = EPOCH
    t.recalcTimestamp = False
    t["COLR"] = buildCOLR(layers, version=0, glyphMap=t.getReverseGlyphMap())
    t["CPAL"] = buildCPAL(
        [
            [tuple(v / 255 for v in bytes.fromhex(h)) + (1.0,) for h in palette]
            for palette in PALETTES
        ]
    )
    addOpenTypeFeaturesFromString(
        t,
        "languagesystem DFLT dflt; languagesystem latn dflt; feature rlig {"
        + "\n".join(rules)
        + "} rlig;",
    )
    cmds = dict(zip(tiles, LABELS, strict=True))
    files = {
        "OFL.txt": (ROOT / "OFL.txt").read_bytes(),
        "README.txt": (
            """حاجی تصویرساز
Haji Picture Regular
در حالت چپ‌به‌راست و با فاصلهٔ حروف صفر، واژه‌ها را بدون فاصله تایپ کنید.
peaksunpinehome
01287459
رنگ به پشتیبانی COLR/CPAL و تبدیل واژه به پشتیبانی OpenType rlig نیاز دارد.
عددهای فارسی و انگلیسی ستون می‌سازند. این قلم نمادین است و برای متن عادی طراحی نشده است.
"""
            + "\n".join(k + " — " + v for k, v in cmds.items())
        ).encode(),
    }
    for ext in ["ttf", "woff2"]:
        p = OUT / ("HajiPicture-Regular." + ext)
        t.flavor = None if ext == "ttf" else ext
        t.save(p)
        ots.sanitize(str(p), capture_output=True, check=True)
        files[p.name] = p.read_bytes()
        r = TTFont(p)
        assert len(r["CPAL"].palettes) == 3
        r.flavor = None
        data = BytesIO()
        r.save(data)
        for a in tiles:
            for b in tiles:
                assert [
                    r.getGlyphName(i) for i, *_ in shape(data.getvalue(), a + b, "en")
                ] == ["view." + a, "view." + b]
        for digits in ["0123456789", "۰۱۲۳۴۵۶۷۸۹"]:
            assert len(shape(data.getvalue(), digits, "en")) == 10
    gs = r.getGlyphSet()
    pictures = {}
    for code, ls in layers.items():
        key = code.split(".")[-1] if code.startswith("view.") else code[-1]
        parts = []
        for n, c in ls:
            pen = SVGPathPen(gs)
            gs[n].draw(pen)
            parts.append([[palette[c] for palette in PALETTES], pen.getCommands()])
        pictures[key] = [cmds.get(key, key), parts]
    files["tiles.json"] = json.dumps(pictures, ensure_ascii=False).encode()
    pack(WEB / "Haji-Picture.zip", files)
    src = Folder("studio/pen")
    html = (src / "picture.html").read_text()
    for key, value in {
        "STYLE": (src / "theme.css").read_text(),
        "CODE": (src / "picture.js").read_text(),
        "TILES": files["tiles.json"].decode(),
        "FONT": b64encode(files["HajiPicture-Regular.woff2"]).decode(),
        "ZIP": b64encode((WEB / "Haji-Picture.zip").read_bytes()).decode(),
    }.items():
        html = html.replace("{{" + key + "}}", value)
    (WEB / "Haji-Picture.html").write_text(html)
    print("Verified 144 pairs and digit runs in each format")


if __name__ == "__main__":
    build()
