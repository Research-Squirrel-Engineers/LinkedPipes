# Linked Pipes

Linked Pipes describes research workflows as Linked Data: data stores and tools, the steps between them, and links from every tool to Wikidata and, where it exists, to its record in [chublets.software](https://n4o-rse.github.io/chublets-wikibase-demo/). The idea came from the LinkedPasts working group (Linked Pasts IV, Mainz 2018) and is described by Thiery and Homburg (Linked Pasts 7 summary, [10.5281/zenodo.5795629](https://doi.org/10.5281/zenodo.5795629)).

- **Site** (`docs/` is the GitHub Pages root, [linkedpipes.xyz](https://linkedpipes.xyz)): start page (`index.html`), the pipe pages (`pipe/`), a static tool registry with search field (`tools/index.html`, generated from `linkedpipes.ttl` and `linkedpipes-chublets.ttl`), the ontology page and the viewer.
- **Viewer** (`docs/viewer.html`): draws a pipe from text in flowchart.js notation (`docs/pipes_txt/*.txt`) in the layout of the pipe pages, offers SVG and PNG, and turns it into RDF (Turtle) in the browser.
- **Playground** (`docs/playground.html`): build a pipe from the tools of the registry, check whether the file formats of the steps fit the data stores, find tool chains from one file format to another, and take the pipe text and the formats away (or propose them on GitHub). Everything runs in the browser.
- **Ontology** (`ontology/`, page `docs/ontology.html`): the Linked Pipes Ontology extends the DFD ontology and is anchored in DCAT / DCAT-AP, PROV-O and CIDOC CRM / CRMdig (subclass axioms, no imports). Rebuild the page with `python py/build_ontology_page.py` (needs `rdflib`).
- **Chublets as tools** (`linkedpipes-chublets.ttl`, generated, do not edit): all chublets of [chublets.software](https://n4o-rse.github.io/chublets-wikibase-demo/) as registry entries. Regenerate with `python py/import_chublets.py <export>.ttl` (the Turtle export in `dist/` of the static copy), then `python py/build_pipes.py`. A chublet whose Wikidata item is already in `linkedpipes.ttl` is not added twice; generated entries are matched in pipes by their Wikidata id only, never by name.
- **Tool registry** (`linkedpipes.ttl`, hand-kept): tools with description, formats, links and `owl:sameAs` to Wikidata. The old viewer in `tools/` still queries an external SPARQL endpoint and is not part of the site.

## File formats and the check

Tools know the formats they can read (`lp:canRead`) and write (`lp:canWrite`), data stores the formats they are held in (`dct:format`). A step fits a store when its tools can read, respectively write, at least one of the store's formats. Where the formats come from:

| Source | File | Command |
|---|---|---|
| chublets (properties P145 readable, P154 writable) | `linkedpipes-chublets.ttl` (generated) | `python py/import_chublets.py PATH_TO_EXPORT.ttl` |
| confirmed by hand | `data/tool_formats.csv` -> `linkedpipes-formats.ttl` (generated) | `python py/import_formats.py` |
| guessed from name and description, to be confirmed | `data/format_suggestions.csv` (set `status` to `yes`) | `python py/suggest_formats.py`, `python py/lookup_format_iris.py` |
| formats of the stores of a pipe | `docs/pipes_txt/<id>.formats.csv` | |

Then `python py/build_pipes.py` builds the site, `python py/lp_formats.py` reports the check on the command line, `python py/lp_route.py CSV Turtle` searches tool chains, `python py/lp_validate.py` checks the data against `ontology/shapes.ttl`, and `python -m unittest discover -s tests` runs the tests. The GitHub Actions workflow does all of this on every push.

## Recorded runs

A pipe is a plan. When a step really ran, the run can be recorded in `docs/pipes_txt/<id>.runs.csv` with the columns `step` (id of the step), `started`, `ended` (xsd:dateTime, both optional) and `software` (IRI of the software, optional). Every row becomes an `lp:Run`, a `prov:Activity` and a `crmdig:D10 Software Execution` that followed the step (`crm:P33`), used what goes into the step (`prov:used`, `crmdig:L10`), made what comes out (`prov:generated`, `crmdig:L11`) and used the software (`crmdig:L23`). The Alligator pipe has such a file since 7 December 2026 (three runs: `alligator-ca` 0.1.0, `alligator-engine` 0.16.0, `amt-engine`, all on the data set `lpdemo`); the other pipes have none, because nothing is recorded that did not happen.

`py/record_run.py` writes such a row for you and only when the step worked: it runs the command, takes the time (UTC) before and after, and appends the row if the exit code is 0 (a failed command records nothing). The step must be a step of the pipe, not a data store.

```
python py/record_run.py alligator alligatorca --software https://doi.org/10.5281/zenodo.24950476 --cwd C:\data\mydata -- alligator-ca counts.csv dates.csv -o mydata.agt
```

Name the software in the version that ran, best by its version DOI; for the Alligator pipe: `alligator-ca` 0.1.0 `10.5281/zenodo.24950476`, `alligator-engine` 0.16.0 `10.5281/zenodo.24950493`, `amt-engine` the commit that the engine pins (`https://github.com/alpaca-fair-framework/amt-engine/tree/dd076da362f0a64154a49ac963057144fd3c6c9d`).

## One URI and one page per pipe

Every pipe in `docs/pipes_txt/` gets the URI `https://w3id.org/linkedpipes/pipe/<id>` (its steps and data stores are `<pipe URI>/<node id>`), RDF in Turtle and JSON-LD (`docs/rdf/`), two graphics (`docs/svg/`) and a page (`docs/pipe/<id>.html`) that shows which tools a step uses, what goes in (`dfd:fromEntity`) and what comes out (`dfd:toEntity`), and the Turtle itself. Rebuild everything with `pip install rdflib` and `python py/build_pipes.py`. Pipe pages: `docs/pipe/index.html`.

## Example: Alligator

![Alligator as a Linked Pipe](docs/img/alligator-pipe.png)

Counts and dates go through the correspondence analysis (`alligator-ca`, R, Python or JavaScript), the Alligator file is turned into Allen relations (`alligator-engine`, Python, formerly `alligator-py`), and the Academic Meta Tool (`amt-engine`) reasons over the vague relations to give a chronology. Alligator lives on in the Alligator Research Framework (Alpaka). The pipe exists as flowchart text (`docs/pipes_txt/alligator.txt`), as RDF (`docs/rdf/alligator.ttl`) and on its own page (`docs/pipe/alligator.html`). The older Java-based pipe with the v1/v2 data and the Neo4j steps is kept as `alligator_legacy.txt`.

## Cite

See `CITATION.cff` (every release has its own Zenodo DOI). The tool and pipe records are also described in the CAA 2026 paper on chublets.software: Thiery F, Schubert L, Schmidt SC, Mees A, *chublets.software: From hidden Little Minions to an Archaeological Research Software Marketplace*, CAA 2026 proceedings (Peer Community Journal), with Linked Pipes in the Introduction.

## Licence

Code under the licence in `LICENSE`; registry data under [CC BY 4.0](http://creativecommons.org/licenses/by/4.0/).

## Permanent addresses (w3id)

Pipes and tools use `https://w3id.org/linkedpipes/`. The redirect rules and the README for the pull request to [perma-id/w3id.org](https://github.com/perma-id/w3id.org) are in `w3id/linkedpipes/` (copy the folder to `ids/linkedpipes/`). Until the pull request is merged, the pipe pages are reached via https://research-squirrel-engineers.github.io/LinkedPipes/. The ontology namespace `http://linkedpipes.xyz/ontology/` is unchanged.
