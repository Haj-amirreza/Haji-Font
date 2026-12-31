"""Rebuild the Persian comparison sheet from pinned public sources."""
import csv
import hashlib
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageDraw, ImageFont, features

if __package__:
    from .check import inspect_font
else:
    from check import inspect_font


def fetch(url, digest):
    path = Path('.cache/masters') / digest
    path.parent.mkdir(exist_ok=True, parents=True)
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(url, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Checksum failed for {url}')
    if not path.exists():
        path.write_bytes(data)
    return path


def render():
    if not features.check('raqm'):
        raise RuntimeError('Pillow needs libraqm')
    with open('data/masters.csv', encoding='utf8') as file:
        rows = list(csv.DictReader(file))
    fonts = {}
    for row in rows:
        fetch(row['license_url'], row['license_sha256'])
        if row['render_url']:
            fonts[row['name']] = fetch(row['render_url'], row['render_sha256'])
    checks = []
    for name, path in list(fonts.items()):
        cmap, _, _, zwnj, samples = inspect_font(path)
        checks.append([name,cmap,zwnj,samples])
        if not zwnj or any(ch in cmap for ch in 'پشتپنجرهشبمیگذرد۰۱۲۳۴۵۶۷۸۹'):
            del fonts[name]
    navy, beige, green = '#142332', '#faf6ec', '#baffb5'
    image = Image.new('RGB', (1440, 160 + 118*len(fonts)), navy)
    draw = ImageDraw.Draw(image)
    label = lambda size: ImageFont.truetype(str(fonts['وزیرمتن']), size)
    draw.text((1380, 70), 'یک عبارت، چند قلم', anchor='rm', font=label(49), fill=green)
    draw.text((60, 70), 'HAJI   /   FA     +     48 PX', anchor='lm', font=label(28), fill=green)
    for i, (name, path) in enumerate(fonts.items()):
        y = 140 + i*118
        draw.rectangle((26,y,1414,y+115), fill=beige if i%2 == 0 else '#e7eee9')
        draw.text((1366,y+56), name, anchor='rm', font=label(30), fill='#0a5d59')
        sample = ImageFont.truetype(str(path),48)
        for x, text in [(1110,'پشتِ پنجره، شب می‌گذرد'), (455,'۰۱۲۳۴۵۶۷۸۹')]:
            bounds = draw.textbbox((x,y+70), text, font=sample, anchor='rs', language='fa')
            if bounds[0] < (485 if x==1110 else 30) or bounds[3] >= y+115:
                raise ValueError((name, text, bounds))
            draw.text((x,y+70), text, anchor='rs', font=sample, language='fa', fill=navy)
    with open('data/persian_checks.csv','w',encoding='utf8',newline='') as out:
        csv.writer(out, lineterminator='\n').writerows([
            ['name','missing_fa','zwnj_changes_join','samples_no_notdef'],*checks])
    image.save('docs/persian-proof.png')


if __name__ == '__main__':
    render()
