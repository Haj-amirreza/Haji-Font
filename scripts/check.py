"""Check real Unicode mappings and HarfBuzz output without font fallback."""
import csv
import hashlib
from pathlib import Path
from urllib.request import urlopen

import uharfbuzz as hb
from fontTools.ttLib import TTFont

FA = 'آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیءئؤأۀ۰۱۲۳۴۵۶۷۸۹،؛؟٪'
AR = 'العربيةأإآءةؤئىكي٠١٢٣٤٥٦٧٨٩'
SAMPLES = ('پژوهشگر می‌رود', 'چشم‌هایت را ببند!', 'مرحله ۷ از ۸', 'کیفیت ۹۰٪', '۱۴۰۵ 2026')


def fetch(row):
    folder = Path('.cache') / row['family']
    folder.mkdir(exist_ok=True, parents=True)
    urls = [row['url'], row['url'].rsplit('/', 1)[0] + '/OFL.txt']
    for name, url, key in zip(('source.ttf', 'OFL.txt'), urls, ('sha256', 'license_sha256')):
        file = folder / name
        if file.exists():
            data = file.read_bytes()
        else:
            with urlopen(url, timeout=30) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != row[key]:
            raise ValueError(f'Unexpected checksum for {file}')
        if name == 'OFL.txt' and b'SIL OPEN FONT LICENSE Version 1.1' not in data:
            raise ValueError(file)
        if not file.exists():
            file.write_bytes(data)
    return folder


def shape(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = 'fa'
    hb.shape(font, buf)
    return [g.codepoint for g in buf.glyph_infos if g.codepoint != font.get_nominal_glyph(32)]


def inspect_font(path):
    font = hb.Font(hb.Face(path.read_bytes()))
    with TTFont(path) as t:
        cmap = t.getBestCmap()
    missing = lambda chars: ''.join(dict.fromkeys(c for c in chars if ord(c) not in cmap))
    joined = shape(font, 'بب')
    separate = shape(font, 'ب‌ب')
    return [missing(FA), missing(AR), missing('0123456789ABCxyz'),
            len(joined) > 0 and separate == shape(font, 'ب') * 2 and 0 not in joined + separate and joined != separate,
            all(0 not in shape(font, s) for s in SAMPLES)]


def inputs():
    with open('data/verified.csv', encoding='utf8') as stream:
        return {row['family']: row for row in csv.DictReader(stream)}


if __name__ == '__main__':
    results = []
    for family, row in inputs().items():
        results.append([family, *inspect_font(fetch(row) / 'source.ttf')])
        print(*results[-1])
    with open('data/checks.csv', 'w', encoding='utf8', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['family', 'missing_fa', 'missing_ar', 'missing_latin_sample',
                         'zwnj_changes_join', 'samples_no_notdef'])
        writer.writerows(results)
