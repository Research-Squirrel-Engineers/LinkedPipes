"""Propose Wikidata items for the formats of data/formats.csv that have no IRI yet. Needs the network (run it on your own machine).

For every format without an IRI the script asks the Wikidata search for items and lists the first candidates with description and media type (P1163);
it also writes them to data/format_candidates.csv. Pick the right item by hand and write its IRI (http://www.wikidata.org/entity/Q...) into the column 'iri'
of data/formats.csv, then run  python py/annotate_pipes.py  and  python py/suggest_formats.py.
Usage:  python py/lookup_format_iris.py"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
UA = {"User-Agent": "linkedpipes-lookup/0.1 (https://github.com/Research-Squirrel-Engineers/LinkedPipes)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def main():
    with (DATA / "formats.csv").open(encoding="utf8", newline="") as fh:
        labels = [r["label"] for r in csv.DictReader(fh) if r["label"] and not r["iri"].strip()]
    rows = []
    for label in labels:
        s = get("https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&language=en&type=item&limit=6&search=" + urllib.parse.quote(label + " file format"))
        hits = s.get("search", [])
        ents = get("https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=claims&ids=" + "|".join(h["id"] for h in hits))["entities"] if hits else {}
        print("==", label)
        for h in hits:
            claims = ents.get(h["id"], {}).get("claims", {})
            mt = ", ".join(c["mainsnak"]["datavalue"]["value"] for c in claims.get("P1163", []) if "datavalue" in c["mainsnak"])
            inst = ", ".join(c["mainsnak"]["datavalue"]["value"]["id"] for c in claims.get("P31", []) if "datavalue" in c["mainsnak"])
            print(f"   {h['id']} | {h.get('label')} | {h.get('description', '')} | media type: {mt} | instance of: {inst}")
            rows.append([label, h["id"], h.get("label", ""), h.get("description", ""), mt, inst])
    with (DATA / "format_candidates.csv").open("w", encoding="utf8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(["label", "qid", "wikidata_label", "description", "media_type", "instance_of"]); w.writerows(rows)
    print(f"\n{len(rows)} candidates for {len(labels)} formats -> data/format_candidates.csv")


if __name__ == "__main__":
    main()
