"""Bundle the MIT games and licensed runtime locally. No remote scripts at play time."""

import json, re, html
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from subprocess import run
from urllib.request import urlopen
from .arcade import TARGET

BASE = Path("studio/arcade")
CACHE = Path(".cache/arcade")
DEP = BASE / "node_modules"


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    sources = json.loads((BASE / "files.json").read_text())
    for name, (url, key) in sources.items():
        p = CACHE / name
        if not p.exists():
            with urlopen(url, timeout=50) as r:
                p.write_bytes(r.read())
        if sha256(p.read_bytes()).hexdigest() != key:
            raise ValueError(name)
    css = CACHE / "source.css"
    css.write_text("@tailwind base;\n@tailwind components;\n@tailwind utilities;")
    run(
        [
            str(DEP / ".bin/tailwindcss"),
            "-i",
            str(css),
            "--content",
            str(CACHE / "star.html"),
            "-o",
            str(CACHE / "arcade.css"),
            "--minify",
        ],
        check=True,
    )
    src = (CACHE / "star.html").read_text()
    style = src.split("<style>")[1].split("</style>")[0]
    game = src[src.index('<canvas id="game-canvas"') :]
    game = game.replace("localStorage.getItem('starfighter3d_high')", "null").replace(
        "localStorage.setItem('starfighter3d_high', String(this.highScore));", ""
    )
    game = game.replace(
        "console.error('Failed to initialize Starfighter 3D:', err);",
        """document.body.dir='rtl'; document.body.style.cssText='color:white;padding:2rem;font:18px sans-serif';document.body.textContent='بازی سه‌بعدی راه‌اندازی نشد. پشتیبانی WebGL را بررسی کن یا یک بازی دوبعدی انتخاب کن.';""",
    )
    # Keep only offline game UI and embed Three.js. No trackers, fonts or external styles.
    star = (
        "<style>"
        + (CACHE / "arcade.css").read_text()
        + style
        + "</style><script>"
        + (DEP / "three/build/three.min.js").read_text()
        + "</script><body>"
        + game
    )
    lib = (CACHE / "lib.js").read_text()
    lib = (
        lib[: lib.index("    function addGameScript()")]
        + "function addGameScript(){} function showMinifiedScript(){}\n"
        + lib[lib.index("    exports.inp = void 0;") :]
    )
    games = {
        k.stem: k.read_text()
        for k in sorted(
            CACHE / name
            for name in sources
            if name.endswith(".js") and name != "lib.js"
        )
    }
    # Omit the optional sound module, including the direct calls in Ball Tour.
    ball = games["balltour"].split("// MML for BGM.")[0]
    games["balltour"] = re.sub(
        r"    if \(!isReplaying\) \{.*?\n    \}", "", ball, flags=re.S
    ).replace("sss.stopMml();", "")
    assert "sss." not in games["balltour"] and "const bgm" not in games["balltour"]
    games.update(star=star, lib=lib)
    payload = json.dumps(games).replace("<", "\\u003c")
    licenses = [
        TARGET / "GameFont-MIT.txt",
        CACHE / "license",
        CACHE / "minilicense",
        CACHE / "starlicense",
        DEP / "three/LICENSE",
        DEP / "tailwindcss/LICENSE",
    ]
    page = (BASE / "page.html").read_text()
    for placeholder, data in [
        ("STYLE", (BASE.parent / "controls/tri.css").read_text()),
        ("FONT", b64encode((TARGET / "HajiArcade.woff2").read_bytes()).decode()),
        ("NOTICES", html.escape("\n\n".join(f.read_text() for f in licenses))),
        ("PAYLOAD", payload),
    ]:
        page = page.replace("{{" + placeholder + "}}", data)
    Path("offline/Haji-Arcade.html").write_text(page)


if __name__ == "__main__":
    main()
