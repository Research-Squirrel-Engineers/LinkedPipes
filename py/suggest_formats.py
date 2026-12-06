"""Suggest file formats for registry tools that have none yet. Suggestions are guesses and are never used until a person confirms them.

For every tool without lp:canRead / lp:canWrite the script looks for names of file formats in its name and description and, for a few
well-known platforms (QGIS plugin, R package, ...), for the formats these usually work with. It writes data/format_suggestions.csv:

  tool        registry id        name       tool name          direction  reads | writes | unclear (a guess from the verbs in the same sentence)
  label       format name        format     IRI of the format  (empty = not looked up yet; py/lookup_format_iris.py proposes candidates)
  confidence  mention (the format is named in the text) | platform (typical for the platform, not stated)
  evidence    the words the guess rests on
  status      empty = open; yes = confirmed; no = wrong. Edit this column and the direction by hand.

py/import_formats.py takes every line with status yes (and an IRI) into the registry. A new run keeps what a person has entered.

Usage:  python py/suggest_formats.py        (needs rdflib)"""
from __future__ import annotations

import csv
import re
import sys

import lp_pipes as L

ROOT = L.ROOT
OUT = ROOT / "data" / "format_suggestions.csv"
FIELDS = ["tool", "name", "direction", "label", "format", "confidence", "evidence", "status"]
WD = "http://www.wikidata.org/entity/"
# label -> (regex that names the format in a text, IRI or "")   IRIs only where a person has looked them up on Wikidata
FORMATS = {
    "comma-separated values": (r"\bCSV\b|comma[- ]separated", WD + "Q935809"),
    "Turtle": (r"\bturtle\b|\bTTL\b", WD + "Q114409"),
    "HTML": (r"\bHTML\b", WD + "Q8811"),
    "TEI/XML": (r"\bTEI\b", WD + "Q124622467"),
    "JSON-LD": (r"JSON-LD", WD + "Q6108942"),
    "RDF/XML": (r"RDF/XML", ""),
    "GeoJSON": (r"GeoJSON", ""),
    "JSON": (r"\bJSON\b(?!-)", ""),
    "XML": (r"\bXML\b(?!\w)", ""),
    "Shapefile": (r"shapefile", ""),
    "GeoPackage": (r"geopackage|\bGPKG\b", ""),
    "KML": (r"\bKML\b", ""),
    "GPX": (r"\bGPX\b", ""),
    "GML": (r"\bGML\b", ""),
    "PDF": (r"\bPDF\b", ""),
    "DOT (Graphviz)": (r"graphviz|\.dot\b", ""),
    "Excel workbook": (r"\bexcel\b|\bxlsx?\b", ""),
    "SVG": (r"\bSVG\b", ""),
    "PNG": (r"\bPNG\b", ""),
    "GeoTIFF": (r"geotiff", ""),
    "LAS point cloud": (r"\bLAS\b|\bLAZ\b|point cloud", ""),
    "OBJ": (r"\bOBJ\b", ""),
    "glTF": (r"\bglTF\b|\bGLB\b", ""),
    "QR code image": (r"qr[- ]code", ""),
}
# platform -> (regex on name + description, formats it usually works with); a hint only
PLATFORMS = {
    "QGIS": (r"\bQGIS\b", ["Shapefile", "GeoPackage", "GeoJSON"]),
    "Recogito": (r"\bRecogito\b", ["TEI/XML", "GeoJSON"]),
    "Graphviz": (r"graphviz", ["DOT (Graphviz)"]),
}
READ = r"\b(read|reads|import|imports|load|loads|open|opens|parse|parses|input|from)\b"
WRITE = r"\b(write|writes|export|exports|save|saves|output|outputs|produce|produces|generate|generates|create|creates|convert|converts|to)\b"


def direction(sentence: str, m: re.Match) -> str:
    before = sentence[:m.start()].lower()[-60:]
    r, w = [x.end() for x in re.finditer(READ, before)], [x.end() for x in re.finditer(WRITE, before)]
    if r and (not w or r[-1] > w[-1]):
        return "reads"
    if w and (not r or w[-1] > r[-1]):
        return "writes"
    return "unclear"


def suggestions(reg) -> list[dict]:
    rows = []
    known = set(reg.subjects(L.LP.canRead, None)) | set(reg.subjects(L.LP.canWrite, None))
    for t in sorted(reg.subjects(L.RDF.type, L.RSET.Tool), key=str):
        if t in known:
            continue
        tid = str(t).rsplit("/", 1)[-1]
        name = str(next(reg.objects(t, L.RSET.name), tid))
        desc = str(next(reg.objects(t, L.RSET.description), ""))
        text = f"{name}. {desc}"
        for label, (rx, iri) in FORMATS.items():
            for s in re.split(r"(?<=[.;])\s+", text):
                m = re.search(rx, s, re.I if label in ("Excel workbook", "Shapefile", "GeoPackage", "DOT (Graphviz)", "GeoTIFF", "QR code image", "LAS point cloud", "Turtle") else 0)
                if m:
                    rows.append({"tool": tid, "name": name, "direction": direction(s, m), "label": label, "format": iri,
                                 "confidence": "mention", "evidence": s.strip()[:120], "status": ""})
                    break
        for plat, (rx, labels) in PLATFORMS.items():
            if re.search(rx, text, re.I):
                for label in labels:
                    if not any(r["tool"] == tid and r["label"] == label for r in rows):
                        rows.append({"tool": tid, "name": name, "direction": "unclear", "label": label, "format": FORMATS[label][1],
                                     "confidence": "platform", "evidence": plat, "status": ""})
    return rows


def merge(new: list[dict], old: list[dict]) -> list[dict]:
    """Keep what a person entered (status, format, direction) for lines that are still suggested; lines of old that a person has decided stay."""
    key = lambda r: (r["tool"], r["label"])
    kept = {key(r): r for r in old}
    out = {}
    for r in new:
        o = kept.get(key(r))
        if o:
            for f in ("status", "format", "direction"):
                if o.get(f):
                    r[f] = o[f]
        out[key(r)] = r
    for k, o in kept.items():
        if k not in out and o.get("status"):
            out[k] = o
    return sorted(out.values(), key=lambda r: (r["name"].lower(), r["tool"], r["label"]))


def main() -> int:
    reg = L.load_registry()
    old = []
    if OUT.exists():
        with OUT.open(encoding="utf8", newline="") as fh:
            old = list(csv.DictReader(fh))
    rows = merge(suggestions(reg), old)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n"); w.writeheader()
        for r in rows:
            w.writerow({f: r.get(f, "") for f in FIELDS})
    tools = {r["tool"] for r in rows}
    print(f"{len(rows)} suggestions for {len(tools)} tools -> {OUT.relative_to(ROOT)}; "
          f"{sum(1 for r in rows if r['status'] == 'yes')} confirmed, {sum(1 for r in rows if r['format'])} with an IRI")
    return 0


if __name__ == "__main__":
    sys.exit(main())
