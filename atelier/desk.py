"""Generate an offline Persian catalog from checked-in OFL archives, with no external page assets."""

import csv
import json
import re
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from .focus import FIVE
from .hand_template import tables
from .letterforms import SERIES, WEB
from .model import DIRS
from .orbit_site import details
from .orbits import NEW, edition
from .orbits import WEB as ORBITS
from .press import BASE, OUT
from .rank import ORDER
from .sources import SOURCES

SRC = Path("studio/desk")
# use, sample, optical decision, color
PLAN = {
    "Kadr": (
        "رابط",
        "تنظیمات دستگاه",
        "صفر با گوشهٔ نرم و دونقطهٔ هم‌مرکز برای منو",
        "d1ebfa",
    ),
    "Rava": (
        "سند",
        "کمی آهسته‌تر بخوان.",
        "صفر بیضی و نقطهٔ کوچک روی خط برای متن پیوسته",
        "eee4cf",
    ),
    "Pixel": ("بازی", "مرحلهٔ بعد", "نقطهٔ مربعی و صفر پله‌ای بر شبکهٔ ۳۲تایی", "caff96"),
    "Zarb": (
        "پوستر",
        "یک شهر، هزار صدا",
        "صفر پهن با گوشهٔ بریده و نقطهٔ سنگین",
        "ffba93",
    ),
    "Boresh": (
        "ریلز",
        "همین حالا ببین!",
        "صفر باریک و دو نقطهٔ مایل در قاب عمودی",
        "c9c4ff",
    ),
    "Moj": ("موشن", "هم‌موج شو", "اعداد پهن و قوس مایل با فاصلهٔ آزادتر", "ffe08c"),
    "Pocket": (
        "رابط",
        "موجودی ۲۵۰٬۷۸۰",
        "عددهای فارسی هم‌عرض برای ساعت و مبلغ",
        "c4efda",
    ),
    "Code": (
        "کدنویسی",
        "const id = 0x78",
        "ASCII هم‌عرض و فارسی پیوسته در توضیحات",
        "cedaff",
    ),
    "Proof": (
        "نگارش",
        "یک  فاصلهٔ اضافه",
        "زیرخط زمینه‌ای اختیاری برای فاصله‌های مشکوک",
        "ffdfdb",
    ),
    "SignalCode": (
        "کدنویسی",
        "if (x != 8)",
        "رنگ زمینه‌ای آزمایشی با COLRv1 و calt",
        "e6d1ff",
    ),
}


def workbenches():
    # Keep scripts inert until the user opens a specific tool.
    focus = b64encode((OUT / "Haji-Focus.zip").read_bytes()).decode()
    sections = [
        f'<script type="application/octet-stream" id="install-pack">{focus}</script>'
    ]
    for key in [d.latin for d in SERIES] + ["Maze", "Arcade", "Markup", "Picture"]:
        directory = Path("docs/next") if key == "Arcade" else WEB
        body = b64encode((directory / f"Haji-{key}.zip").read_bytes()).decode()
        sections.append(
            f'<script type="application/octet-stream" id="kit-{key}">{body}</script>'
        )
    for d in (*NEW, *SERIES):
        for alt in [False, True] if d in NEW else [False]:
            key = edition(d, alt).latin
            body = b64encode((ORBITS / f"Haji-{key}.zip").read_bytes()).decode()
            sections.append(
                f'<script type="application/octet-stream" id="kit-{key}">{body}</script>'
            )
    for key, name in (
        ("next", "Next"),
        ("doodle", "Doodle"),
        ("arcade", "Arcade"),
        ("classic", "Font"),
        ("archive", None),
    ):
        if name:
            data = Path(f"offline/Haji-{name}.html").read_text()
        else:
            data = Path("docs/gallery.html").read_text()
            for photo in Path("docs/typo").glob("*.jpg"):
                url = (
                    "https://raw.githubusercontent.com/Haj-amirreza/Haji-Font/main/docs/typo/"
                    + photo.name
                )
                data = data.replace(
                    url,
                    "data:image/jpeg;base64," + b64encode(photo.read_bytes()).decode(),
                )
            data = data.replace(
                "image.src=link.href",
                """if(!link.href.startsWith("data:image/")){
              button.textContent="تصویر خارجی است. از لینک ناشر استفاده کنید.";return
            }
            image.src=link.href""",
            )
            data = data.replace("<a ", '<a target="_blank" rel="noopener noreferrer" ')
        # Append after legacy styles. The shell sends its palette without
        # reloading the iframe, preserving the user's text and live strokes.
        panel = (SRC.parent / "pen/frame.css").read_text()
        pos = data.rfind("</style>", 0, data.find("<body"))
        assert pos >= 0, key
        data = data[:pos] + "\n" + panel + data[pos:]
        safe = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
        sections.append(
            f'<script id="part-{key}" type="application/json">{safe}</script>'
        )
    with ZipFile(WEB / "Haji-Picture.zip") as z:
        tiles = z.read("tiles.json").decode()
        sections.append(
            f'<script id="pictureTiles" type="application/json">{tiles}</script>'
        )
    return "\n".join(sections)


def main():
    data = {}
    hashes = {}
    notices = {}
    catalog = []

    def add(z, n):
        b = z.read(n)
        name = Path(n).name
        assert name not in data
        data[name] = b64encode(b).decode()
        hashes[sha256(b).hexdigest()] = name
        return name

    def notice(z, n):
        text = z.read(n).decode()
        key = sha256(text.encode()).hexdigest()[:16]
        notices[key] = text
        return key

    with ZipFile(OUT / "Haji-Press.zip") as p, ZipFile(BASE) as old:
        prev = json.loads(old.read("catalog.json"))
        notes = [
            notice(p, n)
            for n in p.namelist()
            if n.startswith("licenses/")
            or n in ("README.txt", "catalog.json", "proof.csv")
        ]
        for row, prior in zip(json.loads(p.read("catalog.json")), prev, strict=True):
            k = row["id"]
            assert k == prior["id"]
            use, text, desc, paper = PLAN[k]

            def web(z, r):
                return {
                    w: add(z, n.replace("ttf", "woff2")) for w, n in r["files"].items()
                }

            catalog.append(
                {
                    "id": k,
                    "name": row["label"].split(" · ")[0],
                    "tag": use,
                    "sample": text,
                    "note": desc,
                    "paper": paper,
                    "ink": "171929",
                    "base": row["base"] + (" + JetBrains Mono" if "Code" in k else ""),
                    "files": web(p, row),
                    "before": {} if k in FIVE else web(old, prior),
                    "license": notes,
                    "style": "کانونی" if k in ("Zarb", "Boresh", "Moj") else "متن",
                }
            )
    with ZipFile("docs/next/Haji-Atlas.zip") as z:
        for d in DIRS.values():
            sub = d.id + "-Haji" + d.latin + "/"
            names = {
                w: add(z, sub + d.filename(w).replace("ttf", "woff2"))
                for w in d.weights
            }
            catalog.append(
                {
                    "id": "Atlas" + d.id,
                    "name": d.persian,
                    "tag": d.use,
                    "sample": d.phrase,
                    "note": d.design,
                    "ink": d.ink,
                    "paper": d.paper,
                    "base": SOURCES[d.base].family
                    if d.base in SOURCES
                    else "هندسهٔ حاجی",
                    "files": names,
                    "license": [notice(z, sub + n) for n in ("README.txt", "OFL.txt")],
                    "style": d.voice,
                }
            )
    with ZipFile(OUT / "Haji-Focus.zip") as focus:
        notes = [
            notice(focus, n)
            for n in focus.namelist()
            if not n.endswith((".ttf", ".woff2"))
        ]
        for record in json.loads(focus.read("catalog.json")):
            item = next(f for f in catalog if f["id"] == record["id"])
            item["before"] = item["files"]
            item["files"] = web(focus, record)
            item["license"] = notes
            item["focus"] = True
            item["base"] += (
                " + "
                + {
                    "Boresh": "Barlow Condensed",
                    "Rava": "Lora",
                    "Kadr": "Inter",
                    "Zarb": "Archivo",
                    "Pixel": "Oxanium",
                }[item["id"]]
            )
    catalog.sort(key=lambda f: ORDER.index(f["id"]))
    for d in (*NEW, *SERIES):
        cut = edition(d)
        alt = edition(d, True) if d in NEW else d
        with ZipFile((ORBITS if d in NEW else WEB) / f"Haji-{alt.latin}.zip") as z:
            other = {
                w: add(z, alt.filename(w).replace(".ttf", ".woff2"))
                for w in alt.weights
            }
        with ZipFile(ORBITS / f"Haji-{cut.latin}.zip") as z:
            catalog.append(
                {
                    **details(d),
                    "base": SOURCES[d.base].family
                    if d.base in SOURCES
                    else "هندسهٔ حاجی",
                    "files": {
                        w: add(z, cut.filename(w).replace(".ttf", ".woff2"))
                        for w in d.weights
                    },
                    "license": [notice(z, n) for n in ("README.txt", "OFL.txt")],
                    "style": d.voice,
                    "other": other,
                }
            )
    assert (
        len(catalog) == len({row["id"] for row in catalog}) == 80 and len(data) == 408
    )
    main = (SRC / "index.html").read_text()
    style = (SRC.parent / "controls/tri.css").read_text() + (
        SRC / "desk.css"
    ).read_text()
    pen = SRC.parent / "pen"
    style += (pen / "design.css").read_text() + (pen / "orbit.css").read_text()
    style += (pen / "theme.css").read_text()
    credits = "\n".join(p.read_text() for p in sorted(pen.glob("LICENSE-*.txt")))
    main = main.replace(
        "{{ICONS}}",
        (pen / "icons.svg").read_text() + "<!--" + credits.replace("--", "—") + "-->",
    )
    main = re.sub(
        r"\{\{([a-z-]+)\}\}",
        lambda m: (
            f'<svg aria-hidden="true" class="glyph"><use href="#i-{m[1]}"/></svg>'
        ),
        main,
    )
    scripts = [
        SRC.parent / "controls/tri.js",
        SRC / "model.js",
        SRC / "charts.js",
        SRC / "widgets.js",
        pen / "weights.js",
        pen / "model.js",
        pen / "ink.js",
        pen / "ink-theme.js",
        pen / "guide.js",
        pen / "orbit.js",
        pen / "typing.js",
        pen / "inspiration.js",
        pen / "picture.js",
        pen / "motion.js",
        pen / "app.js",
        pen / "design.js",
        SRC / "desk.js",
    ]
    with Path("sources/orbits/inspiration.csv").open(encoding="utf8") as source:
        references = list(csv.DictReader(source))
    assert len({r["id"] for r in references}) == len(references)
    for ref in references:
        face = next(f for f in catalog if f["id"] == ref["font"])
        assert ref["weight"] in map(str, face["files"])
        assert re.fullmatch(r"[a-f0-9]{6}", ref["tone"])
    payload = json.dumps(
        {
            "inspiration": references,
            "items": catalog,
            "files": data,
            "hashes": hashes,
            "notices": notices,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    js = (
        "const library="
        + payload
        + ";\n"
        + "\n;\n".join(p.read_text() for p in scripts)
    )
    js = js.replace(
        "{{REEL}}", b64encode(Path("docs/pen/Five.mp4").read_bytes()).decode()
    )
    for name in ("Maze", "Markup", "Picture"):
        with ZipFile(WEB / f"Haji-{name}.zip") as z:
            body = b64encode(z.read(f"Haji{name}-Regular.woff2")).decode()
            style += (
                "\n@font-face{font-family:"
                + name
                + ";src:url(data:font/woff2;base64,"
                + body
                + ")}"
            )
    js = "const handTables=" + tables() + ";\n" + js
    assert "</script" not in js.lower()
    target = Path("offline/Haji-Desk.html")
    target.write_text(
        main.replace("{{TOOLS}}", workbenches())
        .replace("{{STYLE}}", style)
        .replace("{{CODE}}", js)
    )
    print(target, target.stat().st_size)


if __name__ == "__main__":
    main()
