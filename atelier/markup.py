"""Small bounded Markdown spans entirely in GSUB. The DOM retains raw text."""

from dataclasses import replace
from io import BytesIO

import ots
from fontTools.ttLib import TTFont

from .audit import shape
from .builder import Foundry
from .bundle import pack
from .ink import Path, box, merge
from .letterforms import OUT, ROOT, SERIES, WEB, raster

LIMIT = 24
TAGS = {"B": "**", "I": "*", "S": "~~"}


class Markup(Foundry):
    def draw(self):
        super().draw()
        heavy = Foundry(self.d, 700).draw()
        self.normal = [
            n
            for n in self.paths
            if n not in self.mark_types
            and n not in (".notdef", "uni002A", "uni007E")
            and ".ss" not in n
        ]
        self.put("mdOpen", Path(), 0)
        self.put("mdClose", Path(), 0)
        for key, token in TAGS.items():
            if len(token) == 2:
                g = self.cmap[ord(token[0])]
                w = self.widths[g]
                p = self.paths[g]
                self.put("md" + key, merge(p, p.transform(1, 0, 0, 1, w, 0)), 2 * w)
            for n in self.normal:
                src = heavy if key == "B" else self
                p, w = src.paths[n], src.widths[n]
                alt = n + ".md" + key
                if key == "I":
                    p = p.transform(1, 0, 0.21, 1, 0, 0)
                if key == "S" and w:
                    p = merge(p, box(-1, 213, w + 2, 51))
                self.put(alt, p, w)
                if n in src.anchors:
                    a, b, c, d = src.anchors[n]
                    if key == "I":
                        a += round(0.21 * b)
                        c += round(0.21 * d)
                    self.anchors[alt] = (a, b, c, d)
        return self

    def features(self):
        lines = [
            super().features(),
            "@text = [" + " ".join(self.normal) + "];",
            "lookup dbl { sub uni002A uni002A by mdB; sub uni007E uni007E by mdS; } dbl;",
        ]
        for key, tag in TAGS.items():
            target = " ".join(n + ".md" + key for n in self.normal)
            delim = "md" + key if len(tag) == 2 else "uni002A"
            lines.append(
                f"lookup paint{key} {{ sub @text by [{target}]; }} paint{key};"
            )
            for pos in ["Open", "Close"]:
                lines.append(
                    f"lookup {pos}{key} {{ sub {delim} by md{pos}; }} {pos}{key};"
                )
        lines.append(
            "feature calt { lookup dbl; lookup spans { lookupflag IgnoreMarks;"
        )
        for key, tag in TAGS.items():
            delim = "md" + key if len(tag) == 2 else "uni002A"
            for length in range(1, LIMIT + 1):
                body = (f"@text' lookup paint{key} ") * length
                lines.append(
                    f"sub {delim}' lookup Open{key} {body}{delim}' lookup Close{key};"
                )
        lines.append("} spans; } calt;")
        return "\n".join(lines)


def main():
    d = replace(
        next(d for d in SERIES if d.latin == "Mahan"),
        id="73",
        latin="Markup",
        persian="نشانه",
        start=72,
        end=147,
    )
    t = Markup(d, 400).draw().build()
    t.recalcTimestamp = False
    raster(t)
    t["OS/2"].ulCodePageRange1 = 1 << 6
    files = {
        "OFL.txt": (ROOT / "OFL.txt").read_bytes(),
        "README.txt": """حاجی نشانه، نسخهٔ آزمایشی
در یک خط و با calt روشن تایپ کنید. برای هر قطعه حداکثر ۲۴ گلیف در یک جهت و یک قلم استفاده کنید.
**Bold**   *Italic*   ~~Strike~~
**سلام**   *کتاب*   ~~نمونه~~
با خاموش کردن calt نشانه‌ها برمی‌گردند. پاراگراف مختلط، تودرتو، فرارِ نشانه‌ها و چند خط پشتیبانی نمی‌شوند.
""".encode(),
    }
    for ext in ("ttf", "woff2"):
        path = OUT / f"HajiMarkup-Regular.{ext}"
        t.flavor = None if ext == "ttf" else ext
        t.save(path)
        files[path.name] = path.read_bytes()
        ots.sanitize(str(path), capture_output=True, check=True)
        font = TTFont(path)
        b = BytesIO()
        font.flavor = None
        font.save(b)
        raw = b.getvalue()
        for lang, value in [
            ("en", "Test 42"),
            ("fa", "سَلام"),
            ("fa", "گچ‌پژوهی"),
            ("ar", "العربية"),
            ("en", "A" * LIMIT),
        ]:
            for key, token in TAGS.items():
                text = token + value + token
                styled = shape(raw, text, lang)
                names = [font.getGlyphName(j) for j, *_ in styled]
                if lang != "en": names.reverse()
                plain = shape(raw, text, lang, 0)
                assert (
                    names[0] == "mdOpen"
                    and names[-1] == "mdClose"
                    and any(x.endswith(".md" + key) for x in names)
                ), (text, names)
                assert not any(".md" in font.getGlyphName(j) for j, *_ in plain)
                assert styled[0][1] == styled[-1][1] == 0
        for text in ("**open", "~~end", "x", "*" + ("x" * 25) + "*"):
            assert not any(
                ".md" in font.getGlyphName(j) for j, *_ in shape(raw, text, "en")
            )
        print(path, len(raw))
    pack(WEB / "Haji-Markup.zip", files)


if __name__ == "__main__":
    main()
