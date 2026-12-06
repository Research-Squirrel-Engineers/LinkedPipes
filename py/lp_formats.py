"""Do the file formats of a pipe fit? Checks every step against the data stores it reads and writes.

A step that reads from a data store fits it when the tools of the step (lp:usesTool, all of them together) can read (lp:canRead) at least
one of the formats of the store (dct:format); a step that writes to a store fits it when they can write (lp:canWrite) at least one of them.
Steps without a registry tool are not checked.
Verdicts:  fits  |  does not fit  |  unknown (the store or the tool has no file format yet).

The check is a SPARQL query (EDGES) over the graph of the pipe plus the registry; the second query (READERS) answers which tools can
read what a given tool writes. Both can be run on docs/rdf/all.ttl plus linkedpipes.ttl and linkedpipes-chublets.ttl in any SPARQL engine.

Usage:  python py/lp_formats.py [PIPE_ID ...]     exit code 1 if a step does not fit
        python py/lp_formats.py --self-test       a wrong copy of the pipe must be reported (exit code 0 when it is)"""
from __future__ import annotations

import sys

from rdflib import Graph, URIRef, RDFS

import lp_pipes as L

PREFIXES = """PREFIX lp: <http://linkedpipes.xyz/ontology/>
PREFIX dfd: <https://w3id.org/dfd/1.0.0/>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX rset: <http://rsetools.squirrel.link#>
PREFIX tool: <https://w3id.org/linkedpipes/tool/>
"""

EDGES = PREFIXES + """
SELECT ?step ?direction ?store ?tools ?verdict ?shared
WHERE {
  {
    SELECT ?step ?direction ?store
           (GROUP_CONCAT(DISTINCT ?toolName; separator=", ") AS ?tools)
           (COUNT(DISTINCT ?storeFormat) AS ?nStore) (COUNT(DISTINCT ?toolFormat) AS ?nTool) (COUNT(DISTINCT ?both) AS ?nBoth)
           (GROUP_CONCAT(DISTINCT ?bothLabel; separator=", ") AS ?shared)
    WHERE {
      { ?step dfd:fromEntity ?store . BIND(lp:canRead AS ?cap) BIND("reads" AS ?direction) }
      UNION
      { ?step dfd:toEntity ?store . BIND(lp:canWrite AS ?cap) BIND("writes" AS ?direction) }
      ?step lp:usesTool ?tool .
      OPTIONAL { ?store dct:format ?storeFormat }
      OPTIONAL { ?tool rdfs:label ?tl }
      BIND(COALESCE(STR(?tl), STR(?tool)) AS ?toolName)
      OPTIONAL { ?tool ?cap ?toolFormat }
      OPTIONAL { ?store dct:format ?both . ?tool ?cap ?both . OPTIONAL { ?both rdfs:label ?label } }
      BIND(COALESCE(STR(?label), STR(?both), "") AS ?bothLabel)
    }
    GROUP BY ?step ?direction ?store
  }
  BIND(IF(?nStore = 0 || ?nTool = 0, "unknown", IF(?nBoth > 0, "fits", "does not fit")) AS ?verdict)
}
ORDER BY ?step ?direction ?store
"""

READERS = PREFIXES + """
SELECT DISTINCT ?format ?reader ?name
WHERE {
  ?writer lp:canWrite ?fmt .
  ?reader lp:canRead ?fmt ; rset:name ?name .
  OPTIONAL { ?fmt rdfs:label ?format }
  FILTER (?reader != ?writer)
}
ORDER BY ?format ?name
"""


def graph_for(pipe_id: str, reg: Graph, formats: list[tuple[str, str]] | None = None) -> Graph:
    p = L.parse(pipe_id, (L.ROOT / "docs" / "pipes_txt" / f"{pipe_id}.txt").read_text(encoding="utf8"))
    g = L.to_graph(p, reg)
    if formats is not None:                                   # replace the formats of the stores (self-test)
        for s, o in list(g.subject_objects(L.DCTERMS.format)):
            g.remove((s, L.DCTERMS.format, o))
        for store, fmt in formats:
            g.add((URIRef(f"{L.PIPE[pipe_id]}/{store}"), L.DCTERMS.format, URIRef(fmt)))
    return g + reg


def edges(g: Graph) -> list[dict]:
    rows = []
    for r in g.query(EDGES):
        rows.append({"step": str(r.step), "direction": str(r.direction), "store": str(r.store), "tools": ", ".join(sorted({x for x in str(r.tools or "").split(", ") if x})),
                     "verdict": str(r.verdict), "shared": ", ".join(sorted({x for x in str(r.shared or "").split(", ") if x}))})
    return rows


def readers(g: Graph, writer: URIRef) -> list[dict]:
    q = READERS.replace("?writer lp:canWrite", f"<{writer}> lp:canWrite").replace("FILTER (?reader != ?writer)", f"FILTER (?reader != <{writer}>)")
    return [{"format": str(r.format or ""), "reader": str(r.reader), "name": str(r.name)} for r in g.query(q)]


def has_formats(pipe_id: str) -> bool:
    return bool(L.load_formats(pipe_id))


def report(pipe_id: str, rows: list[dict]) -> bool:
    ok = True
    print(f"{pipe_id}:")
    for r in rows:
        mark = {"fits": "ok  ", "unknown": "?   ", "does not fit": "FAIL"}[r["verdict"]]
        print(f"  {mark} {r['step'].split('/')[-1]} {r['direction']} {r['store'].split('/')[-1]}: {r['verdict']}" + (f" ({r['shared']})" if r["shared"] else ""))
        ok &= r["verdict"] != "does not fit"
    return ok


def main(argv: list[str]) -> int:
    reg = L.load_registry()
    if argv[:1] == ["--self-test"]:
        pid = "alligator"
        good = edges(graph_for(pid, reg))
        wrong = [(s, f) for s, f in L.load_formats(pid) if s != "relations"] + [("relations", str(L.WD["Q8811"]))]   # HTML only: AMT cannot read it
        bad = edges(graph_for(pid, reg, wrong))
        n_good = sum(r["verdict"] == "fits" for r in good); n_fail = [r for r in bad if r["verdict"] == "does not fit"]
        print(f"pipe as it is: {n_good} of {len(good)} steps fit; wrong copy (relations only as HTML): {len(n_fail)} step(s) do not fit")
        for r in n_fail:
            print(f"  {r['step'].split('/')[-1]} {r['direction']} {r['store'].split('/')[-1]}")
        return 0 if n_good == len(good) and n_fail else 1
    ids = argv or [f.name[: -len(L.FORMATS_SUFFIX)] for f in sorted((L.ROOT / "docs" / "pipes_txt").glob("*" + L.FORMATS_SUFFIX))]
    ok = True
    for pid in ids:
        ok &= report(pid, edges(graph_for(pid, reg)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
