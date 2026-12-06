"""Linked Pipes: read a pipe from flowchart.js text and model it as RDF (Linked Pipes Ontology = DFD + PROV-O).

A pipe gets the URI  https://w3id.org/linkedpipes/pipe/<id>  and every node  <pipe URI>/<node id>.
  subroutine nodes  -> dfd:DataStore (lp:CSVDataStore if the label says CSV)
  inputoutput nodes -> lp:Script (a step); dfd:fromEntity = what goes in, dfd:toEntity = what comes out
  tools             -> lp:usesTool to the registry (linkedpipes.ttl) and owl:sameAs to Wikidata
File formats: docs/pipes_txt/<id>.formats.csv (columns store, format) gives the data stores of a pipe their file formats (dct:format,
a Wikidata IRI or an item of the chublets static copy). The flowchart text stays as it is.
Usage as a module (see build_pipes.py); needs rdflib."""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef, RDF, RDFS, OWL, XSD, DCTERMS

ROOT = Path(__file__).resolve().parent.parent
LP = Namespace("http://linkedpipes.xyz/ontology/")
DFD = Namespace("https://w3id.org/dfd/1.0.0/")
PROV = Namespace("http://www.w3.org/ns/prov#")
PIPE = Namespace("https://w3id.org/linkedpipes/pipe/")
TOOL = Namespace("https://w3id.org/linkedpipes/tool/")
RSET = Namespace("http://rsetools.squirrel.link#")
WD = Namespace("http://www.wikidata.org/entity/")
FOAF = Namespace("http://xmlns.com/foaf/0.1/")
DCAT = Namespace("http://www.w3.org/ns/dcat#")
CRM = Namespace("http://www.cidoc-crm.org/cidoc-crm/")
CRMDIG = Namespace("http://www.ics.forth.gr/isl/CRMdig/")
SITE = "https://linkedpipes.xyz/"
FORMATS_SUFFIX = ".formats.csv"
RUNS_SUFFIX = ".runs.csv"

# id -> (label, description); ids are the file names in docs/pipes_txt
PIPES = {
    "alligator": ("Alligator pipe", "Counts and dates to a chronology: correspondence analysis, Allen interval algebra and reasoning over vague relations (Alligator Research Framework, 2026)."),
    "alligator_legacy": ("Alligator pipe (legacy)", "The first Alligator pipe: Java web app, data of versions 1 and 2, Neo4j import and graph screenshot."),
    "AAA": ("AAA pipe", "Alligator and the Academic Meta Tool: from statistical data to an RDF chronology."),
    "julesverne": ("Jules Verne example", "Annotating a text in Recogito, exporting GeoJSON and enriching a QGIS layer through SPARQL."),
    "ogham_recogito_qgis": ("Ogham Recogito to QGIS", "The Jules Verne workflow applied to the Ogham inscriptions of the CIIC."),
    "oghamciic": ("Ogham CIIC", "From the printed CIIC book through CSV and PostGIS to analyses in R."),
    "oghamcisp": ("Ogham CISP", "From the CISP MS Access database through PostGIS to Turtle, an RDF4J endpoint and QGIS."),
    "samianresearch": ("Samian Research", "From the Samian Research database through views and Python to Linked Open Data."),
}


def read_meta(text: str) -> tuple[str, str]:
    """Title and description from comment lines at the top of a pipe text:  # title: ...   # description: ..."""
    title = desc = ""
    for raw in text.splitlines():
        m = re.match(r"^#\s*(title|description)\s*:\s*(.*)$", raw.strip(), re.I)
        if m:
            if m.group(1).lower() == "title":
                title = m.group(2).strip()
            else:
                desc = m.group(2).strip()
    return title, desc


def discover() -> None:
    """Pipes that are in docs/pipes_txt but not in PIPES (for example from the playground) join with their title comment, else their file name."""
    for f in sorted((ROOT / "docs" / "pipes_txt").glob("*.txt")):
        if f.stem not in PIPES:
            title, desc = read_meta(f.read_text(encoding="utf8"))
            PIPES[f.stem] = (title or f.stem, desc)


@dataclass
class Node:
    id: str
    kind: str          # store | script
    label: str
    state: str = ""
    url: str = ""


@dataclass
class Pipe:
    id: str
    nodes: dict[str, Node] = field(default_factory=dict)
    order: list[str] = field(default_factory=list)   # first appearance in the flow lines
    edges: list[tuple[str, str]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def parse(pipe_id: str, text: str) -> Pipe:
    p = Pipe(pipe_id)
    flows = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^(\w+)=>(\w+):?\s*(.*)$", line)
        if m:
            nid, typ, rest = m.groups()
            label, _, tail = rest.partition("|")
            if not tail and ":>" in label:            # "label:>url" without a state
                label, _, url0 = label.partition(":>")
                tail = ":>" + url0
            state, _, url = tail.partition(":>")
            url = url.replace("[blank]", "").strip().lstrip(":")
            kind = "store" if typ == "subroutine" else "script"
            p.nodes[nid] = Node(nid, kind, label.strip(), state.strip().replace("[blank]", ""), url)
        elif "->" in line:
            flows.append(line)
    for line in flows:
        toks = []
        for t in line.split("->"):
            m = re.match(r"^(\w+)(?:\((\w+)\))?$", t.strip())
            if m:
                toks.append(m.group(1))
        for t in toks:
            if t not in p.nodes:   # lenient: keep the pipe, mark the gap
                p.nodes[t] = Node(t, "store", t, "undefined")
                p.warnings.append(f"node '{t}' is used in the flow but not defined; treated as a data store")
            if t not in p.order:
                p.order.append(t)
        p.edges += list(zip(toks, toks[1:]))
    for nid in p.nodes:
        if nid not in p.order:
            p.order.append(nid)
    return p


discover()


def load_formats(pipe_id: str) -> list[tuple[str, str]]:
    """(store id, format IRI) pairs from docs/pipes_txt/<id>.formats.csv, if there is such a file."""
    f = ROOT / "docs" / "pipes_txt" / f"{pipe_id}{FORMATS_SUFFIX}"
    if not f.exists():
        return []
    with f.open(encoding="utf8", newline="") as fh:
        return [(r["store"].strip(), r["format"].strip()) for r in csv.DictReader(fh) if r.get("store") and r.get("format")]


def load_runs(pipe_id: str) -> list[dict]:
    """Recorded runs from docs/pipes_txt/<id>.runs.csv (columns: step, started, ended, software; the last two optional), if there is such a file.
    Only runs that really happened belong in it: the file is evidence, not a plan."""
    f = ROOT / "docs" / "pipes_txt" / f"{pipe_id}{RUNS_SUFFIX}"
    if not f.exists():
        return []
    with f.open(encoding="utf8", newline="") as fh:
        return [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh) if (r.get("step") or "").strip()]


def load_registry(path: Path | None = None) -> Graph:
    """linkedpipes.ttl (hand-kept) plus linkedpipes-chublets.ttl (generated by import_chublets.py), if present."""
    g = Graph()
    g.parse(path or ROOT / "linkedpipes.ttl", format="turtle")
    if path is None:
        for name in ("linkedpipes-chublets.ttl", "linkedpipes-formats.ttl"):      # generated: tools of the chublets, confirmed tool formats
            gen = ROOT / name
            if gen.exists():
                g.parse(gen, format="turtle")
    return g


def match_tools(node: Node, reg: Graph) -> list[URIRef]:
    """Registry tools for a tool node: by registry id (tool:ID), by Wikidata id in label/url, or by registry name as a whole word."""
    found = []
    qids = set(re.findall(r"Q\d+", node.label + " " + node.url))
    ids = set(re.findall(r"(?<![\w])tool:([0-9A-Z]{8})\b|linkedpipes/tool/([0-9A-Z]{8})\b", node.label + " " + node.url))
    ids = {a or b for a, b in ids}                       # a registry tool named by its own id, e.g. "alligator-ca (tool:K3M9QX7A)"
    text = node.label.lower()
    for tool in reg.subjects(RDF.type, RSET.Tool):
        qid = next((str(o) for o in reg.objects(tool, RSET.wikidataid)), None)
        name = str(next(reg.objects(tool, RSET.name), "")).lower()
        generated = (tool, DCTERMS.source, None) in reg      # imported chublets: match by Wikidata id only
        if str(tool).rsplit("/", 1)[-1] in ids or (qid and qid in qids) or (not generated and len(name) >= 5 and re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", text)):
            found.append(tool)
    return sorted(found, key=str)


def to_graph(p: Pipe, reg: Graph | None = None, runs: list[dict] | None = None) -> Graph:
    reg = reg if reg is not None else load_registry()
    runs = load_runs(p.id) if runs is None else runs
    g = Graph()
    for pre, ns in (("lp", LP), ("dfd", DFD), ("prov", PROV), ("pipe", PIPE), ("tool", TOOL), ("wd", WD), ("owl", OWL), ("rdfs", RDFS), ("foaf", FOAF), ("dct", DCTERMS), ("dcat", DCAT), ("crm", CRM), ("crmdig", CRMDIG)):
        g.bind(pre, ns)
    uri = PIPE[p.id]
    label, desc = PIPES.get(p.id, (p.id, ""))
    g.add((uri, RDF.type, LP.LinkedPipe)); g.add((uri, RDFS.label, Literal(label, lang="en")))
    for top in (PROV.Plan, DCAT.Dataset, CRMDIG.D1_Digital_Object, CRM.E29_Design_or_Procedure):       # the top anchors, stated so that consumers need no reasoner
        g.add((uri, RDF.type, top))
    g.add((uri, DCTERMS.title, Literal(label, lang="en"))); g.add((uri, DCTERMS.identifier, Literal(p.id)))
    g.add((uri, DCTERMS.description, Literal(desc or f"Linked Pipe {label}.", lang="en")))
    if desc:
        g.add((uri, RDFS.comment, Literal(desc, lang="en")))
    g.add((uri, FOAF.page, URIRef(f"{SITE}pipe/{p.id}.html")))
    n = lambda nid: URIRef(f"{uri}/{nid}")
    idx = 0
    for nid in p.order:
        node = p.nodes[nid]; u = n(nid)
        g.add((u, RDFS.label, Literal(node.label, lang="en")))
        qs = re.findall(r"Q\d+", node.url + " " + node.label)
        for q in dict.fromkeys(qs):
            g.add((u, OWL.sameAs, WD[q]))
        if node.url and not re.search(r"wikidata\.org", node.url):
            g.add((u, RDFS.seeAlso, URIRef(node.url)))
        if node.kind == "store":
            g.add((u, RDF.type, DFD.DataStore))
            for top in (PROV.Entity, DCAT.Dataset, CRMDIG.D1_Digital_Object):
                g.add((u, RDF.type, top))
            g.add((u, DCTERMS.title, Literal(node.label, lang="en")))
            if re.search(r"csv", node.label, re.I) and "," not in node.label:   # a single format
                g.add((u, RDF.type, LP.CSVDataStore))
        else:
            g.add((u, RDF.type, LP.Script)); g.add((u, RDF.type, PROV.Agent)); g.add((u, RDF.type, CRM.E29_Design_or_Procedure)); g.add((u, LP.partOf, uri)); g.add((uri, LP.members, u))
            g.add((u, LP.pipeindex, Literal(idx, datatype=XSD.int))); idx += 1
            if node.state == "cond" or "condition" in node.state:
                g.add((u, RDFS.comment, Literal("Decision point of the pipe.", lang="en")))
            for t in match_tools(node, reg):
                g.add((u, LP.usesTool, t))
    for store, fmt in load_formats(p.id):
        if store not in p.nodes or p.nodes[store].kind != "store":
            p.warnings.append(f"file format of '{store}' is given in {p.id}{FORMATS_SUFFIX}, but '{store}' is not a data store of the pipe")
            continue
        g.add((n(store), DCTERMS.format, URIRef(fmt)))
        g.add((URIRef(fmt), RDF.type, LP.FileFormat)); g.add((URIRef(fmt), RDF.type, CRM.E55_Type))
    ins, outs = {}, {}
    for a, b in p.edges:
        ka, kb = p.nodes[a].kind, p.nodes[b].kind
        if ka == "store" and kb == "script":
            g.add((n(b), DFD.fromEntity, n(a)))
        elif ka == "script" and kb == "store":
            g.add((n(a), DFD.toEntity, n(b)))
        elif ka == "store" and kb == "store":
            g.add((n(b), PROV.wasDerivedFrom, n(a)))
        else:
            g.add((n(a), LP.next, n(b)))
    for s, _, st in list(g.triples((None, DFD.toEntity, None))):
        for src in g.objects(s, DFD.fromEntity):
            g.add((st, PROV.wasDerivedFrom, src))
        g.add((st, PROV.wasAttributedTo, s))
    produced = {o for _, _, o in g.triples((None, DFD.toEntity, None))} | {s for s, _, _ in g.triples((None, PROV.wasDerivedFrom, None))}
    consumed = {o for _, _, o in g.triples((None, DFD.fromEntity, None))} | {o for _, _, o in g.triples((None, PROV.wasDerivedFrom, None))}
    for nid in p.order:
        if p.nodes[nid].kind != "store":
            continue
        u = n(nid)
        if u not in produced:
            g.add((uri, LP.hasInput, u))
        if u not in consumed:
            g.add((uri, LP.hasOutput, u))
    add_runs(g, p, runs)
    return g


def add_runs(g: Graph, p: Pipe, runs: list[dict]) -> None:
    """A recorded run of a step is a prov:Activity and a crmdig:D10 Software Execution: it followed the step as its technique (crm:P33), used what goes into
    the step (prov:used, crmdig:L10) and made what comes out (prov:generated, crmdig:L11); where a software is named, crmdig:L23 and prov:wasAssociatedWith."""
    uri = PIPE[p.id]
    for k, r in enumerate(runs, 1):
        step = r.get("step", "")
        if step not in p.nodes or p.nodes[step].kind == "store":
            p.warnings.append(f"run {k} of {p.id}{RUNS_SUFFIX} names '{step}', which is not a step of the pipe")
            continue
        s, run = URIRef(f"{uri}/{step}"), URIRef(f"{uri}/run/{k}")
        for t in (LP.Run, PROV.Activity, CRMDIG.D10_Software_Execution):
            g.add((run, RDF.type, t))
        g.add((run, RDFS.label, Literal(f"Run {k} of {p.nodes[step].label}", lang="en")))
        g.add((run, DCTERMS.isPartOf, uri)); g.add((run, CRM.P33_used_specific_technique, s))
        for src in g.objects(s, DFD.fromEntity):
            g.add((run, PROV.used, src)); g.add((run, CRMDIG.L10_had_input, src))
        for dst in g.objects(s, DFD.toEntity):
            g.add((run, PROV.generated, dst)); g.add((run, CRMDIG.L11_had_output, dst))
        if r.get("started"):
            g.add((run, PROV.startedAtTime, Literal(r["started"], datatype=XSD.dateTime)))
        if r.get("ended"):
            g.add((run, PROV.endedAtTime, Literal(r["ended"], datatype=XSD.dateTime)))
        if r.get("software"):
            sw = URIRef(r["software"]); g.add((run, CRMDIG.L23_used_software_or_firmware, sw)); g.add((run, PROV.wasAssociatedWith, sw))


def catalogue(ids: list[str]) -> Graph:
    """The catalogue of all pipes: one dcat:Catalog (lp:PipeCatalogue) that lists the pipes with dcat:resource."""
    g = Graph()
    for pre, ns in (("lp", LP), ("prov", PROV), ("pipe", PIPE), ("dct", DCTERMS), ("dcat", DCAT), ("foaf", FOAF)):
        g.bind(pre, ns)
    c = URIRef("https://w3id.org/linkedpipes/")
    for t in (LP.PipeCatalogue, DCAT.Catalog, PROV.Collection):
        g.add((c, RDF.type, t))
    g.add((c, DCTERMS.title, Literal("Linked Pipes", lang="en")))
    g.add((c, DCTERMS.description, Literal("Research workflows as Linked Data: pipes of tools and data stores, with the file formats that connect them.", lang="en")))
    g.add((c, FOAF.homepage, URIRef(SITE)))
    g.add((c, DCTERMS.license, URIRef("https://creativecommons.org/publicdomain/zero/1.0/")))
    for i in ids:
        g.add((c, DCAT.dataset, PIPE[i])); g.add((c, DCAT.resource, PIPE[i])); g.add((c, PROV.hadMember, PIPE[i]))
    return g


def roles(p: Pipe, g: Graph) -> dict[str, str]:
    uri = PIPE[p.id]
    r = {}
    for nid, node in p.nodes.items():
        if node.kind == "store":
            u = URIRef(f"{uri}/{nid}")
            r[nid] = "input" if (uri, LP.hasInput, u) in g else "output" if (uri, LP.hasOutput, u) in g else "intermediate"
    return r
