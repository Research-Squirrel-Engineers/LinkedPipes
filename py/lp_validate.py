"""Check the Linked Pipes data against ontology/shapes.ttl (SHACL): the pipes of docs/rdf/all.ttl and the registries.

Usage:  python py/lp_validate.py              exit code 1 if a shape is violated (warnings are shown, but do not fail)   (needs pyshacl)
        python py/lp_validate.py --self-test  data with known faults must be reported (exit code 0 when they are)"""
from __future__ import annotations

import sys

from rdflib import Graph

import lp_pipes as L


def data_graph() -> Graph:
    g = Graph()
    g.parse(L.ROOT / "docs" / "rdf" / "all.ttl", format="turtle")
    g += L.load_registry()
    g.parse(L.ROOT / "ontology" / "dfd_lp_ext.ttl", format="turtle")
    return g


def run(g: Graph):
    from pyshacl import validate
    shapes = Graph().parse(L.ROOT / "ontology" / "shapes.ttl", format="turtle")
    return validate(g, shacl_graph=shapes, inference="none", allow_warnings=True)


def self_test() -> int:
    from rdflib import RDF, Literal, URIRef
    g = data_graph()
    tool = next(g.subjects(L.LP.canRead, None))
    g.add((tool, L.LP.canRead, URIRef("http://example.org/not-typed")))          # a format that is not an lp:FileFormat
    g.add((URIRef("http://example.org/x"), L.LP.canWrite, next(g.objects(tool, L.LP.canRead))))   # something that is no tool writes a format
    step = next(g.subjects(RDF.type, L.LP.Script))
    g.add((step, L.LP.usesTool, URIRef("http://example.org/no-tool")))           # a step uses something that is no tool
    ok, _, text = run(g)
    found = text.count("Constraint Violation")
    print(f"known faults reported: {found} violation(s)")
    return 0 if not ok and found >= 3 else 1


def main() -> int:
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    ok, _, text = run(data_graph())
    print("SHACL: " + ("conforms" if ok else "violations") + "\n" + (text if not ok or "Warning" in text else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
