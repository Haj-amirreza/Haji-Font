"""Experimental contextual drawings; keep the original Arabic GSUB/GPOS tables."""

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.ttVisitor import TTVisitor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from .ink import glyph_for, box


class Offset(TTVisitor):
    pass


@Offset.register(ot.SubstLookupRecord)
def visit(v, rec):
    rec.LookupListIndex += v.offset
    return False


def append_calt(t, fea):
    dummy = TTFont()
    dummy.setGlyphOrder(t.getGlyphOrder()[:])
    addOpenTypeFeaturesFromString(dummy, "feature calt {\n" + fea + "\n} calt;")
    src = dummy["GSUB"].table
    dst = t["GSUB"].table
    visitor = Offset()
    visitor.offset = len(dst.LookupList.Lookup)
    visitor.visit(src.LookupList)
    dst.LookupList.Lookup.extend(src.LookupList.Lookup)
    dst.LookupList.LookupCount = len(dst.LookupList.Lookup)
    indexes = [i + visitor.offset for i in src.FeatureList.FeatureRecord[0].Feature.LookupListIndex]
    records = dst.FeatureList.FeatureRecord
    calt = [i for i, f in enumerate(records) if f.FeatureTag == "calt"]
    if not calt:
        raise ValueError("This experiment expects an existing calt feature.")
    for i in calt:
        f = records[i].Feature
        f.LookupListIndex.extend(indexes)
        f.LookupCount = len(f.LookupListIndex)
    for script in dst.ScriptList.ScriptRecord:
        s = script.Script
        for lang in [s.DefaultLangSys] + [i.LangSys for i in s.LangSysRecord]:
            if lang and not set(calt).intersection(lang.FeatureIndex):
                # If no calt was active here, include only our two new rules.
                rec = ot.FeatureRecord()
                rec.FeatureTag = "calt"
                rec.Feature = ot.Feature()
                rec.Feature.FeatureParams = None
                rec.Feature.LookupListIndex = indexes[:]
                rec.Feature.LookupCount = len(indexes)
                if records[-1].FeatureTag != "calt":
                    records.append(rec)
                lang.FeatureIndex.append(len(records) - 1)
                lang.FeatureCount = len(lang.FeatureIndex)
    dst.FeatureList.FeatureCount = len(records)
    order = sorted(range(len(records)), key=lambda i: records[i].FeatureTag)
    remap = {v: i for i, v in enumerate(order)}
    dst.FeatureList.FeatureRecord = [records[i] for i in order]
    for script in dst.ScriptList.ScriptRecord:
        s = script.Script
        for lang in [s.DefaultLangSys] + [i.LangSys for i in s.LangSysRecord]:
            if lang:
                lang.FeatureIndex = sorted(remap[i] for i in lang.FeatureIndex)
                if lang.ReqFeatureIndex != 65535:
                    lang.ReqFeatureIndex = remap[lang.ReqFeatureIndex]


def proof(t):
    m = t.getBestCmap()
    sp = m[32]
    adv = t["hmtx"][sp][0]
    t["glyf"]["hajiNotice"] = glyph_for(box(20, -260, adv - 40, 72, 16))
    t["hmtx"]["hajiNotice"] = (adv, 20)
    t.setGlyphOrder(list(t["glyf"].glyphOrder))
    punct = " ".join(m[ord(x)] for x in "،؛؟!,.:")
    append_calt(t, f"sub {sp} {sp}' by hajiNotice; sub {sp}' [{punct}] by hajiNotice;")


def paint(t):
    from copy import deepcopy

    m = t.getBestCmap()
    colors = {}

    def alt(ch, index):
        g = m[ord(ch)]
        name = g + ".signal" + str(index)
        if name not in colors:
            t["glyf"][name] = deepcopy(t["glyf"][g])
            t["hmtx"][name] = t["hmtx"][g]
            colors[name] = {
                "Format": ot.PaintFormat.PaintGlyph,
                "Glyph": g,
                "Paint": {"Format": ot.PaintFormat.PaintSolid, "PaletteIndex": index, "Alpha": 1.0},
            }
        return name

    # Match the second glyph only, which keeps fallback and caret advances unchanged.
    rules = []
    for a, b, color in [
        ("=", "=", 0),
        ("!", "=", 1),
        ("=", ">", 2),
        ("&", "&", 0),
        ("|", "|", 2),
        ("/", "/", 1),
    ]:
        rules.append(f"sub {m[ord(a)]} {m[ord(b)]}' by {alt(b, color)};")
    t.setGlyphOrder(list(t["glyf"].glyphOrder))
    append_calt(t, "\n".join(rules))
    t["CPAL"] = buildCPAL([[(0.45, 0.31, 0.94, 1), (0.89, 0.22, 0.33, 1), (0.04, 0.62, 0.48, 1)]])
    t["COLR"] = buildCOLR(colors, version=1, glyphMap=t.getReverseGlyphMap())
