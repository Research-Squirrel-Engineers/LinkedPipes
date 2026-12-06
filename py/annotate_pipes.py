"""Give the data stores of the pipes their file formats where the label of the store names them ("Counts and dates (CSV)", "Ogham TTL").

For every pipe in docs/pipes_txt/ without a <id>.formats.csv the script matches the store labels against data/formats.csv. A format counts when the
vocabulary has an IRI for it; formats without an IRI are listed, so you know what to look up (py/lookup_format_iris.py) and put into data/formats.csv.
A pipe whose file exists is left alone (the file is kept by hand); --force replaces it.

Usage:  python py/annotate_pipes.py [--force] [PIPE_ID ...]"""
from __future__ import annotations

import csv
import re
import sys

import lp_pipes as L
import suggest_formats as S

FORMATS_DIR = L.ROOT / "docs" / "pipes_txt"


def store_formats(p: L.Pipe, vocab: dict) -> tuple[list[tuple[str, str]], dict[str, set[str]]]:
    """(store, IRI) pairs, and the formats without an IRI per label."""
    found, missing = [], {}
    for nid in p.order:
        node = p.nodes[nid]
        if node.kind != "store" or node.state == "undefined":      # a node that is only named in the flow has no label of its own, only its id
            continue
        for label, (rx, iri) in vocab.items():
            if re.search(rx, node.label):
                if iri:
                    found.append((nid, iri))
                else:
                    missing.setdefault(label, set()).add(nid)
    return found, missing


def main(argv: list[str]) -> int:
    force = "--force" in argv
    ids = [a for a in argv if not a.startswith("--")] or sorted(f.stem for f in FORMATS_DIR.glob("*.txt"))
    vocab = S.vocabulary()
    todo = {}
    for pid in ids:
        out = FORMATS_DIR / f"{pid}{L.FORMATS_SUFFIX}"
        if out.exists() and not force:
            print(f"{pid}: has a formats file, left alone"); continue
        p = L.parse(pid, (FORMATS_DIR / f"{pid}.txt").read_text(encoding="utf8"))
        found, missing = store_formats(p, vocab)
        for label, stores in missing.items():
            todo.setdefault(label, set()).update(f"{pid}/{s}" for s in stores)
        if found:
            with out.open("w", encoding="utf8", newline="") as fh:
                w = csv.writer(fh, lineterminator="\n"); w.writerow(["store", "format"]); w.writerows(found)
        print(f"{pid}: {len(found)} format(s) at {len({s for s, _ in found})} of {sum(1 for n in p.nodes.values() if n.kind == 'store')} stores"
              + ("" if found else " (no file written)"))
    if todo:
        print("\nformats that the labels name but data/formats.csv has no IRI for:")
        for label in sorted(todo):
            print(f"  {label}: {', '.join(sorted(todo[label]))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
