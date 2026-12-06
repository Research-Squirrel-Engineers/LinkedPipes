"""Build docs/ontology.html from docs/ontologydraft.ttl (TBox), ontology/dfd_lp_ext.ttl (header) and docs/rdf/alligator.ttl (example).
Usage: python py/build_ontology_page.py   (needs rdflib)"""
from __future__ import annotations
import html
from pathlib import Path

import lp_menu as M
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parent.parent
LP = "http://linkedpipes.xyz/ontology/"
NS = {LP: "lp:", "https://w3id.org/dfd/1.0.0/": "dfd:", "http://www.w3.org/ns/prov#": "prov:",
      "http://www.w3.org/2001/XMLSchema#": "xsd:", "http://www.w3.org/2000/01/rdf-schema#": "rdfs:",
      "http://www.w3.org/2002/07/owl#": "owl:", "http://www.wikidata.org/entity/": "wd:",
      "https://w3id.org/linkedpipes/tool/": "tool:"}


def short(u) -> str:
    u = str(u)
    for base, pre in NS.items():
        if u.startswith(base):
            return pre + u[len(base):]
    return u


def link(u) -> str:
    u = str(u)
    return f'<a href="{html.escape(u)}">{html.escape(short(u))}</a>' if u.startswith("http") else html.escape(u)


def rows(g, kind, cols):
    out = []
    for s in sorted(set(g.subjects(RDF.type, kind)), key=str):
        if not str(s).startswith(LP) and kind in (OWL.Class,) and False:
            continue
        out.append("<tr>" + "".join(f"<td>{c(s)}</td>" for c in cols) + "</tr>")
    return "\n".join(out)


def main():
    tbox = Graph(); tbox.parse(ROOT / "ontology/dfd_lp_ext.ttl", format="turtle")
    head = Graph(); head.parse(ROOT / "ontology/dfd_lp_ext.ttl", format="turtle")
    ex = Graph(); ex.parse(ROOT / "docs/rdf/alligator.ttl", format="turtle")
    parents = lambda s: ", ".join(link(o) for o in tbox.objects(s, RDFS.subClassOf)) or "&ndash;"
    dom = lambda s: ", ".join(link(o) for o in tbox.objects(s, RDFS.domain)) or "&ndash;"
    rng = lambda s: ", ".join(link(o) for o in tbox.objects(s, RDFS.range)) or "&ndash;"
    classes = rows(tbox, OWL.Class, [link, parents])
    oprops = rows(tbox, OWL.ObjectProperty, [link, dom, rng])
    dprops = rows(tbox, OWL.DatatypeProperty, [link, dom, rng])
    label = next(head.objects(URIRef(LP), RDFS.label), "Linked Pipes Ontology")
    steps = []
    for s in sorted(ex.subjects(RDF.type, URIRef(LP + "Script")), key=lambda x: int(next(ex.objects(x, URIRef(LP + "pipeindex"))))):
        f = next(ex.objects(s, URIRef("https://w3id.org/dfd/1.0.0/fromEntity")))
        t = next(ex.objects(s, URIRef("https://w3id.org/dfd/1.0.0/toEntity")))
        lab = lambda x: html.escape(str(next(ex.objects(x, RDFS.label), short(x))))
        wd = ", ".join(link(o) for o in ex.objects(s, OWL.sameAs)) or "&ndash;"
        steps.append(f"<tr><td>{next(ex.objects(s, URIRef(LP + 'pipeindex')))}</td><td>{lab(s)}</td><td>{lab(f)}</td><td>{lab(t)}</td><td>{wd}</td></tr>")
    ttl = html.escape((ROOT / "docs/rdf/alligator.ttl").read_text(encoding="utf8"))
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(str(label))}</title>
<link rel="stylesheet" href="style.css">
<link href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet"></head>
<body>
{M.menu('', 'ontology')}
<header><h1>{html.escape(str(label))}</h1>
<p class="sub">namespace <code>{LP}</code></p></header>
<div class="card"><h3 style="margin-top:0">Top anchors</h3><p>The ontology is anchored in three models, by subclass axioms and without importing them:
<b>DCAT / DCAT-AP</b> (the catalogue of pipes, the pipes and the stores as <code>dcat:Dataset</code>, the catalogue lists the pipes with <code>dcat:dataset</code>; the stores as <code>dcat:Dataset</code>, formats as <code>dct:MediaTypeOrExtent</code>),
<b>PROV-O</b> (a pipe is a <code>prov:Plan</code>, a step a <code>prov:Agent</code>, a store a <code>prov:Entity</code>, a tool a <code>prov:SoftwareAgent</code>) and
<b>CIDOC CRM / CRMdig</b> (a pipe is a <code>crmdig:D1 Digital Object</code> and, like its steps, a <code>crm:E29 Design or Procedure</code>, a store a <code>crmdig:D1 Digital Object</code>, a tool <code>crmdig:D14 Software</code>, a file format <code>crm:E55 Type</code>; a recorded run of a step is an <code>lp:Run</code>, which is a <code>prov:Activity</code> and a <code>crmdig:D10 Software Execution</code>).
The table is in the header of the ontology file.</p></div>
<div class="card"><p>The Linked Pipes Ontology extends the Data Flow Diagram ontology (<a href="https://w3id.org/dfd/1.0.0">DFD</a>) and builds on PROV-O.
A <span class="cls">lp:LinkedPipe</span> is a workflow whose steps (<span class="cls">lp:Script</span>, a <span class="prov">prov:Agent</span>) read from and write to data stores
(<span class="cls">dfd:DataStore</span>, a <span class="prov">prov:Entity</span>). Tools are linked to the registry and, where possible, to Wikidata.
Ontology files: <a href="ontology/dfd_lp_ext.ttl">dfd_lp_ext.ttl</a> (header), the first version <a href="ontologydraft.ttl">ontologydraft.ttl</a>.</p></div>
<h2>Classes</h2><table><tr><th>Class</th><th>Subclass of</th></tr>
{classes}</table>
<h2>Object properties</h2><table><tr><th>Property</th><th>Domain</th><th>Range</th></tr>
{oprops}</table>
<h2>Datatype properties</h2><table><tr><th>Property</th><th>Domain</th><th>Range</th></tr>
{dprops}</table>
<h2>Example: the Alligator pipe</h2>
<p>Alligator, the first little minion of chublets.software, as a Linked Pipe (counts and dates to a chronology). Download: <a href="rdf/alligator.ttl">rdf/alligator.ttl</a>; graphic and page in <a href="pipe/alligator.html">the Alligator pipe page</a>.</p>
<table><tr><th>#</th><th>Step</th><th>From</th><th>To</th><th>Wikidata</th></tr>
{chr(10).join(steps)}</table>
<pre class="card" style="overflow-x:auto">{ttl}</pre>
</body></html>
"""
    (ROOT / "docs/ontology.html").write_text(page, encoding="utf8")
    print("wrote docs/ontology.html")


if __name__ == "__main__":
    main()
