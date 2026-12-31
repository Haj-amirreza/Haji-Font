"""One-file offline demo. No runtime external assets, JS imports, or network calls."""

import json
from pathlib import Path
from .bundle import pack

BASE = Path("studio")
TARGET = Path("offline/Haji-Doodle.html")
OUT = Path("docs/next/Haji-Doodle.zip")


def build():
    files = {
        p.relative_to(BASE).as_posix(): p.read_bytes()
        for sub in ("controls", "ink")
        for p in (BASE / sub).glob("*")
        if p.is_file()
    }

    def read(name):
        return files[name].decode()

    style = read("controls/tri.css") + read("ink/panel.css")
    page = (
        """<!doctype html><html dir="rtl" lang="fa"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>حاجی فونت · تکمیل طرح</title><style>body{margin:0;background:#09090b}"""
        + style
        + "</style><body><main>"
        + read("ink/panel.html")
        + "</main>"
    )
    for src in ("controls/tri.js", "ink/core.js", "ink/patterns.js", "ink/app.js"):
        page += "<script>\n" + read(src) + "\n</script>"
    TARGET.write_text(page + "</body></html>\n")
    files["index.html"] = TARGET.read_bytes()
    pack(OUT, files)
    sizes = {k: len(v) for k, v in sorted(files.items())}
    sizes[OUT.name] = OUT.stat().st_size
    Path("docs/next/sizes.json").write_text(json.dumps(sizes, indent=2) + "\n")
    print(sizes)


if __name__ == "__main__":
    build()
