"""Reproducible static faces for the Persian title studio."""
import csv
import json
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen

from build import redraw, tabular_persian, polygon
from check import inputs, fetch, inspect_font
from persian_proof import fetch as verified

OUT = Path('docs/studio/fonts')
LABELS = {400: 'Regular', 500:'Medium', 600:'SemiBold', 700:'Bold', 800:'ExtraBold', 900:'Black'}
FAMILIES = [
    ('Boresh','برش','Cairo',600,'تیتر ریلز'),
    ('Moj','موج','Mikhak',600,'موشن‌تکست'),
    ('Kadr UI','کادر','Vazirmatn',400,'رابط کاربری'),
    ('Rava Text','روا','Parastoo',400,'زیرنویس'),
    ('Pixel','پیکسل','Vazirmatn',400,'بازی'),
    ('Zarb Display','ضرب','Vazirmatn',600,'کاور ویدیو'),
]


def replace(t, name, pen):
    gly = t['glyf']
    gly[name] = pen.glyph()
    gly[name].recalcBounds(gly)
    t['hmtx'][name] = t['hmtx'][name][0], gly[name].xMin


def dot(t, name, curves):
    g = t['glyf'][name]
    pen = TTGlyphPen(None)
    def pt(x,y):
        return round(g.xMin+x*(g.xMax-g.xMin)),round(g.yMin+y*(g.yMax-g.yMin))
    for path in curves:
        pen.moveTo(pt(*path[0]))
        for xy in path[1:]:
            if len(xy)==4:
                pen.qCurveTo(pt(*xy[:2]),pt(*xy[2:]))
            else:
                pen.lineTo(pt(*xy))
        pen.closePath()
    replace(t, name, pen)


def boresh(t):
    # Clipped tabs and two linked points with a V-shaped negative cut.
    one=[(0,0),(.08,.77),(.34,1),(1,1),(.91,.18),(.74,0)]
    two=[(0,0),(.045,.79),(.17,1),(.49,1),(.49,.57),(.59,1),(1,1),(.95,.18),
         (.85,0),(.51,0),(.52,.31),(.44,0)]
    bottom=[(x,y*.46) for x,y in two]
    top=[(.29+.45*x,.57+.43*y) for x,y in one]
    dot(t,'dotabovear',[one])
    dot(t,'twodotshorizontalabovear',[two])
    dot(t,'threedotsupabovear',[bottom,top])
    dot(t,'threedotsdownbelowar',[[(1-x,1-y) for x,y in p] for p in [bottom,top]])
    # Change flat terminals on ascending strokes without moving the joining edge.
    for k in ['uni0627','uniFE8E','uni0644','uniFEDF','uniFEE0','uniFEDE']:
        g=t['glyf'][k]
        if g.isComposite():
            continue
        for i,(x,y) in enumerate(g.coordinates):
            x2,y2=g.coordinates[(i+1)%len(g.coordinates)]
            if y==y2==g.yMax and x2-x>70:
                g.coordinates[i]=(x,y-round((x2-x)*.29))
        g.recalcBounds(t['glyf'])
    # A distinct Persian code point, using the upstream heh-with-hamza shapes.
    for table in t['cmap'].tables:
        if table.isUnicode() and table.format in (4,12):
            table.cmap[0x06C0]='uni06C2'
    for char in '۷۸':
        name=t.getBestCmap()[ord(char)]
        g=t['glyf'][name]
        pen=TTGlyphPen(None)
        a=.19+(t['OS/2'].usWeightClass-700)*.00033
        shape=[(0,1),(a,1),(.5,.34),(1-a,1),(1,1),(.62,0),(.38,0)]
        if char=='۸':
            shape=[(1-x,1-y) for x,y in shape]
        polygon(pen,(g.xMin,g.yMin,g.xMax-g.xMin,g.yMax-g.yMin),shape)
        replace(t,name,pen)
    dot(t,'uni06F0',[one,[(.32,.31),(.64,.31),(.68,.69),(.36,.69)]])


def moj(t):
    # A droplet, a low wave and a separate seed.
    seed=[(.04,.38),(.02,.9,.94,1),(1,.39,.77,.14),(.6,-.02,.31,.04),(.06,.08,.04,.38)]
    wave=[(.01,.37),(.04,.71,.27,.89),(.48,1.07,.72,.88),
          (1.1,.58,.97,.25),(.89,-.01,.65,.22),(.5,.39,.32,.17),(.02,-.13,.01,.37)]
    low=[[v*.55 if i%2 else v for i,v in enumerate(pt)] for pt in wave]
    high=[[.58+v*.42 if i%2 else .28+v*.43 for i,v in enumerate(pt)] for pt in seed]
    dot(t,'uniE000',[seed])
    dot(t,'uniE001',[wave])
    dot(t,'uniE003',[low,high])
    dot(t,'uniE002',
        [[[1-v for v in pt] for pt in p] for p in [low,high]])
    outer=[(.04,.46),(.02,.96,.66,1),(.96,1,1,.56),(1,.03,.41,.01),(.08,0,.04,.46)]
    inner=[(.35,.47),(.36,.24,.53,.31),(.71,.39,.68,.59),(.67,.77,.5,.69),(.36,.64,.35,.47)]
    dot(t,'uni06F0',[outer,inner])


def get_source(base):
    if base=='Mikhak':
        with open('data/masters.csv',encoding='utf8') as f:
            row=next(r for r in csv.DictReader(f) if r['key']==base)
        return (verified(row['render_url'],row['render_sha256']),
                verified(row['license_url'],row['license_sha256']),row['render_url'])
    row=inputs()[base]
    folder=fetch(row)
    return folder/'source.ttf',folder/'OFL.txt',row['url']


def build(family,base,weight,source):
    t=TTFont(source,recalcTimestamp=False)
    axes={a.axisTag:a.defaultValue for a in t['fvar'].axes}
    axes['wght']=weight
    if family=='Boresh':
        axes.update(slnt=-5,wght=weight+100)
    elif family=='Moj':
        axes['KSHD']=117
    instantiateVariableFont(t,axes,inplace=True)
    for key in ('STAT','DSIG'):
        if key in t:
            del t[key]
    if family=='Boresh':
        boresh(t)
    elif family=='Pixel':
        from pixel import pixelize
        tabular_persian(t)
        pixelize(t)
    elif family=='Moj':
        moj(t)
    else:
        redraw(t,*{'Kadr UI':(.18,.78,.27),'Rava Text':(.39,.93,.225),
                   'Zarb Display':(.06,.87,.355)}[family])
        tabular_persian(t)
    gly=t['glyf']
    for name in t.getGlyphOrder():
        g=gly[name]
        if g.isComposite():
            g.recalcBounds(gly)
            t['hmtx'][name]=(t['hmtx'][name][0],g.xMin)
    style=LABELS[weight]
    family='Haji '+family
    ps=family.replace(' ','')+'-'+style
    names=t['name']
    bold=weight==700
    legacy=family if weight in (400,700) else family+' '+style
    for n in (1,2,3,4,5,6,16,17,18,21,22,25):
        names.removeNames(nameID=n)
    for k,v in {1:legacy,2:'Bold' if bold else 'Regular',3:'0.200;HAJI;'+ps,4:family+' '+style,
                5:'Version 0.200',6:ps,16:family,17:style,
                10:f'Modified {base} at {axes} by Haji Font. Persian display studies. '+(names.getDebugName(10) or '')}.items():
        names.setName(v,k,3,1,0x409)
    os=t['OS/2']
    os.usWeightClass=weight
    os.fsSelection=(os.fsSelection&~(97|512))|(32 if bold else 64)
    os.achVendID='HAJI'
    t['head'].macStyle=(t['head'].macStyle&~3)|int(bold)
    t['head'].fontRevision=.2
    path=OUT/(ps+'.ttf')
    t.save(path)
    result=inspect_font(path)
    if result[:3]!=['','',''] or not all(result[3:]):
        raise ValueError((ps,result))
    return path.name


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for family,label,base,start,usage in FAMILIES:
        source,license_file,url=get_source(base)
        (OUT/(base+'-OFL.txt')).write_text(license_file.read_text().rstrip()+'\n')
        files={weight:build(family,base,weight,source) for weight in range(start,start+301,100)}
        print(family,files,flush=True)
        manifest.append(dict(id=family.split()[0],label=label,usage=usage,files=files,base=base,
                             source=url,sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    for src in ('Apache-2.0.txt','Lora-OFL.txt'):
        (OUT/src).write_bytes((Path('prototypes')/src).read_bytes())
    package()


def package():
    for p in OUT.glob('*.txt'):
        p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines()).rstrip()+'\n')
    with ZipFile(OUT.parent/'Haji-Studio.zip','w') as z:
        for p in sorted(OUT.iterdir()):
            info=ZipInfo('Haji-Studio/'+p.name)
            z.writestr(info,p.read_bytes(),compress_type=ZIP_DEFLATED)


if __name__=='__main__':
    main()
