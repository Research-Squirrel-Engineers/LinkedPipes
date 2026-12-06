"""Propose Wikidata items for the formats in data/format_suggestions.csv that have no IRI yet. Needs the network (run it on your own machine).

For every format label without an IRI the script asks the Wikidata search for items and prints the first candidates with their description and
media type (P1163). Pick the right one by hand and write its IRI (http://www.wikidata.org/entity/Q...) into the column 'format'.
Usage:  python py/lookup_format_iris.py"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "data" / "format_suggestions.csv"
UA = {"User-Agent": "linkedpipes-lookup/0.1 (https://github.com/Research-Squirrel-Engineers/LinkedPipes)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def main():
    with SRC.open(encoding="utf8", newline="") as fh:
        labels = sorted({r["label"] for r in csv.DictReader(fh) if not r["format"]})
    for label in labels:
        s = get("https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&language=en&type=item&limit=5&search=" + urllib.parse.quote(label + " file format"))
        print("==", label)
        for hit in s.get("search", []):
            q = hit["id"]
            claims = get(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json")["entities"][q]["claims"]
            mt = [c["mainsnak"]["datavalue"]["value"] for c in claims.get("P1163", []) if "datavalue" in c["mainsnak"]]
            print(f"   {q} | {hit.get('label')} | {hit.get('description', '')} | media type: {', '.join(mt)}")


if __name__ == "__main__":
    main()
