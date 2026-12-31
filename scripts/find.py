"""Search local discovery records. Example: python scripts/find.py --topic subtitle"""
import argparse
from pathlib import Path
import sqlite3

parser = argparse.ArgumentParser(description=__doc__)
for field in ('lang', 'topic', 'platform', 'kind'):
    parser.add_argument('--' + field, help='exact value')
filters = {k: v for k, v in vars(parser.parse_args()).items() if v}
db = Path('build/fonts.db')
if not db.exists():
    parser.error('Run python scripts/catalog.py first')
conditions = ' AND '.join(f'{key} = ?' for key in filters) or '1'
with sqlite3.connect(db.resolve().as_uri() + '?mode=ro', uri=True) as conn:
    query = f'SELECT name, lang, topic, application, url FROM discovery WHERE {conditions} ORDER BY lang, name'
    for name, lang, topic, application, url in conn.execute(query, list(filters.values())):
        print(f'{name} [{lang}/{topic}] {url}\n  {application}')
