"""Release archives and an offline gallery, generated from the same manifest."""

from base64 import b64encode
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
from fontTools.ttLib import TTFont
from .model import DIRS, OUT, ROOT
from .readable import PRO, OLD, MONO_FILES, MONO_URL
from .sources import SOURCES
from .arcade import TARGET, PIN

DEST = Path("docs/next")
WEB = Path("studio/next")


def pack(file, entries):
    with ZipFile(file, "w") as archive:
        for path, data in sorted(entries.items()):
            item = ZipInfo(path, (2026, 12, 31, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            archive.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(file) as z:
        assert not z.testzip()


def archives():
    DEST.mkdir(parents=True, exist_ok=True)
    kit = {
        p.name: p.read_bytes()
        for p in PRO.iterdir()
        if p.suffix in (".ttf", ".woff2", ".json")
    }
    kit.update({"licenses/" + p.name: p.read_bytes() for p in OLD.glob("*.txt")})
    kit["licenses/JetBrainsMono-OFL.txt"] = Path(".cache/mono/OFL.txt").read_bytes()
    kit["licenses/upstream.json"] = (OLD / "manifest.json").read_bytes()
    kit["licenses/mono.json"] = json.dumps(
        {MONO_URL + name: sha for name, sha in MONO_FILES.items()}, indent=2
    )
    kit["README.txt"] = """Haji Next 0.300 • static cuts • SIL OFL 1.1 • experimental.
Based on Haji Studio 0.200 (see licenses/README.txt and upstream.json).
Origin in catalog.json identifies the exact 0.200 family for each weight.
Pocket, Code, SignalCode and Proof build on Kadr. Code and SignalCode use
ASCII outlines by JetBrains, Philipp Nurullin and Konstantin Bulenkov.
SignalCode has contextual color operators. Proof uses spacing cues.
Use ordinary Kadr or Code for plain text. Do not rely on font color for parsing.
Changes include Persian figures, spacing, metrics and new names. Keep licenses.
Copyright 2026 Haji Font Project Authors (new work)."""
    pack(DEST / "Haji-Next.zip", kit)
    pack(
        DEST / "Haji-Arcade.zip",
        {p.name: p.read_bytes() for p in TARGET.iterdir()}
        | {
            "README.txt": f"MIT game engine and games by Gokhan Kurt. https://github.com/gkurt/gamefont/tree/{PIN}\nHaji Arcade selects snake, sokoban, guess. Commands are ASCII text. Use Backspace to undo."
        },
    )
    files = {
        "directions.csv": (ROOT / "directions.csv").read_bytes(),
        "upstream.csv": (ROOT / "upstream.csv").read_bytes(),
    }
    atlas = []
    for d in DIRS.values():
        src = SOURCES.get(d.base)
        sub = d.id + "-Haji" + d.latin + "/"
        folder = src.folder if src else ROOT
        files[sub + "OFL.txt"] = (folder / "OFL.txt").read_bytes()
        files[sub + "README.txt"] = (
            d.family
            + " · "
            + d.persian
            + "\n"
            + d.design
            + "\n"
            + (
                "Modified from " + src.family + "\n" + src.url
                if src
                else "Original paths"
            )
            + "\nCopyright 2026 The Haji Font Project Authors (modifications). SIL OFL 1.1.\n"
        )
        for w in d.weights:
            path = OUT / d.filename(w)
            files[sub + path.name] = path.read_bytes()
            web = path.with_suffix(".woff2")
            if not web.exists() or web.stat().st_mtime < path.stat().st_mtime:
                t = TTFont(path, recalcTimestamp=False)
                t.flavor = "woff2"
                t.save(web)
            files[sub + web.name] = web.read_bytes()
        atlas.append(
            dict(
                id="Atlas" + d.id,
                label=d.persian,
                files={w: d.filename(w) for w in d.weights},
                note=d.design,
                usage=d.use,
                base=src.family if src else "ترسیم هندسی",
                phrase=d.phrase,
                photo=d.photo,
                ink=d.ink,
                paper=d.paper,
            )
        )
    pack(DEST / "Haji-Atlas.zip", files)
    (OUT / "catalog.json").write_text(json.dumps(atlas, ensure_ascii=False))
    for p in DEST.glob("*.zip"):
        print(p, p.stat().st_size)


def encoded(p):
    return b64encode(p.read_bytes()).decode()


def portable():
    page = Path("build/Haji-Font.html").read_text()
    catalog = json.loads((PRO / "catalog.json").read_text()) + json.loads(
        (OUT / "catalog.json").read_text()
    )
    payload = {
        f: (encoded((OUT if a["id"].startswith("Atlas") else PRO) / f))
        for a in catalog
        for f in [n.replace(".ttf", ".woff2") for n in a["files"].values()]
    }
    images = {p.stem: encoded(p) for p in Path("docs/typo").glob("*.jpg")}
    html = (WEB / "lab.html").read_text()
    page = page.replace("<body>", "<body>\n" + html).replace(
        "</head>",
        "<style>"
        + (WEB.parent / "controls/tri.css").read_text()
        + (WEB / "lab.css").read_text()
        + (WEB / "editor.css").read_text()
        + "</style></head>",
    )
    page = page.replace(
        "function source(f,w){return localFiles[",
        "function source(f,w){if(f.next)return nextBlob(f.files[w]);return localFiles[",
    )
    page = page.replace("{400:'معمولی'", "{300:'سبک',400:'معمولی'")
    page = page.replace(
        "const fa=n=>n.toLocaleString", "const fa=n=>Number(n).toLocaleString"
    )
    page = page.replace(
        "const out=proofread($('copy').value),changed=out!==$('copy').value",
        "const changed=editorialHints($('copy').value).length>0",
    )
    page = page.replace(
        'href="#studio" class="brand"', 'href="#workbench" class="brand"'
    )
    page = page.replace("<span>خروجی</span>", "<span>SAVE</span>")
    page = page.replace("دانلود همهٔ فونت‌ها", "دریافت نسخهٔ قبلی")
    # Carry the notices even when only the standalone HTML is shared.
    notices = {}
    for family in ("Next", "Atlas"):
        with ZipFile(DEST / f"Haji-{family}.zip") as z:
            for name in z.namelist():
                if name.endswith((".txt", ".json", ".csv")):
                    notices.setdefault(z.read(name).decode(), []).append(
                        f"{family}/{name}"
                    )
    report = "\n\n".join(
        "\n".join(paths) + "\n" + text for text, paths in notices.items()
    )
    page = page.replace("{{CREDITS}}", b64encode(report.encode()).decode())
    page = page.replace(
        '<input id="size" type="range"',
        '<div class="tri-zone editor-range"><label class="tri slider"><input id="size" type="range"',
    ).replace(
        'value="100" aria-label="اندازهٔ متن">',
        'value="100" aria-label="اندازهٔ متن"></label></div>',
    )
    js = (
        "const nextCatalog="
        + json.dumps(catalog, ensure_ascii=False)
        + ", nextPayload="
        + json.dumps(payload)
        + ", nextImages="
        + json.dumps(images)
        + ";\n"
    )
    js += (
        (WEB.parent / "controls/tri.js").read_text()
        + "\n"
        + (WEB / "rules.js").read_text()
        + "\n"
        + (WEB / "lab.js").read_text()
    )
    page = page.replace(
        "boot().catch(",
        "new Promise(resolve=>window.addEventListener('DOMContentLoaded',resolve,{once:true})).then(boot).then(()=>startLab()).catch(",
    )
    page = page.replace("</body>", "<script>" + js + "</script>\n</body>")
    page = page.replace(
        "format('truetype');", "format('${family.next?'woff2':'truetype'}');"
    )
    path = Path("offline/Haji-Next.html")
    path.write_text(page)
    print(path, path.stat().st_size)


if __name__ == "__main__":
    import sys

    if "html" in sys.argv:
        portable()
    else:
        archives()
