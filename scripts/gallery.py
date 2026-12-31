"""Build a local RTL gallery. Optional --fetch saves only pinned public raster images."""
import argparse
import csv
import hashlib
import html
from io import BytesIO
from pathlib import Path
import time
from urllib.request import urlopen

from PIL import Image


def verify(data, row):
    if hashlib.sha256(data).hexdigest() != row['sha256']:
        raise ValueError('تصویر منبع تغییر کرده است')
    with Image.open(BytesIO(data)) as im:
        if im.format not in ('PNG', 'JPEG', 'WEBP'):
            raise ValueError('فرمت ناشناخته')
        im.verify()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--fetch', action='store_true')
    args = parser.parse_args()
    cache = Path('.cache/iran-pictures')
    cache.mkdir(parents=True, exist_ok=True)
    Path('build').mkdir(exist_ok=True)
    with open('data/iran.csv', encoding='utf8') as file:
        rows = list(csv.DictReader(file))
    cards = []
    escape = html.escape
    count = 0
    for row in rows:
        slug, url = row['slug'], row['image']
        if not slug.replace('-', '').isalnum() or not url.startswith('https://fontiran.com/storage/uploads/images/'):
            raise ValueError(slug)
        file = cache / (slug + '.img')
        local = False
        try:
            if file.exists():
                verify(file.read_bytes(), row)
                local = True
            elif args.fetch:
                time.sleep(1)
                with urlopen(url, timeout=20) as r:
                    data = r.read(8000000)
                verify(data, row)
                file.write_bytes(data)
                local = True
        except (OSError, ValueError) as exc:
            print(slug, exc)
            if getattr(exc, 'code', None) in (403, 429, 503):
                args.fetch = False
        count += local
        src = '../' + file.as_posix() if local else url
        img = f'<img loading="lazy" alt="{escape(row["name"])}" src="{escape(src)}">' if local else 'دیدن تصویر در سایت ناشر ↗'
        detail = ' · '.join(row[k] for k in ('usage','style','weights') if row[k])
        cards.append(f'''<article data-use="{escape(row['usage'])}">
<a class="pic" href="{escape(src)}">{img}</a>
<h2><a href="{escape(row['source'])}">{escape(row['name'])}</a></h2>
<p>{escape(row['designers'] or 'طراح ثبت نشده')}</p><small>{escape(detail)}</small></article>''')
    page = Path('scripts/gallery.html').read_text(encoding='utf8')
    Path('build/iran.html').write_text(page.replace('<!--cards-->', '\n'.join(cards)), encoding='utf8')
    print(f'build/iran.html: {count}/{len(cards)} local images')


if __name__ == '__main__':
    main()
