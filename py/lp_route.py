"""From-to search: which chains of registry tools lead from one file format to another?

A tool can take a format ``a`` to a format ``b`` when it can read (lp:canRead) ``a`` and write (lp:canWrite) ``b``. A route is a chain of such
tools; the search is breadth-first, so the shortest routes come first. The same algorithm runs in the browser (docs/lpcheck.js).

Usage:  python py/lp_route.py                    list the file formats that tools know
        python py/lp_route.py FROM TO [--max 4]  routes from FROM to TO; a format is given by its name (case does not matter), Wikidata id or IRI"""
from __future__ import annotations

import sys
from collections import deque

from rdflib import Graph, RDF, RDFS

import lp_pipes as L


def tool_formats(reg: Graph) -> dict[str, dict]:
    """tool IRI -> {name, reads, writes}; only tools that know at least one format."""
    out = {}
    for t in set(reg.subjects(L.LP.canRead, None)) | set(reg.subjects(L.LP.canWrite, None)):
        out[str(t)] = {"name": str(next(reg.objects(t, L.RSET.name), t)),
                       "reads": sorted(str(o) for o in reg.objects(t, L.LP.canRead)),
                       "writes": sorted(str(o) for o in reg.objects(t, L.LP.canWrite))}
    return out


def format_labels(reg: Graph) -> dict[str, str]:
    return {str(f): str(next(reg.objects(f, RDFS.label), str(f).rsplit("/", 1)[-1])) for f in set(reg.subjects(RDF.type, L.LP.FileFormat))}


def routes(tools: dict[str, dict], src: set[str], dst: set[str], max_steps: int = 4, limit: int = 20) -> list[list[tuple[str, str, str]]]:
    """Chains [(tool, format in, format out), ...] from any format in src to any format in dst, shortest first, no format twice on a route."""
    found, queue = [], deque((f, [f], []) for f in sorted(src))
    while queue and len(found) < limit:
        fmt, seen, chain = queue.popleft()
        if chain and fmt in dst:
            found.append(chain); continue
        if len(chain) >= max_steps:
            continue
        for tid in sorted(tools):
            t = tools[tid]
            if fmt in t["reads"]:
                for out in t["writes"]:
                    if out not in seen:
                        queue.append((out, seen + [out], chain + [(tid, fmt, out)]))
    return found


ALIASES = {"csv": "comma-separated values", "ttl": "turtle", "tei": "tei/xml", "agt": "alligator file", "cypher": "cypher query language"}


def lookup(labels: dict[str, str], key: str) -> set[str]:
    k = key.strip().lower()
    k = ALIASES.get(k, k)
    return {iri for iri, lab in labels.items() if k in (lab.lower(), iri.lower(), iri.rsplit("/", 1)[-1].lower())}


def main(argv: list[str]) -> int:
    reg = L.load_registry()
    tools, labels = tool_formats(reg), format_labels(reg)
    if len(argv) < 2:
        used = sorted({f for t in tools.values() for f in t["reads"] + t["writes"]}, key=lambda f: labels.get(f, f).lower())
        print(f"{len(tools)} tools know at least one file format; formats: " + ", ".join(labels.get(f, f) for f in used))
        return 0
    max_steps = int(argv[argv.index("--max") + 1]) if "--max" in argv else 4
    src, dst = lookup(labels, argv[0]), lookup(labels, argv[1])
    if not src or not dst:
        print("unknown format: " + (argv[0] if not src else argv[1])); return 2
    rs = routes(tools, src, dst, max_steps)
    if not rs:
        print(f"no route from {argv[0]} to {argv[1]} in {max_steps} steps"); return 1
    for i, chain in enumerate(rs, 1):
        print(f"{i}. " + " -> ".join(f"{labels.get(a, a)} [{tools[t]['name']}] {labels.get(b, b)}" for t, a, b in chain))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
