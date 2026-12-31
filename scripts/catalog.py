"""From the repository root: python scripts/catalog.py [--refresh]."""
import csv
import json
import sqlite3
import sys
from pathlib import Path
from urllib.parse import quote_plus
from urllib.request import urlopen

source = 'https://fonts.google.com/metadata/fonts'
catalog = Path('data/google.csv')
if '--refresh' in sys.argv:
    with urlopen(source, timeout=30) as response:
        entries = json.load(response)['familyMetadataList']
    rows = []
    for item in entries:
        if not item['isOpenSource']:
            continue
        name = item['family']
        axes = ' '.join(f"{a['tag']}:{a['min']}..{a['max']}" for a in item['axes'])
        rows.append([name, item['category'], ' | '.join(item['designers']),
                     ' '.join(sorted(set(item['subsets']) - {'menu'})), axes,
                     item['lastModified'], 'https://fonts.google.com/specimen/' + quote_plus(name)])
    if not rows or len(rows) != len({r[0] for r in rows}):
        raise ValueError('Empty or duplicate family list')
    temp = catalog.with_suffix('.tmp')
    with temp.open('w', newline='', encoding='utf8') as out:
        csv.writer(out, lineterminator='\n').writerows([
            ['family', 'category', 'designers', 'subsets', 'axes', 'modified', 'source'],
            *sorted(rows)])
    temp.replace(catalog)

Path('build').mkdir(exist_ok=True)
with sqlite3.connect('build/fonts.db') as db:
    db.execute('BEGIN')
    tables = [('fonts', catalog, 'family'),
              ('references_only', Path('data/references.csv'), 'family'),
              ('channels', Path('data/channels.csv'), 'handle'),
              ('resources', Path('data/resources.csv'), 'name'),
              ('lettering', Path('data/lettering.csv'), 'name'),
              ('design_cases', Path('data/design_cases.csv'), 'id'),
              ('applications', Path('data/applications.csv'), 'scenario'),
              ('history', Path('data/history.csv'), 'source'),
              ('revisions', Path('data/revisions.csv'), 'source,change'),
              ('masters', Path('data/masters.csv'), 'key'),
              ('persian_checks', Path('data/persian_checks.csv'), 'name'),
              ('iran', Path('data/iran.csv'), 'slug'),
              ('feedback', Path('data/feedback.csv'), 'slug,date'),
              ('studios', Path('data/studios.csv'), 'slug'),
              ('typo', Path('data/typo.csv'), 'slug'),
              ('source_archives', Path('data/source_archives.csv'), 'key'),
              ('research', Path('data/research.csv'), 'repo'),
              ('font_index', Path('data/font_index.csv'), 'family'),
              ('channel_review', Path('data/channel_review.csv'), 'handle'),
              ('ocr', Path('data/ocr.csv'), 'name,scenario,expected'),
              ('visual', Path('data/visual.csv'), 'slug')]
    db.execute('DROP VIEW IF EXISTS discovery')
    for table, file, key in tables:
        with file.open(encoding='utf8', newline='') as stream:
            reader = csv.reader(stream)
            columns = next(reader)
            if not all(c.isidentifier() for c in columns):
                raise ValueError(columns)
            db.execute(f'DROP TABLE IF EXISTS {table}')
            keys = ','.join(f'{k} COLLATE NOCASE' for k in key.split(','))
            db.execute(f'CREATE TABLE {table} ({",".join(columns)}, PRIMARY KEY({keys}))')
            db.executemany(f'INSERT INTO {table} VALUES ({",".join("?" for _ in columns)})', reader)
        print(table, db.execute(f'SELECT count(*) FROM {table}').fetchone()[0])
    db.execute('''CREATE VIEW discovery AS
                  SELECT handle AS name, lang, topic, 'telegram' AS platform,
                         scope AS kind, experiment AS application, url FROM channels
                  UNION ALL
                  SELECT name, lang, topic, 'web', kind, application, url FROM resources
                  UNION ALL
                  SELECT name, lang, topic, 'lettering', kind, application, url FROM lettering
                  UNION ALL
                  SELECT repo, 'mul', topic, 'github', kind, application, evidence FROM research''')
    db.execute('DROP VIEW IF EXISTS ocr_summary')
    db.execute('''CREATE VIEW ocr_summary AS
        SELECT name, scenario, count(*) AS samples, sum(psm='13') AS retries,
               round(avg(CAST(ocr_score AS REAL)),1) AS mean_score
        FROM ocr GROUP BY name,scenario''')
    db.execute('DROP VIEW IF EXISTS specimens')
    db.execute('''CREATE VIEW specimens AS
        WITH sources AS (
          SELECT slug, name, 'فونت‌ایران' AS publisher, 'fa' AS lang, designers,
                 usage, style, weights, source, image, sha256 FROM iran
          UNION ALL
          SELECT slug, name, publisher, lang, designers, usage, style, weights,
                 source, image, sha256 FROM studios
          UNION ALL
          SELECT slug, name, publisher, lang, designers, usage, style, weights,
                 source, image, sha256 FROM typo
        )
        SELECT sources.*, form, stroke, dots, trial
        FROM sources JOIN visual USING(slug, name)''')
    print('arabic subset', db.execute("SELECT count(*) FROM fonts WHERE ' '||subsets||' ' LIKE '% arabic %'").fetchone()[0])
