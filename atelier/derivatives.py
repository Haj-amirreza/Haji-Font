"""Static, renamed OFL cuts with individually spaced points, numerals and strokes."""

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from .model import DIRS, OUT
from .builder import add_file_style, COPYRIGHT
from .sources import SOURCES
from .transform import Layout
from .redraw import AXES, replace_points


def location(d, weight):
    return {"wght": d.stroke(weight), **AXES.get(d.id, {})}


def base_face(d, weight):
    t = TTFont(SOURCES[d.base].fetch(), recalcTimestamp=False)
    axes = location(d, weight)
    assert {a.axisTag for a in t["fvar"].axes} == set(axes)
    for axis in t["fvar"].axes:
        assert axis.minValue <= axes[axis.axisTag] <= axis.maxValue
    instantiateVariableFont(t, axes, inplace=True)
    return t


def render_face(d, weight):
    t = base_face(d, weight)
    if 0x6C0 not in t.getBestCmap():
        # The five source revisions share both the isolated and final forms of
        # heh-with-hamza. Unicode joining type still comes from U+06C0 in text.
        shared = t.getBestCmap()[0x6C2]
        for sub in t["cmap"].tables:
            if sub.isUnicode() and sub.format in (4, 12):
                sub.cmap[0x6C0] = shared
    count = replace_points(t, d)
    Layout(d).apply(t)
    original = t["name"].getDebugName(0)
    t["name"].setName(original + "\n" + COPYRIGHT + " (modifications)", 0, 3, 1, 0x409)
    add_file_style(
        t,
        d,
        weight,
        f"Haji Atlas {d.id}, modified from {SOURCES[d.base].family} under OFL 1.1. {count} point designs recut. See included source and license records.",
    )
    return t


if __name__ == "__main__":
    import sys

    OUT.mkdir(parents=True, exist_ok=True)
    for key in sys.argv[1:]:
        d = DIRS[key]
        for w in d.weights:
            print(key, w, flush=True)
            render_face(d, w).save(OUT / d.filename(w))
