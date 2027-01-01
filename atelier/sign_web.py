"""Small offline proof and install bundle of only the twelve reference families."""

from base64 import b64encode
from html import escape
from pathlib import Path
from zipfile import ZipFile

from .bundle import pack
from .letterforms import SERIES, WEB


def main():
    cards = []
    fonts = []
    notes = []
    kit = {}
    for d in (*SERIES[-2:], *SERIES[:-2]):
        w = d.weights[0 if d.latin == "Bogzar" else -1]
        opts = ""
        with ZipFile(WEB / f"Haji-{d.latin}.zip") as z:
            kit.update({d.latin + "/" + n: z.read(n) for n in z.namelist()})
            notes.extend(z.read(n).decode() for n in ("README.txt", "OFL.txt"))
            for k in d.weights:
                data = b64encode(
                    z.read(d.filename(k).replace(".ttf", ".woff2"))
                ).decode()
                fonts.append(
                    f"@font-face{{font-family:{d.latin};font-weight:{k};src:url(data:font/woff2;base64,{data})}}"
                )
                num = str(k).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
                opts += f'<option value="{k}" {"selected" if k == w else ""}>وزن {num}</option>'
        cards.append(f"""<article style="--face:{d.latin};--weight:{w};color:#{d.ink};background:#{d.paper}">
        <div><h2>{escape(d.persian)}</h2><select data-initial="{w}" aria-label="وزن {escape(d.persian)}">{opts}</select></div>
        <p dir="auto" data-example="{escape(d.phrase)}">{escape(d.phrase)}</p>
        <details><summary>راهنمای {escape(d.persian)}</summary>
        <div>{escape(d.design)}. برای {escape(d.use)} از وزن {str(w).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))} شروع کن. متن را بالای صفحه عوض کن و وزن‌ها را در همین کارت بسنج.</div>
        <div>در بستهٔ کامل، پوشهٔ <bdi>{d.latin}</bdi> را باز کن. برای نصب فایل TTF و برای وب فایل WOFF2 را از همان پوشه بردار.</div>
        </details></article>""")
    template = Path("studio/pen/proof.html").read_text()
    page = (
        template.replace("{{FONTS}}", "\n".join(fonts))
        .replace("{{CARDS}}", "\n".join(cards))
        .replace(
            "{{NOTICE}}",
            escape(
                "\n".join(line.rstrip() for line in "\n\n".join(notes).splitlines())
            ),
        )
    )
    (WEB / "Haji-12.html").write_text(page)
    for name in ("Haji-12.html", "specimen.png", "pulse.png", "proof.csv"):
        kit[name] = (WEB / name).read_bytes()
    pack(WEB / "Haji-Letterforms.zip", kit)


if __name__ == "__main__":
    main()
