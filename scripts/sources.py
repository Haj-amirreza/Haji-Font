"""Download or verify exact source archives. Never extract or execute archive content."""
import argparse
import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from urllib.parse import unquote
from urllib.request import urlopen
import zipfile


def verify(path, master):
    uri = master['master'].split('/', 7)
    suffix = '/' + unquote(uri[-1]).rstrip('/')
    with zipfile.ZipFile(path) as archive:
        if not any('/' + f.split('/', 1)[-1].rstrip('/') == suffix for f in archive.namelist()):
            raise ValueError(f'Missing design source {suffix}')
        bad = archive.testzip()
        if bad:
            raise ValueError(f'CRC error in {bad}')
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--key', help='Only process one project, e.g. Mikhak')
    args = parser.parse_args()
    root = Path('.cache/sources')
    root.mkdir(parents=True, exist_ok=True)
    with open('data/masters.csv',encoding='utf8') as f:
        masters = {r['key']: r for r in csv.DictReader(f)}
    with open('data/source_archives.csv',encoding='utf8') as f:
        rows = {r['key']: r for r in csv.DictReader(f)}
    for key in [args.key] if args.key else masters:
        row = rows[key]
        path = root / (key+'.zip')
        if not path.exists() and args.fetch:
            if not row['archive'].startswith('https://codeload.github.com/'):
                raise ValueError(key)
            time.sleep(1)
            with TemporaryDirectory(dir=root) as scratch:
                temp = Path(scratch) / "download.zip"
                with urlopen(row["archive"], timeout=90) as response, temp.open("wb") as tmp:
                    while chunk := response.read(1024*1024):
                        tmp.write(chunk)
                if verify(temp, masters[key]) != row['sha256']:
                    raise ValueError(f'Archive changed for {key}. Review pinned version before updating.')
                temp.replace(path)
        if verify(path, masters[key]) != row['sha256']:
            raise ValueError(key)
        print(key, 'OK')


if __name__ == '__main__':
    main()
