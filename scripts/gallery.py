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


TYPO = 'https://raw.githubusercontent.com/Haj-amirreza/Haji-Font/main/docs/typo/'
ALLOWED = (
    TYPO,
    'https://fontiran.com/storage/uploads/images/',
    'https://maryamsoft.com/FontShop/fonts/',
    'https://fontamin.com/wp-content/uploads/',
    'https://www.atrissi.com/wp-content/uploads/',
    'https://tptq-arabic.com/ssadmin/assets/',
    'https://www.arabictypography.com/images/',
)


def records(table):
    with open(f'data/{table}.csv', encoding='utf8') as file:
        return list(csv.DictReader(file))


def specimens():
    visuals = {row['slug']: row for row in records('visual')}
    for item in records('typo') + records('iran') + records('studios'):
        item.setdefault('publisher', 'فونت‌ایران')
        item.setdefault('lang', 'fa')
        tags = visuals.pop(item['slug'])
        if tags['name'] != item['name']:
            raise ValueError(item['slug'])
        yield item | tags
    if visuals:
        raise ValueError('Unmatched visual tags')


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
    parser.add_argument('--portable', action='store_true', help='Write a link-only copy to docs/gallery.html')
    args = parser.parse_args()
    if args.fetch and args.portable:
        parser.error('Use --fetch or --portable separately')
    cache = Path('.cache/iran-pictures')
    cache.mkdir(parents=True, exist_ok=True)
    Path('build').mkdir(exist_ok=True)
    rows = list(specimens())
    cards = []
    escape = html.escape
    feedback = {}
    for item in records('feedback'):
        feedback.setdefault(item['slug'], []).append(item)
    count = 0
    for row in rows:
        slug, url = row['slug'], row['image']
        if not slug.replace('-', '').isalnum() or not url.startswith(ALLOWED):
            raise ValueError(slug)
        uploaded = url.startswith(TYPO)
        file = cache / (slug + '.img')
        if uploaded:
            filename = slug.removeprefix('typo-') + '.jpg'
            if url != TYPO + filename:
                raise ValueError(slug)
            file = Path('docs/typo') / filename
        local = False
        try:
            if file.exists() and not args.portable:
                verify(file.read_bytes(), row)
                local = True
            elif args.fetch and not uploaded:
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
        if uploaded and not local:
            img = 'دیدن تصویر در مخزن ↗'
        preview = '' if local else '<button class="show" type="button">نمایش نمونه در کارت</button>'
        attrs = ' '.join(f'data-{key}="{escape(row[key])}"'
                         for key in ('publisher','usage','form','stroke','dots','trial'))
        labels = ' · '.join(row[key] for key in ('form','stroke') if row[key])
        dot = 'نقطه ' + (row['dots'] or 'نامشخص')
        detail = ' · '.join(row[k] for k in ('usage','style','weights') if row[k])
        notes = feedback.get(slug, [])
        attrs += ' data-feedback="' + ('دارد' if notes else 'ثبت نشده') + '"'
        public = ''
        if notes:
            entries = ''.join(
                f'<li><bdi>{escape(note["date"])}</bdi> · {escape(note["signal"])}'
                f'<br><small>آزمون پیشنهادی ما · {escape(note["experiment"])}</small></li>'
                for note in notes)
            public = ('<details class="public"><summary>خلاصهٔ دیدگاه‌های عمومی</summary>'
                      f'<ul>{entries}</ul>برای منبع روی نام قلم بزنید.</details>')
        cards.append(f'''<article data-slug="{escape(slug)}" {attrs}>
<a class="pic" href="{escape(src)}">{img}</a>{preview}
<h2><a href="{escape(row['source'])}">{escape(row['name'])}</a></h2>
<p>{escape(row['publisher'])} · {escape(row['designers'])}</p>
<small>{escape(detail)}</small>
<div class="tags">{escape(labels)} · {escape(dot)} · {escape(row['trial'])}</div>{public}</article>''')
    page = Path('scripts/gallery.html').read_text(encoding='utf8')
    target = Path('docs/gallery.html' if args.portable else 'build/iran.html')
    target.write_text(page.replace('<!--cards-->', '\n'.join(cards)), encoding='utf8')
    print(f'{target}: {count}/{len(cards)} local images')


if __name__ == '__main__':
    main()
