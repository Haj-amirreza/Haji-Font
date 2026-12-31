"""A family has a fixed drawing direction and four independently drawn optical cuts."""

from dataclasses import dataclass
from pathlib import Path
import csv

ROOT = Path("sources/atlas")
OUT = Path("build/atlas")
WEB = Path("docs/atlas")
VERSION = "0.300"
PROJECT = "Haji Font Project"
SITE = "https://github.com/Haj-amirreza/Haji-Font"
STYLES = {
    300: "Light",
    400: "Regular",
    500: "Medium",
    600: "SemiBold",
    700: "Bold",
    800: "ExtraBold",
    900: "Black",
}
WEIGHT_SETS = {
    "light": (300, 400, 500, 600),
    "normal": (400, 500, 600, 700),
    "heavy": (500, 600, 700, 800),
    "poster": (600, 700, 800, 900),
}


@dataclass(frozen=True)
class Direction:
    id: str
    latin: str
    persian: str
    phrase: str
    use: str
    base: str
    voice: str
    start: int
    end: int
    width: int
    height: int
    lean: int
    body: str
    terminal: str
    dots: str
    accent: str
    paper: str
    ink: str
    design: str

    @property
    def photo(self):
        return {"40": "39", "49": "48", "55": None}.get(self.id, self.id)

    @property
    def family(self):
        return "Haji " + self.latin

    @property
    def weights(self):
        if self.base == "grid":
            key = (
                "light"
                if self.start < 58
                else "poster"
                if self.start > 98
                else "heavy"
                if self.start >= 82
                else "normal"
            )
        else:
            key = (
                "light"
                if self.start <= 345
                else "poster"
                if self.start >= 530
                else "heavy"
                if self.start >= 450
                else "normal"
            )
        return WEIGHT_SETS[key]

    def stroke(self, weight):
        return round(self.start + (self.end - self.start) * self.weights.index(weight) / 3)

    def filename(self, weight):
        return f"Haji{self.latin}-{STYLES[weight]}.ttf"


def directions():
    with (ROOT / "directions.csv").open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            for k in ("start", "end", "width", "height", "lean"):
                row[k] = int(row[k])
            yield Direction(**row)


DIRS = {d.id: d for d in directions()}
