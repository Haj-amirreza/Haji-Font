"""Persian OCR regression benchmark, not a human legibility rating."""
import csv
import io
import os
import subprocess
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
if __package__:
    from .persian_proof import fetch
else:
    from persian_proof import fetch

MODEL = 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/88169441a5a6de8aa40939d709b3db1ab4270774/fas.traineddata'
DIGEST = 'db1c0a91208aff00d3cf1ed2c1d23f76419afd5f024688b4f71adc3f2ce4a505'
CASES = [
    ('game', 22, 'مرحله ۷ از ۸'),
    ('subtitle', 32, 'پشت پنجره باران می‌بارد'),
    ('reels', 48, 'پنج‌شنبه برمی‌گردیم'),
    ('poster', 64, 'جشن شب‌های تهران'),
    ('game', 22, 'زمان باقی‌مانده ۳۰'),
    ('subtitle', 32, 'شاید دوباره به خانه برگردیم'),
    ('reels', 48, 'شروع یک قصه تازه'),
    ('poster', 64, 'سفر به شهر خاموش'),
    ('game', 22, 'امتیاز تیم ۱۲۵'),
    ('subtitle', 32, 'چیزی تا رسیدن قطار نمانده'),
    ('reels', 48, 'یک دقیقه تا پایان'),
    ('poster', 64, 'پاییز پشت شیشه'),
]


def normalize(text):
    text = unicodedata.normalize('NFC', text).translate(str.maketrans('يك', 'یک'))
    return ''.join(c for c in text if not c.isspace() and unicodedata.category(c) != 'Cf')


def distance(a, b):
    prev = list(range(len(b)+1))
    for i, c in enumerate(a, 1):
        row = [i]
        for j, d in enumerate(b, 1):
            row.append(min(prev[j]+1, row[-1]+1, prev[j-1]+(c != d)))
        prev = row
    return prev[-1]


def fonts():
    with open('data/masters.csv', encoding='utf8') as f:
        for row in csv.DictReader(f):
            if row['render_url']:
                yield row['name'], fetch(row['render_url'], row['render_sha256'])
    for path in sorted(Path('prototypes').glob('*.ttf')):
        yield path.stem.split('-')[0], path


def render(path, size, line):
    face = ImageFont.truetype(str(path), size)
    bounds = face.getbbox(line, language='fa', direction='rtl')
    image = Image.new('L', (bounds[2]-bounds[0]+48, bounds[3]-bounds[1]+48), 255)
    ImageDraw.Draw(image).text((24-bounds[0],24-bounds[1]), line, font=face, fill=0,
                               language='fa', direction='rtl')
    return image


def main():
    model = fetch(MODEL, DIGEST)
    target = Path('build/ocr')
    target.mkdir(parents=True, exist_ok=True)
    (target/'fas.traineddata').write_bytes(model.read_bytes())
    rows = []
    for name, path in fonts():
        with TTFont(path) as t:
            cmap = t.getBestCmap()
        for use, size, text in CASES:
            if any(ord(c) not in cmap for c in normalize(text)):
                print('Missing characters:', name, use)
                continue
            buf = io.BytesIO()
            render(path, size, text).save(buf, format='PNG')
            for mode in ('7', '13'):
                proc = subprocess.run(['tesseract','stdin','stdout','--tessdata-dir',str(target),
                                   '-l','fas','--psm',mode], input=buf.getvalue(), capture_output=True,
                                  env=dict(os.environ, OMP_THREAD_LIMIT='1'), check=True)
                output = ' '.join(proc.stdout.decode().split())
                if normalize(output):
                    break
            errors = distance(normalize(text), normalize(output))
            score = max(0, round(100*(1-errors/len(normalize(text))), 1))
            rows.append([name,use,size,text,output,mode,errors,score])
    if not rows:
        raise RuntimeError('No samples tested')
    with open('data/ocr.csv','w',encoding='utf8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([
            ['name','scenario','px','expected','observed','psm','edits','ocr_score'], *rows])
    print(len(rows), 'completed')


if __name__ == '__main__':
    main()
