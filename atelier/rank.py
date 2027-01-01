"""One ordered shortlist for the website and the installable family collections."""

import csv
import json
from io import StringIO
from pathlib import Path
from zipfile import ZipFile

from .bundle import pack
from .focus import FIVE
from .model import DIRS
from .press import OUT

CUTS = (40, 14, 12, 7, 6, 5, 3, 1)
FIRST = [
    *FIVE,
    "Pocket",
    "Moj",
    "Atlas55",
    "Code",
    "Atlas44",
    "Atlas25",
    "Atlas14",
    "Atlas08",
    "Atlas34",
]
# Curatorial order within each use case. No inferred user score.
NEXT = [
    "23",
    "43",
    "41",
    "06",
    "42",
    "39",
    "15",
    "27",
    "03",
    "24",
    "47",
    "49",
    "53",
    "51",
    "48",
    "50",
    "04",
    "01",
    "11",
    "12",
    "16",
    "21",
    "45",
    "54",
    "02",
    "05",
]
ORDER = FIRST + ["Atlas" + i for i in NEXT]
ORDER += ["Atlas" + k for k in DIRS if "Atlas" + k not in ORDER]
ORDER += ["Proof", "SignalCode"]
assert len(set(ORDER)) == len(ORDER) == 65


def build(dest):
    dest.mkdir(exist_ok=True, parents=True)
    table = StringIO()
    out = csv.writer(table, lineterminator="\n")
    out.writerow(["rank", "id", "family", "use", "edition", "weights", "groups"])
    with (
        ZipFile(OUT / "Haji-Focus.zip") as focus,
        ZipFile(OUT / "Haji-Press.zip") as press,
        ZipFile("docs/next/Haji-Atlas.zip") as atlas,
    ):
        package = {}
        for i, k in enumerate(ORDER, 1):
            if k.startswith("Atlas"):
                d = DIRS[k[-2:]]
                name, tag, n, ver = d.persian, d.use, 4, "0.300"
                folder = d.id + "-Haji" + d.latin + "/"
                sub = {
                    p[len(folder) :]: atlas.read(p)
                    for p in atlas.namelist()
                    if p.startswith(folder)
                }
                for field in ("directions.csv", "upstream.csv"):
                    package[field] = atlas.read(field)
            else:
                z = focus if k in FIVE else press
                record = next(
                    t for t in json.loads(z.read("catalog.json")) if t["id"] == k
                )
                name, tag = record["label"].split(" · ")
                ver = "0.400" if k in FIVE else "0.310"
                n = len(record["files"])
                sub = {
                    filename: z.read(filename)
                    for ttf in record["files"].values()
                    for filename in [ttf, ttf.replace(".ttf", ".woff2")]
                }
                for file in z.namelist():
                    if not file.endswith((".ttf", ".woff2")):
                        package[("Focus/" if k in FIVE else "Press/") + file] = z.read(
                            file
                        )
            out.writerow(
                [
                    i,
                    k,
                    name,
                    tag,
                    ver,
                    n,
                    " ".join("5+1" if j == 6 else str(j) for j in CUTS if i <= j),
                ]
            )
            for file, content in sub.items():
                package[f"{i:02d}-{k}/" + file] = content
            if i <= max(CUTS):
                assert n == 4, (k, n)
            if i in CUTS:
                label = "5plus1" if i == 6 else str(i)
                pack(
                    dest / f"Haji-Top{label}.zip",
                    {**package, "rank.csv": table.getvalue()},
                )
    (OUT / "rank.csv").write_text(table.getvalue())


def verify(dest):
    from hashlib import sha256

    hashes = {
        row["font"].replace(".ttf", "." + ext): row[ext + "_sha256"]
        for row in csv.DictReader((OUT / "focus.csv").read_text().splitlines())
        for ext in ("ttf", "woff2")
    }
    ranks = list(csv.DictReader((OUT / "rank.csv").read_text().splitlines()))
    previous = set()
    for count in reversed(CUTS):
        label = "5plus1" if count == 6 else str(count)
        with ZipFile(dest / f"Haji-Top{label}.zip") as z:
            assert z.testzip() is None
            assert len({n.casefold() for n in z.namelist()}) == len(z.namelist())
            assert (
                list(csv.DictReader(z.read("rank.csv").decode().splitlines()))
                == ranks[:count]
            )
            members = {n for n in z.namelist() if n.endswith((".ttf", ".woff2"))}
            assert members > previous
            for row in ranks[:count]:
                prefix = f"{int(row['rank']):02d}-{row['id']}/"
                group = [n for n in members if n.startswith(prefix)]
                assert len(group) == 8
                for ext in (".ttf", ".woff2"):
                    assert sum(n.endswith(ext) for n in group) == 4
                if row["id"] in FIVE:
                    for n in group:
                        assert sha256(z.read(n)).hexdigest() == hashes[Path(n).name]
            assert len(members) == count * 8
            previous = members
            print(label, len(members), "verified")


if __name__ == "__main__":
    target = Path("build/selections")
    build(target)
    verify(target)
