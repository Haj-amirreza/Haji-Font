"""Render the study sheet and a same-weight visual regression proof."""
from PIL import Image, ImageDraw, ImageFont, features
from build import STUDIES, OUT
from pathlib import Path

if not features.check('raqm'):
    raise RuntimeError('Pillow with libraqm is needed for Persian shaping')


def face(family, size, base=False):
    file = (Path('build') / (family+'-base.ttf') if base else
            OUT / (family.replace(' ', '') + '-Regular.ttf'))
    return ImageFont.truetype(str(file), size)


paper = '#F5F1E6'
ink = '#161728'
lime = '#DEFC61'
coral = '#FF6646'
sheet = Image.new('RGB', (1200, 1500), ink)
d = ImageDraw.Draw(sheet)
proof = Image.new('RGB', (1240, 990), paper)
p = ImageDraw.Draw(proof)
texts = [
    ('کادر', 'زیرنویس و بازی', 'چیزی تا صبح نمانده…', 'مرحله ۷ از ۸   /   پیشرفت ۷۰٪'),
    ('ضرب', 'ریلز و موشن', 'بزن بریم بالا!', 'پشتِ صحنه   /   قسمت ۰۸'),
    ('روا', 'پوستر و عنوان', 'شبِ روشنِ تهران', 'پنج‌شنبه، ساعت ۱۸:۳۰   /   ورودی ۷'),
]
ui = 'Haji Kadr'
d.text((62,70),'HAJI   /   FONT',font=face(ui,37),fill=lime,anchor='lm')
d.text((1138,70),'مطالعات فارسی    /    ۰.۱',font=face(ui,32),fill=paper,anchor='rm')
for i, ((family, source, weight, *_), (title, use, headline, sample)) in enumerate(zip(STUDIES, texts)):
    y = 142 + i*433
    bg, fg, accent = [(paper, ink, '#4142B8'), (lime, ink, ink), ('#3433A3', paper, lime)][i]
    d.rounded_rectangle((40,y,1160,y+409), radius=24, fill=bg)
    d.text((88,y+55), f'0{i+1}    /    {family.upper()}    {weight}', font=face(ui,26), anchor='lm',fill=accent)
    d.text((1110,y+55),title+'    /    '+use,font=face(ui,32),anchor='rm',fill=accent)
    d.line((88,y+100,1110,y+100),fill=accent,width=2)
    size = [105,126,143][i]
    while d.textlength(headline, font=face(family,size)) > 1010:
        size -= 1
    d.text((1110,y+249),headline,font=face(family,size),anchor='rs',fill=fg,language='fa')
    d.text((1110,y+354),sample,font=face(family,42),anchor='rs',fill=fg,language='fa')
    d.text((88,y+354),'۰۷۸',font=face(family,64),anchor='ls',fill=accent,language='fa')
    for j, base in enumerate([True, False]):
        yy = 330*i+150*j
        p.text((40,yy+20), (source if base else family)+'  /  '+str(weight),font=face(ui,21),fill=ink)
        p.text((1180,yy+94),'پیش‌نمایش ۰۷۸  /  پشتِ پنجره، ژاله و تو',font=face(family,55,base),anchor='rs',fill=ink,language='fa')
        p.text((1180,yy+140),'می‌روم، نمی‌روم   ۱۲۳۴۵۶۷۸۹۰   2026  —  ث ش چ ژ ی گ ک',font=face(family,29,base),anchor='rs',fill=ink,language='fa')
    p.line((40,322+i*330,1200,322+i*330),fill=coral,width=2)
sheet.save('docs/specimen.png')
proof.save('docs/compare.png')
