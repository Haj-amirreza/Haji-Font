"""Index release headings from checked source archives. Never execute upstream files."""
import csv
import hashlib
import re
from pathlib import Path
from zipfile import ZipFile

HEADER = re.compile(r'^(?:## +|نسخه +)(\d[^\n]*)',re.M)
PATTERNS = {
    'نقطه':'نقط|dots?',
    'ارقام':'عدد|رقم|اعداد|ارقام|صفر|digit|numeral',
    'فاصله':'فاصله|کرنینگ|kern|spacing',
    'اتصال':'اتصال|چسب|join|connect',
    'اعراب':'اعراب|حرکات|anchor|diacritic',
    'وزن':'وزن|ضخیم|نازک|سبک|weight|bold|thin',
    'متغیر':'درون.?یابی|وریبل|متغیر|interpolat|variable',
    'سازگاری':'ویندوز|اندروید|ورد|مرورگر|فتوشاپ|windows|android|word|browser',
}


def archive_rows():
    with open('data/source_archives.csv', encoding='utf8') as f:
        for row in csv.DictReader(f):
            path = Path('.cache/sources') / (row['key'] + '.zip')
            if hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
                raise ValueError(path)
            with ZipFile(path) as z:
                files = [s for s in z.namelist() if s.split('/',1)[-1]=='CHANGELOG.md']
                if not files:
                    continue
                text = z.read(files[0]).decode('utf8').replace('\r\n','\n')
            repo,rev = row['archive'].removeprefix('https://codeload.github.com/').split('/zip/')
            headers = list(HEADER.finditer(text))
            for i, h in enumerate(headers):
                line = text.count('\n',0,h.start())+1
                section = text[h.end():headers[i+1].start() if i+1<len(headers) else len(text)]
                topics = [tag for tag,pattern in PATTERNS.items() if re.search(pattern,section,re.I)]
                yield ['github',row['key'],row['name'],h.group(1).strip(),' | '.join(topics),
                       f'https://github.com/{repo}/blob/{rev}/CHANGELOG.md#L{line}']


if __name__=='__main__':
    target = Path('data/history.csv')
    with target.open(encoding='utf8') as f:
        rows = [r for r in csv.reader(f) if r[0]=='fontiran']
    result = [*archive_rows(),*rows]
    with target.open('w',encoding='utf8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([['platform','slug','name','release','topics','source'],*result])
    print(len(result))
