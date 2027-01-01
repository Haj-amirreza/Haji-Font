"""A key-and-gate puzzle drawn and evaluated entirely by an OpenType font."""

from collections import deque
from io import BytesIO

import ots
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont

from .audit import shape
from .builder import COPYRIGHT, EPOCH, OFL
from .bundle import pack
from .ink import Path, box, circle, cut, glyph_for, merge, polygon, stroke
from .letterforms import OUT, ROOT, WEB, raster

MAP = (
    "#########",
    "#q..#..E#",
    "###.#.###",
    "#...#...#",
    "#.#####.#",
    "#...#...#",
    "#.#.#.#.#",
    "#K#...#.#",
    "#########",
)
KEYS = {"w": (0, -1), "a": (-1, 0), "s": (0, 1), "d": (1, 0)}
LIMIT = 48
START = (1, 1, False)


def step(state, cmd):
    x, y, k = state
    dx, dy = KEYS[cmd]
    nxt = MAP[y + dy][x + dx]
    if MAP[y][x] == "E" or nxt == "#" or (nxt == "E" and not k):
        return state
    return x + dx, y + dy, k or nxt == "K"


def paths():
    queue = deque([(START, "")])
    found = {}
    while queue:
        state, word = queue.popleft()
        if state in found:
            continue
        found[state] = word
        for key in KEYS:
            queue.append((step(state, key), word + key))
    return found


def board(state):
    x, y, key = state
    tiles = []
    for j, row in enumerate(MAP):
        for i, ch in enumerate(row):
            a, b = 100 * i + 100, 800 - 100 * j
            if ch == "#":
                tiles.append(box(a - 46, b - 46, 92, 92, 13))
            if ch == "K" and not key:
                tiles.append(
                    polygon((a - 44, b), (a, b + 46), (a + 44, b), (a, b - 46))
                )
            if ch == "E" and (x, y) != (i, j):
                tiles.append(
                    cut(box(a - 43, b - 43, 86, 86, 16), box(a - 26, b - 26, 52, 52, 7))
                )
                if not key:
                    tiles.append(box(a - 11, b - 16, 22, 32))
    if MAP[y][x] == "E":
        tiles.append(stroke([(167, 419), (350, 228), (792, 638)], 82, "round"))
        tiles = [
            p
            for p in tiles
            if p.bounds[0] < 80
            or p.bounds[1] < 0
            or p.bounds[2] > 920
            or p.bounds[3] > 800
            or p == tiles[-1]
        ]
    else:
        tiles.append(circle(100 * x + 100, 800 - 100 * y, 41))
    return glyph_for(merge(*tiles))


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    WEB.mkdir(exist_ok=True, parents=True)
    paths_by_state = paths()
    states = {k: "tile" + str(i) for i, k in enumerate(paths_by_state)}
    glyphs = {".notdef": glyph_for(box(100, 0, 500, 700)), "space": glyph_for(Path())}
    cmap = {32: "space", ord("q"): states[START]}
    for c, (x, y) in KEYS.items():
        glyphs[c] = glyph_for(
            stroke([(230, 390), (230 + x * 194, 390 - y * 194)], 58, "round")
        )
        cmap[ord(c)] = c
    for state, name in states.items():
        glyphs[name] = board(state)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    cmap[160] = "space"
    for c in "qwasd":
        cmap[ord(c.upper())] = cmap[ord(c)]
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {n: (1000, getattr(g, "xMin", 0)) for n, g in glyphs.items()}
    )
    fb.setupHorizontalHeader(ascent=900, descent=-100)
    fb.setupNameTable(
        {
            0: COPYRIGHT,
            1: "Haji Maze",
            2: "Regular",
            3: "1.000;HAJI;HajiMaze-Regular",
            4: "Haji Maze Regular",
            5: "Version 1.000",
            6: "HajiMaze-Regular",
            13: OFL,
            14: "https://openfontlicense.org/",
        },
        mac=False,
    )
    fb.setupOS2(
        version=4,
        sTypoAscender=900,
        sTypoDescender=-100,
        usWinAscent=900,
        usWinDescent=80,
        fsSelection=192,
    )
    fb.setupPost(isFixedPitch=1)
    fb.setupMaxp()
    font = fb.font
    raster(font)
    font["OS/2"].panose.bFamilyType = 5
    font["OS/2"].panose.bProportion = 3
    font["head"].created = font["head"].modified = EPOCH
    font.recalcTimestamp = False
    transitions = "\n".join(
        f"sub {n} {c} by {states[step(state, c)]};"
        for state, n in states.items()
        for c in KEYS
    )
    lookups = "\n".join(
        f"lookup move{i} {{ {transitions} }} move{i};" for i in range(LIMIT)
    )
    addOpenTypeFeaturesFromString(
        font,
        "languagesystem DFLT dflt; languagesystem latn dflt; feature rlig {"
        + lookups
        + "} rlig;",
    )
    files = {
        "OFL.txt": (ROOT / "OFL.txt").read_bytes(),
        "README.txt": f"""حاجی هزارتو · قلم بازی
در متن انگلیسی چپ‌به‌راست و اندازهٔ بزرگ حرف q را بنویسید.
w بالا، a چپ، s پایین، d راست. دایره را به لوزی و بعد به دروازه برسانید.
تا {LIMIT} حرکت در یک رشته، بدون فاصله. حذف حرف آخر برای واگرد. نیازمند OpenType rlig و شکل‌دهی یکپارچهٔ رشته.
Example: qddss
""".encode(),
    }
    for fmt in ("ttf", "woff2"):
        p = OUT / ("HajiMaze-Regular." + fmt)
        font.flavor = None if fmt == "ttf" else fmt
        font.save(p)
        files[p.name] = p.read_bytes()
        ots.sanitize(str(p), capture_output=True, check=True)
        t = TTFont(p)
        t.flavor = None
        b = BytesIO()
        t.save(b)
        for state, path in paths_by_state.items():
            for cmd in KEYS:
                name = states[step(state, cmd)]
                assert shape(b.getvalue(), "q" + path + cmd, "en") == [
                    (t.getGlyphID(name), 1000, 0, 0)
                ]
        assert shape(b.getvalue(), "q" + "w" * LIMIT, "en") == shape(
            b.getvalue(), "q", "en"
        )
    win = next(v for (x, y, k), v in paths_by_state.items() if MAP[y][x] == "E")
    assert len(win) < LIMIT
    print(len(states), win)
    pack(WEB / "Haji-Maze.zip", files)


if __name__ == "__main__":
    main()
