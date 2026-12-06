"""Build, for every pipe in docs/pipes_txt/*.txt:
   docs/rdf/<id>.ttl, docs/rdf/<id>.jsonld       the pipe as RDF (Linked Pipes Ontology)
   docs/svg/<id>.svg                              the pipe as a graphic (data = rectangles, tools = parallelograms)
   docs/svg/<id>-rdf.svg                          the RDF model of the pipe (steps, stores, dfd:fromEntity / dfd:toEntity)
   docs/pipe/<id>.html, docs/pipe/index.html      one page per pipe: tools, inputs, outputs, RDF
plus docs/rdf/all.ttl and docs/ontology.html.
Usage: python py/build_pipes.py        (needs rdflib)"""
from __future__ import annotations

import html
import re
import textwrap
from pathlib import Path

from rdflib import Graph, URIRef, RDF, RDFS, OWL, DCTERMS

import lp_formats as F
import lp_menu as M
import lp_pipes as L
import lp_playground as PG

ROOT = L.ROOT
PURPLE, GOLD, TEAL, AMBER, INK, MUTED = "#3B1F4A", "#B8862E", "#0f766e", "#fbbf24", "#2b2b2b", "#6b6478"
FONT = "Fira Sans, Helvetica, Arial, sans-serif"
NW, NH, GAPX, GAPY, PER_ROW = 150, 96, 34, 70, 8


def font_css() -> str:
    """Fira Sans (regular, Latin subset, SIL OFL) as a data URI, so that a graphic looks the same in every viewer and in the PNG."""
    import base64
    data = (ROOT / "docs/fonts/FiraSans-Regular-subset.woff2").read_bytes()
    return "@font-face{font-family:'Fira Sans';font-weight:400;src:url(data:font/woff2;base64," + base64.b64encode(data).decode() + ") format('woff2')}"


def svg_head() -> str:
    return '<style>' + font_css() + '</style><rect width="100%" height="100%" fill="#ffffff"/>'


def jsonld(g: Graph) -> str:
    """JSON-LD in a fixed order (rdflib orders nodes and values by hash, so two runs differ): nodes by @id, keys and values sorted.
    The order of values in a JSON-LD array carries no meaning, so the graph is the same."""
    import json
    data = json.loads(g.serialize(format="json-ld"))
    nodes = data if isinstance(data, list) else data.get("@graph", [])
    for node in nodes:
        for key, val in node.items():
            if isinstance(val, list):
                node[key] = sorted(val, key=lambda v: json.dumps(v, sort_keys=True))
    nodes.sort(key=lambda n: str(n.get("@id", "")))
    return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def lines(label: str, width=17, maxn=4) -> list[str]:
    out = textwrap.wrap(label, width) or [label]
    return out[:maxn - 1] + ([out[maxn - 1][:width - 1] + "…"] if len(out) > maxn else out[maxn - 1:]) if len(out) > maxn else out


def shape(node: L.Node, x, y, described: bool, w=NW, h=NH) -> str:
    if node.kind == "store":
        col = PURPLE
        body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{col}" stroke-width="2.6"/>'
    else:
        col = TEAL if described else GOLD
        s = 20
        body = f'<path d="M{x + s},{y} L{x + w},{y} L{x + w - s},{y + h} L{x},{y + h} z" fill="{"#d6efe9" if described else "#f6ebcf"}" stroke="{col}" stroke-width="2.6" stroke-linejoin="round"/>'
    ls = lines(node.label)
    y0 = y + h / 2 - (len(ls) - 1) * 8 + 4
    txt = "".join(f'<text x="{x + w / 2}" y="{y0 + i * 16}" text-anchor="middle" font-size="13" font-family="{FONT}" fill="{INK}">{esc(t)}</text>' for i, t in enumerate(ls))
    return f'<g>{body}{txt}</g>'


def arrow(x1, y1, x2, y2, col=MUTED) -> str:
    return (f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{col}" stroke-width="2.6" fill="none"/>'
            f'<path d="M{x2},{y2} L{x2 - 11},{y2 - 6} L{x2 - 11},{y2 + 6} z" fill="{col}"/>') if y1 == y2 else \
           (f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{col}" stroke-width="2.6" fill="none"/>')


def described_set(p: L.Pipe, g: Graph) -> set[str]:
    uri = L.PIPE[p.id]
    return {nid for nid in p.nodes if p.nodes[nid].kind == "script" and (URIRef(f"{uri}/{nid}"), OWL.sameAs, None) in g}


def pipe_svg(p: L.Pipe, g: Graph) -> str:
    desc = described_set(p, g)
    pos = {}
    for i, nid in enumerate(p.order):
        r, c = divmod(i, PER_ROW)
        pos[nid] = (30 + c * (NW + GAPX), 20 + r * (NH + GAPY))
    rows = (len(p.order) - 1) // PER_ROW + 1
    W = 60 + min(len(p.order), PER_ROW) * (NW + GAPX) - GAPX
    H = 40 + rows * (NH + GAPY) - GAPY + 40
    out = []
    consecutive = {(a, b) for a, b in zip(p.order, p.order[1:])}
    for a, b in p.edges:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        if ya == yb and xb > xa:
            out.append(arrow(xa + NW + 2, ya + NH / 2, xb - 3, yb + NH / 2))
        elif yb > ya and (a, b) in consecutive:   # row wrap: down, left, down
            my = ya + NH + GAPY / 2
            out.append(f'<path d="M{xa + NW / 2},{ya + NH} L{xa + NW / 2},{my} L{xb + NW / 2},{my} L{xb + NW / 2},{yb - 8}" stroke="{MUTED}" stroke-width="2.6" fill="none"/>'
                       f'<path d="M{xb + NW / 2},{yb - 2} l-6,-11 l12,0 z" fill="{MUTED}"/>')
        else:                                         # other connections: curved, dashed
            out.append(f'<path d="M{xa + NW / 2},{ya + NH} Q{(xa + xb) / 2 + NW / 2},{max(ya, yb) + NH + GAPY * 0.9} {xb + NW / 2},{yb + NH + 2}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="6 5" fill="none"/>')
    for nid in p.order:
        out.append(shape(p.nodes[nid], *pos[nid], nid in desc))
    leg_y = H - 14
    legend = (f'<rect x="30" y="{leg_y - 12}" width="26" height="16" rx="4" fill="#fff" stroke="{PURPLE}" stroke-width="2"/><text x="64" y="{leg_y}" font-size="12.5" font-family="{FONT}" fill="{INK}">data store</text>'
              f'<path d="M154,{leg_y + 4} L188,{leg_y + 4} L182,{leg_y - 12} L148,{leg_y - 12} z" fill="#f6ebcf" stroke="{GOLD}" stroke-width="2"/><text x="196" y="{leg_y}" font-size="12.5" font-family="{FONT}" fill="{INK}">step with a tool</text>'
              f'<path d="M330,{leg_y + 4} L364,{leg_y + 4} L358,{leg_y - 12} L324,{leg_y - 12} z" fill="#d6efe9" stroke="{TEAL}" stroke-width="2"/><text x="372" y="{leg_y}" font-size="12.5" font-family="{FONT}" fill="{INK}">step with a tool linked to Wikidata</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(L.PIPES.get(p.id, (p.id,))[0])}">{svg_head()}{"".join(out)}{legend}</svg>'


def chip(x, y, text) -> str:
    w = 8 + 6.4 * len(text)
    return (f'<rect x="{x - w / 2}" y="{y - 10}" width="{w}" height="20" rx="10" fill="{AMBER}" stroke="#000" stroke-width="1"/>'
            f'<text x="{x}" y="{y + 4}" text-anchor="middle" font-size="11.5" font-family="{FONT}" fill="#000">{esc(text)}</text>')


def rdf_svg(p: L.Pipe, g: Graph) -> str:
    """RDF view: data stores on the top row, steps below; every step has dfd:fromEntity and dfd:toEntity edges with amber chips."""
    uri = L.PIPE[p.id]
    desc = described_set(p, g)
    n = lambda nid: URIRef(f"{uri}/{nid}")
    stores = [x for x in p.order if p.nodes[x].kind == "store"]
    steps = [x for x in p.order if p.nodes[x].kind == "script"]
    colw = NW + 50
    sx = {nid: 30 + i * colw for i, nid in enumerate(stores)}
    ty, by = 30, 30 + NH + 190
    # place each step under the mean of its stores
    stx = {}
    for i, nid in enumerate(steps):
        nb = [sx[s] for s in stores if (n(nid), L.DFD.fromEntity, n(s)) in g or (n(nid), L.DFD.toEntity, n(s)) in g]
        stx[nid] = (sum(nb) / len(nb) if nb else 30 + i * colw)
    # resolve overlaps along x
    prev = -1e9
    for nid in sorted(steps, key=lambda k: stx[k]):
        stx[nid] = max(stx[nid], prev + NW + 12); prev = stx[nid]
    W = int(max(list(sx.values()) + list(stx.values()) + [0]) + NW + 30)
    H = by + NH + 24
    out = []
    for nid in steps:
        for pred, store in ((L.DFD.fromEntity, None), (L.DFD.toEntity, None)):
            for s in stores:
                if (n(nid), pred, n(s)) in g:
                    x1, y1 = stx[nid] + NW / 2, by
                    x2, y2 = sx[s] + NW / 2, ty + NH
                    out.append(f'<path d="M{x1},{y1} L{x2},{y2 + 3}" stroke="{MUTED}" stroke-width="2" fill="none"/>')
                    dx, dy = x2 - x1, (y2 + 3) - y1
                    L_ = (dx * dx + dy * dy) ** .5 or 1
                    ux, uy = dx / L_, dy / L_
                    out.append(f'<path d="M{x2},{y2 + 3} L{x2 - 12 * ux + 6 * uy},{y2 + 3 - 12 * uy - 6 * ux} L{x2 - 12 * ux - 6 * uy},{y2 + 3 - 12 * uy + 6 * ux} z" fill="{MUTED}"/>')
        for pred, name in ((L.DFD.fromEntity, "dfd:fromEntity"), (L.DFD.toEntity, "dfd:toEntity")):
            for s in stores:
                if (n(nid), pred, n(s)) in g:
                    x1, y1, x2, y2 = stx[nid] + NW / 2, by, sx[s] + NW / 2, ty + NH
                    t = 0.55 if pred == L.DFD.fromEntity else 0.45
                    out.append(chip(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, name))
    for nid in stores:
        out.append(shape(p.nodes[nid], sx[nid], ty, False))
    for nid in steps:
        out.append(shape(p.nodes[nid], stx[nid], by, nid in desc))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="RDF model of {esc(p.id)}">{svg_head()}{"".join(out)}</svg>'


def short(u) -> str:
    u = str(u)
    for base, pre in ((str(L.LP), "lp:"), (str(L.DFD), "dfd:"), (str(L.PROV), "prov:"), (str(L.TOOL), "tool:"), (str(L.WD), "wd:"), (str(L.PIPE), "pipe:"), (str(L.RSET), "rset:")):
        if u.startswith(base):
            return pre + u[len(base):]
    return u


def a(u, label=None) -> str:
    return f'<a href="{esc(u)}">{esc(label or short(u))}</a>'


def local(g: Graph, u) -> str:
    return str(next(g.objects(u, RDFS.label), short(u)))


def format_section(p: L.Pipe, g: Graph, reg: Graph) -> str:
    """Do the file formats fit? Result of the SPARQL query in lp_formats.py, run when the page is built."""
    if not F.has_formats(p.id):
        return ""
    full = g + reg
    rows = []
    for r in F.edges(full):
        verdict = {"fits": "fits", "unknown": "unknown", "does not fit": "does not fit"}[r["verdict"]]
        label = lambda u: esc(str(next(full.objects(URIRef(u), RDFS.label), u.split("/")[-1])))
        rows.append(f'<tr class="fmt-{verdict.replace(" ", "-")}"><td>{label(r["step"])}</td><td>{r["direction"]}</td><td>{label(r["store"])}</td><td>{esc(r["tools"])}</td>'
                    f'<td><strong>{verdict}</strong></td><td>{esc(r["shared"]) or "&ndash;"}</td></tr>')
    reads = []
    for t in sorted(set(full.objects(None, L.LP.usesTool)) & set(full.subjects(L.LP.canWrite, None)), key=str):
        for r in F.readers(full, t):
            reads.append(f"<tr><td>{esc(str(next(reg.objects(t, L.RSET.name), short(t))))}</td><td>{esc(r['format'])}</td><td>{a(r['reader'], r['name'])}</td></tr>")
    reads_block = (f'<h3>Which tools can read what a step writes?</h3><table><tr><th>Tool of the pipe</th><th>Format it writes</th><th>Tool that reads it</th></tr>{"".join(reads)}</table>' if reads else "")
    return f"""<h2>Do the file formats fit?</h2>
<p>A step fits a data store when its tools can read (<code>lp:canRead</code>) respectively write (<code>lp:canWrite</code>) at least one of the formats of the store (<code>dct:format</code>). &ldquo;unknown&rdquo; means that the store or the tools have no file format yet; steps without a registry tool are not checked. The formats of the tools come from the chublets (<code>py/import_chublets.py</code>). The result below was computed when the page was built with the query underneath; it can be run on <a href="../rdf/all.ttl">all.ttl</a>, <a href="../linkedpipes.ttl">linkedpipes.ttl</a> and <a href="../linkedpipes-chublets.ttl">linkedpipes-chublets.ttl</a> in any SPARQL engine.</p>
<table><tr><th>Step</th><th>Direction</th><th>Data store</th><th>Tools</th><th>Verdict</th><th>Shared formats</th></tr>{"".join(rows)}</table>
<details><summary>SPARQL query</summary><pre class="card scroll">{esc(F.EDGES.strip())}</pre></details>
{reads_block}
<details><summary>SPARQL query</summary><pre class="card scroll">{esc(F.READERS.strip())}</pre></details>
"""


def downloads(name: str, what: str) -> str:
    """Download links under a graphic: SVG as it is, PNG drawn in the browser (docs/svgdownload.js)."""
    return (f'<p class="sub">Download: <a class="btn" href="../svg/{name}.svg" download="{name}.svg">SVG</a> '
            f'<button class="png" data-svg="../svg/{name}.svg" data-name="{name}.png" title="PNG of {esc(what)}">PNG</button> '
            f'<button class="fs" data-target="#box-{name}">Fullscreen</button></p>')


def page(p: L.Pipe, g: Graph, reg: Graph, ttl: str, others: list[str]) -> str:
    uri = L.PIPE[p.id]
    label, desc = L.PIPES.get(p.id, (p.id, ""))
    n = lambda nid: URIRef(f"{uri}/{nid}")
    role = L.roles(p, g)
    rows = []
    for nid in p.order:
        if p.nodes[nid].kind != "script":
            continue
        u = n(nid)
        idx = next(g.objects(u, L.LP.pipeindex))
        tools = []
        for t in g.objects(u, L.LP.usesTool):
            nm = str(next(reg.objects(t, L.RSET.name), short(t)))
            wd = next(reg.objects(t, OWL.sameAs), None)
            tools.append(a("../tools/index.html#" + str(t).split("/")[-1], nm) + (f" ({a(wd)})" if wd else ""))
        for w in g.objects(u, OWL.sameAs):
            if not any(str(w) in x for x in tools):
                tools.append("Wikidata " + a(w))
        ins = "<br>".join(esc(local(g, s)) for s in g.objects(u, L.DFD.fromEntity)) or "&ndash;"
        outs = "<br>".join(esc(local(g, s)) for s in g.objects(u, L.DFD.toEntity)) or "&ndash;"
        rows.append(f"<tr><td>{idx}</td><td>{esc(local(g, u))}<br><code>{esc(short(u))}</code></td><td>{'<br>'.join(tools) or '&ndash;'}</td><td>{ins}</td><td>{outs}</td></tr>")
    srows = []
    for nid in p.order:
        if p.nodes[nid].kind != "store":
            continue
        u = n(nid)
        made = ", ".join(esc(local(g, s)) for s in g.subjects(L.DFD.toEntity, u)) or "&ndash;"
        used = ", ".join(esc(local(g, s)) for s in g.subjects(L.DFD.fromEntity, u)) or "&ndash;"
        extra = "".join(f" {a(o)}" for o in g.objects(u, RDFS.seeAlso))
        fmts = ", ".join(sorted(esc(str(next(reg.objects(f, RDFS.label), short(f)))) for f in g.objects(u, L.DCTERMS.format))) or "&ndash;"
        srows.append(f'<tr class="{role[nid]}"><td>{esc(local(g, u))}<br><code>{esc(short(u))}</code>{extra}</td><td>{role[nid]}</td><td>{fmts}</td><td>{made}</td><td>{used}</td></tr>')
    ins = ", ".join(esc(local(g, o)) for o in g.objects(uri, L.LP.hasInput))
    outs = ", ".join(esc(local(g, o)) for o in g.objects(uri, L.LP.hasOutput))
    warn = "".join(f"<li>{esc(w)}</li>" for w in p.warnings)
    warnblock = f'<div class="card warn"><strong>Notes on the source text</strong><ul>{warn}</ul></div>' if warn else ""
    nav = " &middot; ".join(f'<a href="{o}.html">{esc(L.PIPES.get(o, (o,))[0])}</a>' for o in others if o != p.id)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(label)} &ndash; Linked Pipes</title>
<link rel="canonical" href="{L.SITE}pipe/{p.id}.html">
<link rel="alternate" type="text/turtle" href="../rdf/{p.id}.ttl">
<link rel="alternate" type="application/ld+json" href="../rdf/{p.id}.jsonld">
<link rel="stylesheet" href="../style.css">
<link href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet"></head>
<body>
{M.menu('../', 'pipes')}
<header><h1>{esc(label)}</h1></header>
<div class="card"><p>{esc(desc)}</p>
<table class="kv"><tr><th>Pipe URI</th><td><code>{esc(uri)}</code></td></tr>
<tr><th>Goes in</th><td>{ins or '&ndash;'}</td></tr><tr><th>Comes out</th><td>{outs or '&ndash;'}</td></tr>
<tr><th>Steps / data stores</th><td>{sum(1 for x in p.nodes.values() if x.kind == 'script')} / {sum(1 for x in p.nodes.values() if x.kind == 'store')}</td></tr>
<tr><th>Download</th><td><a href="../rdf/{p.id}.ttl">Turtle</a> &middot; <a href="../rdf/{p.id}.jsonld">JSON-LD</a> &middot; <a href="../svg/{p.id}.svg">graphic (SVG)</a> &middot; <a href="../svg/{p.id}-rdf.svg">RDF model (SVG)</a> &middot; <a href="../pipes_txt/{p.id}.txt">source text</a></td></tr></table></div>
{warnblock}
<h2>The pipe</h2><div class="card fsbox" id="box-{p.id}"><img src="../svg/{p.id}.svg" alt="Graphic of the pipe {esc(label)}"></div>
{downloads(p.id, p.id)}
<h2>Steps and tools: what goes in, what comes out</h2>
<table><tr><th>#</th><th>Step</th><th>Tool (registry, Wikidata)</th><th>Goes in (dfd:fromEntity)</th><th>Comes out (dfd:toEntity)</th></tr>
{''.join(rows)}</table>
<h2>Data stores</h2>
<table><tr><th>Data store</th><th>Role in the pipe</th><th>File formats (dct:format)</th><th>Written by</th><th>Read by</th></tr>
{''.join(srows)}</table>
{format_section(p, g, reg)}
<h2>The pipe as RDF</h2>
<p>Steps and data stores as they are modelled: every step points with <code>dfd:fromEntity</code> to what goes in and with <code>dfd:toEntity</code> to what comes out.</p>
<div class="card fsbox" id="box-{p.id}-rdf"><img src="../svg/{p.id}-rdf.svg" alt="RDF model of the pipe {esc(label)}"></div>
{downloads(p.id + '-rdf', p.id + ' (RDF model)')}
<pre class="card scroll">{esc(ttl)}</pre>
<p class="sub">Other pipes: {nav}</p>
<script src="../svgdownload.js"></script>
</body></html>
"""


def index_page(ids: list[str], graphs: dict[str, Graph]) -> str:
    rows = "".join(
        f'<tr><td><a href="{i}.html">{esc(L.PIPES.get(i, (i,))[0])}</a></td><td><code>{esc(L.PIPE[i])}</code></td><td>{esc(L.PIPES.get(i, ("", ""))[1])}</td>'
        f'<td><a href="../rdf/{i}.ttl">ttl</a> &middot; <a href="../rdf/{i}.jsonld">jsonld</a> &middot; <a href="../svg/{i}.svg">svg</a></td></tr>' for i in ids)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Linked Pipes: pipes</title>
<link rel="stylesheet" href="../style.css"><link href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet"></head>
<body>{M.menu('../', 'pipes')}<header><h1>Linked Pipes: all pipes</h1></header>
<p>Every pipe has a URI under <code>https://w3id.org/linkedpipes/pipe/</code> and a page that shows which tools it uses and what goes in and out.</p>
<table><tr><th>Pipe</th><th>URI</th><th>About</th><th>RDF and graphic</th></tr>{rows}</table></body></html>
"""


def tools_page(reg: Graph, graphs: dict[str, Graph]) -> str:
    """Static tool registry from linkedpipes.ttl (the old viewer needs a SPARQL endpoint)."""
    used: dict = {}
    for pid, g in graphs.items():
        for _, _, t in g.triples((None, L.LP.usesTool, None)):
            used.setdefault(t, []).append(pid)
    items = []
    n_gen = sum(1 for t in reg.subjects(RDF.type, L.RSET.Tool) if (t, DCTERMS.source, None) in reg)
    for t in sorted(reg.subjects(RDF.type, L.RSET.Tool), key=lambda x: str(next(reg.objects(x, L.RSET.name), "")).lower()):
        tid = str(t).split("/")[-1]
        get = lambda p: [str(o) for o in reg.objects(t, p)]
        name = (get(L.RSET.name) or [tid])[0]
        wd = [a(o) for o in reg.objects(t, L.RSET.wikidataid)] if False else [a(L.WD[q], q) for q in get(L.RSET.wikidataid)]
        links = " &middot; ".join(a(u, re.sub(r"^https?://(www\.)?", "", u)[:48]) for u in get(L.RSET.link))
        see = " &middot; ".join(a(u, short(u) if str(u).startswith(str(L.TOOL)) else re.sub(r"^https?://(www\.)?", "", str(u))[:40]) for u in reg.objects(t, RDFS.seeAlso))
        fmt = lambda p: ", ".join(sorted(x.split("#")[-1] for x in get(p))) or "&ndash;"
        lab = lambda f: str(next(reg.objects(f, RDFS.label), short(f)))
        reads_w = ", ".join(sorted(lab(f) for f in reg.objects(t, L.LP.canRead)))
        writes_w = ", ".join(sorted(lab(f) for f in reg.objects(t, L.LP.canWrite)))
        chb = (f"<br>reads (chublet): {esc(reads_w)}" if reads_w else "") + (f"<br>writes (chublet): {esc(writes_w)}" if writes_w else "")
        pipes = " &middot; ".join(f'<a href="../pipe/{p}.html">{esc(L.PIPES.get(p, (p,))[0])}</a>' for p in sorted(set(used.get(t, [])))) or "&ndash;"
        items.append(f'''<tr id="{tid}"><td><strong>{esc(name)}</strong><br><code>tool:{tid}</code></td><td>{esc((get(L.RSET.description) or [""])[0])}</td>
<td>{" ".join(wd) or "&ndash;"}</td><td>{links or "&ndash;"}{("<br>see also: " + see) if see else ""}</td>
<td>in: {fmt(L.RSET.inputFormat)}<br>out: {fmt(L.RSET.outputFormat)}{chb}</td><td>{pipes}</td></tr>''')
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Linked Pipes: tool registry</title>
<link rel="stylesheet" href="../style.css"><link href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet"></head>
<body>{M.menu('../', 'tools')}<header><h1>Linked Pipes: tool registry</h1></header>
<p><span id="count">{len(items)}</span> of {len(items)} tools: the hand-kept entries of <a href="../linkedpipes.ttl">linkedpipes.ttl</a> and the {n_gen} chublets taken over from <a href="https://n4o-rse.github.io/chublets-wikibase-demo/">chublets.software</a> (<a href="../linkedpipes-chublets.ttl">linkedpipes-chublets.ttl</a>, generated). Each tool has a URI of the form <code>https://w3id.org/linkedpipes/tool/&lt;id&gt;</code>.</p>
<p><input id="q" type="search" placeholder="Search by name, description, Wikidata id, link or pipe ..." autofocus style="width:100%;max-width:36rem;padding:.5rem .7rem;font:inherit;border:1px solid #c9bfa8;border-radius:6px"></p>
<table id="tools"><tr><th>Tool</th><th>Description</th><th>Wikidata</th><th>Links</th><th>Formats</th><th>Used in pipes</th></tr>
{"".join(items)}</table>
<script>
(function () {{
  var q = document.getElementById('q'), rows = [].slice.call(document.querySelectorAll('#tools tr')).slice(1), n = document.getElementById('count');
  var texts = rows.map(function (r) {{ return r.textContent.toLowerCase(); }});
  function run() {{
    var t = q.value.toLowerCase().split(/\\s+/).filter(Boolean), c = 0;
    rows.forEach(function (r, i) {{
      var ok = t.every(function (w) {{ return texts[i].indexOf(w) >= 0; }});
      r.style.display = ok ? '' : 'none'; if (ok) c++;
    }});
    n.textContent = c;
  }}
  q.addEventListener('input', run);
  if (location.hash.indexOf('#q=') === 0) {{ q.value = decodeURIComponent(location.hash.slice(3)); run(); }}
}})();
</script></body></html>
"""


def main() -> None:
    reg = L.load_registry()
    docs = ROOT / "docs"
    for d in ("rdf", "svg", "pipe"):
        (docs / d).mkdir(exist_ok=True)
    ids = sorted((f.stem for f in (docs / "pipes_txt").glob("*.txt") if f.stem in L.PIPES), key=lambda s: list(L.PIPES).index(s))
    allg, graphs, models = Graph(), {}, {}
    for pid in ids:
        p = L.parse(pid, (docs / "pipes_txt" / f"{pid}.txt").read_text(encoding="utf8"))
        g = L.to_graph(p, reg); graphs[pid] = g; models[pid] = PG.pipe_model(p, g)
        ttl = g.serialize(format="turtle")
        (docs / "rdf" / f"{pid}.ttl").write_text(ttl, encoding="utf8")
        (docs / "rdf" / f"{pid}.jsonld").write_text(jsonld(g), encoding="utf8")
        (docs / "svg" / f"{pid}.svg").write_text(pipe_svg(p, g), encoding="utf8")
        (docs / "svg" / f"{pid}-rdf.svg").write_text(rdf_svg(p, g), encoding="utf8")
        (docs / "pipe" / f"{pid}.html").write_text(page(p, g, reg, ttl, ids), encoding="utf8")
        allg += g
        print(f"{pid}: {len(g)} triples" + (f", {len(p.warnings)} note(s)" if p.warnings else ""))
    allg += L.catalogue(ids)
    for pre, ns in (("lp", L.LP), ("dfd", L.DFD), ("prov", L.PROV), ("pipe", L.PIPE), ("tool", L.TOOL), ("wd", L.WD), ("foaf", L.FOAF), ("dct", L.DCTERMS), ("dcat", L.DCAT), ("crm", L.CRM), ("crmdig", L.CRMDIG)):
        allg.bind(pre, ns)
    # data for the browser conversion (docs/pipetordf.js): tool registry and pipe labels
    import json
    tools = [{"id": str(t).split("/")[-1], "name": str(next(reg.objects(t, L.RSET.name), "")), "qid": str(next(reg.objects(t, L.RSET.wikidataid), "")),
              **({"exact": True} if (t, DCTERMS.source, None) in reg else {})}
             for t in sorted(reg.subjects(RDF.type, L.RSET.Tool), key=str) if (t, L.RSET.wikidataid, None) in reg or (t, DCTERMS.source, None) not in reg]
    (docs / "fontface.js").write_text("/* generated by py/build_pipes.py: Fira Sans for the graphics */\nvar LP_FONT_CSS = " + json.dumps(font_css()) + ";\n", encoding="utf8")
    (docs / "registry.js").write_text("/* generated by py/build_pipes.py from linkedpipes.ttl */\nvar LP_REGISTRY = " + json.dumps(tools, indent=1) + ";\n", encoding="utf8")
    meta = {k: {"label": v[0], "description": v[1]} for k, v in L.PIPES.items()}
    (docs / "pipemeta.js").write_text("/* generated by py/build_pipes.py */\nvar PIPE_META = " + json.dumps(meta, indent=1) + ";\n", encoding="utf8")
    (docs / "playground-data.js").write_text(PG.render(reg, models), encoding="utf8")
    (docs / "rdf" / "all.ttl").write_text(allg.serialize(format="turtle"), encoding="utf8")
    (docs / "pipe" / "index.html").write_text(index_page(ids, graphs), encoding="utf8")
    (docs / "tools").mkdir(exist_ok=True)
    (docs / "tools" / "index.html").write_text(tools_page(reg, graphs), encoding="utf8")
    (docs / "ontology").mkdir(exist_ok=True)
    (docs / "ontology" / "dfd_lp_ext.ttl").write_text((ROOT / "ontology/dfd_lp_ext.ttl").read_text(encoding="utf8"), encoding="utf8")
    if (ROOT / "linkedpipes-chublets.ttl").exists():
        (docs / "linkedpipes-chublets.ttl").write_text((ROOT / "linkedpipes-chublets.ttl").read_text(encoding="utf8"), encoding="utf8")
    if (ROOT / "linkedpipes-formats.ttl").exists():
        (docs / "linkedpipes-formats.ttl").write_text((ROOT / "linkedpipes-formats.ttl").read_text(encoding="utf8"), encoding="utf8")
    (docs / "linkedpipes.ttl").write_text((ROOT / "linkedpipes.ttl").read_text(encoding="utf8"), encoding="utf8")
    import build_ontology_page
    build_ontology_page.main()
    for page_, key in (("index.html", "start"), ("viewer.html", "viewer"), ("playground.html", "playground")):   # hand-kept pages: only the menu is filled in
        M.inject(docs / page_, "", key)


if __name__ == "__main__":
    main()
