"""Build independent Atlas families, then validate the saved files."""

from concurrent.futures import ProcessPoolExecutor
from .model import DIRS, OUT
from .builder import render_face as original
from .derivatives import render_face as modified
from scripts.check import inspect_font
import ots


def build(pair):
    d, w = pair
    name = OUT / d.filename(w)
    t = (original if d.base == "grid" else modified)(d, w)
    t.save(name)
    if inspect_font(name) != ["", "", "", True, True]:
        raise ValueError(name)
    ots.sanitize(str(name), capture_output=True)
    return name


if __name__ == "__main__":
    import sys

    OUT.mkdir(exist_ok=True, parents=True)
    jobs = [(d, w) for d in DIRS.values() if not sys.argv[1:] or d.id in sys.argv[1:] for w in d.weights]
    with ProcessPoolExecutor(4) as pool:
        for path in pool.map(build, jobs):
            print(path, flush=True)
