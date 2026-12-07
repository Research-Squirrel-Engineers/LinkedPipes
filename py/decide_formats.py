"""Record the decisions on the file formats of QGIS plugins (README check of 2026-12-07) in data/format_suggestions.csv and data/tool_formats.csv.

Only what a README says counts. A suggestion of the kind "platform" (a typical format of QGIS plugins) is no evidence:
  yes  the README names the format and its direction
  no   the README was read and does not name the format
Tools whose README was not read stay open. Running the script twice changes nothing.

Evidence (READMEs of 2026-12-07):
  ArchaeoAstroInsight  https://github.com/geo-andrei/ArchaeoAstroInsight   reads SHP (checkbox "Use existing features (SHP)") and LAS/LAZ point clouds; writes results.csv
  ede_interpolation    https://github.com/demjanp/ede_interpolation          reads a Shapefile of points; writes GeoTIFF and CSV
  OpenLidarToolbox     https://stefaneichert.github.io/OpenLidarToolbox      reads LAZ/LAS ("unclassified point cloud in LAZ/LAS format"); names no output format
  QGIS-visibility-analysis, senscape, pyArchInit: the READMEs name no data format
  Tachy2GIS_arch       https://github.com/Landesamt-fuer-Archaeologie-Sachsen/Tachy2GIS_arch   names Shapefiles, without a direction: left open

Usage:  python py/decide_formats.py"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SUG, TF = DATA / "format_suggestions.csv", DATA / "tool_formats.csv"

YES = [("DHYF71QJ", "Shapefile", "reads"), ("6BIBIDE2", "Shapefile", "reads"), ("3R9EJ8Z1", "LAS point cloud", "reads")]
NO = ([("DHYF71QJ", f, None) for f in ("GeoJSON", "GeoPackage")] + [("6BIBIDE2", f, None) for f in ("GeoJSON", "GeoPackage")]
      + [(t, f, None) for t in ("U8PQZXXS", "ARV5RCI8", "NOI12LCO") for f in ("GeoJSON", "GeoPackage", "Shapefile")]
      + [("IU62U4BP", f, None) for f in ("GeoJSON", "GeoPackage")]
      + [("3R9EJ8Z1", f, None) for f in ("GeoJSON", "GeoPackage", "Shapefile")])
ADD = [("DHYF71QJ", "reads", "http://www.wikidata.org/entity/Q27441566", "LAS point cloud"),
       ("DHYF71QJ", "writes", "http://www.wikidata.org/entity/Q935809", "comma-separated values"),
       ("6BIBIDE2", "writes", "http://www.wikidata.org/entity/Q935809", "comma-separated values"),
       ("6BIBIDE2", "writes", "http://www.wikidata.org/entity/Q1502796", "GeoTIFF")]


def main():
    with SUG.open(encoding="utf8", newline="") as fh:
        rd = csv.DictReader(fh); fields = rd.fieldnames; rows = list(rd)
    hit = 0
    for status, items in (("yes", YES), ("no", NO)):
        for tool, label, direction in items:
            for r in rows:
                if r["tool"] == tool and r["label"] == label:
                    r["status"] = status
                    if direction: r["direction"] = direction
                    hit += 1
    expected = len(YES) + len(NO)
    with SUG.open("w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    with TF.open(encoding="utf8", newline="") as fh:
        rd = csv.DictReader(fh); tf_fields = rd.fieldnames; tf = list(rd)
    have = {(r["tool"], r["direction"], r["format"]) for r in tf}
    added = 0
    for tool, direction, iri, label in ADD:
        if (tool, direction, iri) not in have:
            tf.append({"tool": tool, "direction": direction, "format": iri, "label": label}); added += 1
    with TF.open("w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=tf_fields, lineterminator="\n"); w.writeheader(); w.writerows(tf)
    print(f"{hit} of {expected} suggestion lines decided, {added} lines added to tool_formats.csv")
    if hit != expected:
        print("WARNING: some lines were not found; check data/format_suggestions.csv")


if __name__ == "__main__":
    main()
