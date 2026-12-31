"""Fetch the precise OFL revisions used by the Atlas lettering project."""

from csv import DictReader
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from .model import ROOT


@dataclass(frozen=True)
class Source:
    key: str
    family: str
    license: str
    url: str
    sha256: str
    license_url: str
    license_sha256: str

    @property
    def folder(self):
        return Path(".cache/atlas") / self.key

    def fetch(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        for name, url, checksum in (
            ("source.ttf", self.url, self.sha256),
            ("OFL.txt", self.license_url, self.license_sha256),
        ):
            path = self.folder / name
            if path.exists():
                data = path.read_bytes()
            else:
                with urlopen(url, timeout=50) as stream:
                    data = stream.read()
            if sha256(data).hexdigest() != checksum:
                raise ValueError(f"Checksum mismatch for {path}")
            if name == "OFL.txt" and b"SIL OPEN FONT LICENSE Version 1.1" not in data:
                raise ValueError(f"License mismatch for {path}")
            if not path.exists():
                path.write_bytes(data)
        return self.folder / "source.ttf"


with (ROOT / "upstream.csv").open(encoding="utf8") as stream:
    SOURCES = {source.key: source for source in map(lambda row: Source(**row), DictReader(stream))}


if __name__ == "__main__":
    for src in SOURCES.values():
        print(src.family, src.fetch())
