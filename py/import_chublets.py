"""Extract the tools of chublets.software from the RDF export of the static copy and write them as registry entries.

Reads  dist/<...>.ttl of https://github.com/n4o-rse/chublets-wikibase-demo   (wikibase-static export, 'chb:' prefix)
Writes linkedpipes-chublets.ttl   (generated; do not edit by hand; linkedpipes.ttl stays the hand-kept registry)

A chublet is an item with 'instance of' (P2) chublet (Q106). Per chublet: name (P119 or label), description,
Wikidata item (P4), source code repository (P125), official website (P120), open-archaeo page (P115) and the page
in the static copy. A chublet whose Wikidata item is already in linkedpipes.ttl is not added a second time: the
existing tool only receives the link to its page in the static copy. The same holds for a chublet without a Wikidata
item whose source code repository is already a link of a hand-kept tool (alligator-ca).

File formats: the readable (P145) and writable (P154) file formats of a chublet become lp:canRead and lp:canWrite of its
tool. A format is identified by its Wikidata item (the twin, P4, of the format item in the static copy); a format without a
twin by its item in the static copy. Every format is written once, as lp:FileFormat with its label.

Usage:  python py/import_chublets.py PATH_TO_EXPORT.ttl      (needs rdflib)"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef, RDF, RDFS, DCTERMS

import lp_pipes as L

ROOT = L.ROOT
SITE = "https://n4o-rse.github.io/chublets-wikibase-demo/"
CHB = Namespace(SITE + "entity/")
CHBT = Namespace(SITE + "prop/direct/")
SCHEMA = Namespace("http://schema.org/")
CHUBLET = CHB.Q106
WD = Namespace("http://www.wikidata.org/entity/")


def tool_id(chb_id: str) -> str:
    n = int(hashlib.sha1(chb_id.encode()).hexdigest(), 16)
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    out = ""
    for _ in range(8):
        n, r = divmod(n, 36)
        out += digits[r]
    return out


def norm(url) -> str:
    return str(url).lower().rstrip("/").removesuffix(".git")


def format_node(src: Graph, fmt: URIRef) -> URIRef:
    """Wikidata item of a format item of the static copy (its twin, P4), else the item itself."""
    twin = next((str(o) for o in src.objects(fmt, CHBT.P4)), None)
    return WD[twin] if twin and twin.startswith("Q") else fmt


def lit(g, s, p, lang="en"):
    vals = [o for o in g.objects(s, p) if isinstance(o, Literal) and o.language == lang]
    return str(vals[0]) if vals else None


def main(path: str) -> None:
    src = Graph(); src.parse(path, format="turtle")
    reg = L.load_registry(ROOT / "linkedpipes.ttl")   # hand-kept registry only
    known = {str(q): t for t in reg.subjects(L.RSET.wikidataid, None) for q in reg.objects(t, L.RSET.wikidataid)}
    by_link = {}                                       # repository of a hand-kept tool -> tool
    for t_, o_ in reg.subject_objects(L.RSET.link):
        by_link.setdefault(norm(o_), t_)
    out = Graph()
    for pre, ns in (("rset", L.RSET), ("tool", L.TOOL), ("rdfs", RDFS), ("dcterms", DCTERMS), ("lp", L.LP), ("wd", WD)):
        out.bind(pre, ns)
    stats = {"new": 0, "merged": 0, "formats": 0}
    formats = {}

    def add_formats(tool, item):
        for pred, prop in ((L.LP.canRead, CHBT.P145), (L.LP.canWrite, CHBT.P154)):
            for fmt in sorted(src.objects(item, prop), key=str):
                node = format_node(src, fmt)
                out.add((tool, pred, node)); stats["formats"] += 1
                formats[node] = fmt

    for it in sorted(src.subjects(CHBT.P2, CHUBLET), key=str):
        cid = str(it).split("/")[-1]
        page = URIRef(f"{SITE}{cid}.html")
        label = lit(src, it, RDFS.label) or lit(src, it, RDFS.label, "de") or cid
        name = lit(src, it, CHBT.P119) or next((str(o) for o in src.objects(it, CHBT.P119)), None) or label
        qid = next((str(o) for o in src.objects(it, CHBT.P4)), None)
        repos = [o for o in src.objects(it, CHBT.P125) if isinstance(o, URIRef)]
        existing = known.get(qid) if qid else None
        if existing is None and not qid:                   # no Wikidata item: a hand-kept tool with the same repository
            existing = next((by_link[norm(o)] for o in repos if norm(o) in by_link), None)
        if existing is not None:
            t = existing; stats["merged"] += 1
            out.add((t, L.RSET.link, page)); out.add((t, RDFS.seeAlso, it))
            add_formats(t, it)
            continue
        t = L.TOOL[tool_id(cid)]; stats["new"] += 1
        out.add((t, RDF.type, L.RSET.Tool))
        out.add((t, L.RSET.name, Literal(name))); out.add((t, RDFS.label, Literal(name)))
        d = lit(src, it, SCHEMA.description)
        if d:
            out.add((t, L.RSET.description, Literal(d)))
        if qid:
            out.add((t, L.RSET.wikidataid, Literal(qid)))
        for p in (CHBT.P125, CHBT.P120, CHBT.P115):
            for o in src.objects(it, p):
                if isinstance(o, URIRef):
                    out.add((t, L.RSET.link, o))
        out.add((t, L.RSET.link, page)); out.add((t, RDFS.seeAlso, it))
        out.add((t, DCTERMS.source, page))     # marks generated entries: pipes match them by Wikidata id only
        add_formats(t, it)
    for node, fmt in sorted(formats.items(), key=lambda kv: str(kv[0])):
        out.add((node, RDF.type, L.LP.FileFormat))
        lab = lit(src, fmt, RDFS.label)
        if lab:
            out.add((node, RDFS.label, Literal(lab, lang="en")))
        if node != fmt:
            out.add((node, RDFS.seeAlso, fmt))
    text = ("# Tools of chublets.software as registry entries. Generated by py/import_chublets.py from the RDF export of\n"
            f"# {SITE}; do not edit by hand. Licence: CC0 1.0.\n\n") + out.serialize(format="turtle")
    (ROOT / "linkedpipes-chublets.ttl").write_text(text, encoding="utf8")
    print(f"{stats['new']} new tools, {stats['merged']} existing tools linked, {stats['formats']} format statements, {len(formats)} formats, {len(out)} triples")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
