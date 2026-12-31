"""Package unmodified static comparison fonts from the pinned master archives."""
import csv
from pathlib import Path
import json
import hashlib
import io
import re
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from fontTools.ttLib import TTFont

ROOT = Path('docs/studio')
REF = ROOT/'references'
REF.mkdir(exist_ok=True)
with open('data/source_archives.csv', encoding='utf8') as f:
    archives={row['key']:row for row in csv.DictReader(f)}
refs=[]
for key,name in [('vazirmatn','Vazirmatn'),('Arad','Arad'),('Estedad','Estedad'),
                 ('samim-font','Samim'),('sahel-font','Sahel')]:
    src=archives[key]
    path=Path('.cache/sources')/(key+'.zip')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=src['sha256']:
        raise ValueError(path)
    files={}
    with ZipFile(path) as z:
        for member in z.namelist():
            rel=member.split('/',1)[1]
            if rel in ['LICENSE','OFL.txt']:
                (REF/(name+'-License.txt')).write_text(
                    '\n'.join(s.rstrip() for s in z.read(member).decode().splitlines()).rstrip()+'\n')
            if not re.fullmatch(r'(Fonts/MainFonts/Static_TTF|dist|fonts/ttf)/[^/]+\.ttf',rel):
                continue
            if 'Dots' in rel or 'VF.' in rel:
                continue
            data=z.read(member)
            with TTFont(io.BytesIO(data),checkChecksums=2) as font:
                weight=font['OS/2'].usWeightClass
                assert weight not in files
                files[weight]=Path(rel).name
                (REF/files[weight]).write_bytes(data)
    refs.append(dict(id=name,label=src['name'],usage='مرجع',files=dict(sorted(files.items())),source=src['archive']))
(REF/'manifest.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2)+'\n')
(ROOT/'catalog.js').write_text('const families='+json.dumps(
    json.loads((ROOT/'fonts/manifest.json').read_text())+refs,ensure_ascii=False,indent=2)+';\n')
with ZipFile(ROOT/'Haji-All.zip','w') as z:
    for d in [ROOT/'fonts',REF]:
        for p in sorted(d.iterdir()):
            z.writestr(ZipInfo(str(p.relative_to(ROOT))),p.read_bytes(),compress_type=ZIP_DEFLATED)
    z.writestr(ZipInfo('references/Apache-2.0.txt'),(ROOT/'fonts/Apache-2.0.txt').read_bytes(),compress_type=ZIP_DEFLATED)
print(sum(len(f['files']) for f in refs),'reference weights')
