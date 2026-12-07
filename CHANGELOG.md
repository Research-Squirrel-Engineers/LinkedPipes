# Changelog

All notable changes to Linked Pipes. The versions are set retroactively from the commit history
(tags `v0.1.0` to `v0.3.0` point to the last commit of each phase); the format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.6.1] - 2026-12-07

### Added
- First recorded runs: `docs/pipes_txt/alligator.runs.csv` (7 December 2026, UTC): `alligator-ca` 0.1.0 (version DOI 10.5281/zenodo.24950476), `alligator-engine` 0.16.0 (10.5281/zenodo.24950493) and `amt-engine` at the commit the engine pins (dd076da); the Alligator pipe has 142 triples instead of 100.
- `py/record_run.py`: runs one step of a pipe and appends a row to `docs/pipes_txt/<id>.runs.csv` only if the command succeeded (time in UTC, software IRI); `tests/test_record_run.py` (8 tests).
- `py/decide_formats.py` (idempotent): the decisions on the format suggestions of seven QGIS plugins, taken from their READMEs, and the formats they add to `data/tool_formats.csv` (all 21 suggestion lines decided; 9 format statements).

### Changed
- The figure of the Alligator pipe (`docs/img/alligator-pipe.svg` and `.png`) names `alligator-engine`, no longer says "in R" and marks the three tools whose run is recorded with a check mark.
- Wikidata IRIs for the formats DOT (Q900927), LAS point cloud (Q27441566) and OBJ (Q2119595); `QR code image` stays without an IRI (Wikidata has only the barcode type).
- The Alligator pipe and the registry point to the repositories of the Alpaka framework: `alligator-ca` 0.1.0 (R, Python, JavaScript), `alligator-engine` 0.16.0 (formerly `alligator-py`), `amt-engine`. The registry entry `alligator-py` is now `alligator-engine`.
- `CITATION.cff` carries the Zenodo DOI of 0.6.0.
- `CITATION.cff` names 0.6.1 and, until Zenodo has issued the version DOI, the concept DOI 10.5281/zenodo.24908564.

## [0.6.0] - 2026-12-06

### Added
- Recorded runs: ontology 0.7.0 has `lp:Run` (a `prov:Activity` and a `crmdig:D10 Software Execution`); `docs/pipes_txt/<id>.runs.csv` turns into run nodes with `crm:P33`, `prov:used`/`prov:generated`, `crmdig:L10`/`L11`/`L23` and the times; the SHACL shape `RunShape`; three tests. No pipe has a run file, because no run is invented.
- The start page shows the two figures of the CAA 2026 paper (pipe and chublet, pipe in CIDOC CRM) with a short text; the README describes the run files and how to cite.
- `.gitattributes`: LF everywhere, binary files marked; ends the CRLF warnings on Windows and keeps generated files identical in CI.

## [0.5.2] - 2026-12-06

### Fixed
- `CITATION.cff` names the ORCID and the affiliation (Hochschule Mainz) of Timo Homburg.

## [0.5.1] - 2026-12-06

### Fixed
- On the pipe pages the SVG download is a button like PNG and Fullscreen (it was a plain link).

## [0.5.0] - 2026-12-06

### Fixed
- The SVG downloads carry Fira Sans (regular, Latin subset, SIL OFL) as a data URI and a white ground, so SVG and PNG look the same in every viewer (`docs/fonts/`, `docs/fontface.js`).
- The store of the Jules Verne pipe is called `booktext` instead of `csv` (it holds the plain text of the book).
- SVG files have a white ground like the PNG download (before, the SVG was transparent and looked different on dark viewers or in slides).

### Added
- Top anchors: the ontology (0.6.0) is aligned to DCAT / DCAT-AP (`dcat:Dataset` for pipes and stores, `dcat:Catalog`), PROV-O (`prov:Plan`, `prov:Entity`, `prov:SoftwareAgent`) and CIDOC CRM / CRMdig (`crm:E29`, `crm:E55`, `crmdig:D1` (pipes and stores), `crmdig:D14`, `crmdig:D10`) by subclass axioms; new class `lp:PipeCatalogue`; the pipe data carries the types, `dct:title`, `dct:description` and `dct:identifier`; `docs/rdf/all.ttl` holds a `dcat:Catalog` of all pipes; SHACL shapes for the anchors.
- Graphics fit the canvas (viewer, pipe pages, playground) and have a Fullscreen button; the playground draws a preview of the pipe with PNG and SVG download.
- Every text file in `docs/pipes_txt/` is built; title and description from `# title:` and `# description:` comment lines.
- File formats: vocabulary `data/formats.csv`, suggestions from the old registry codes, `py/annotate_pipes.py` reads store labels, `py/lookup_format_iris.py` proposes Wikidata items; six more pipes annotated.
- Machine-actionable pipes: the ontology knows file formats (`lp:FileFormat`), the formats a tool can read and write (`lp:canRead`, `lp:canWrite`) and the formats of a data store (`dct:format`).
- `py/import_chublets.py` takes the readable and writable file formats from the chublets (properties P145 and P154) into the registry; a chublet without a Wikidata item is assigned to a hand-kept tool by its source code repository (alligator-ca).
- `docs/pipes_txt/<id>.formats.csv` gives the data stores of a pipe their file formats (first for the Alligator pipe).
- `py/lp_formats.py` checks every step against the stores it reads and writes (SPARQL query over the pipe and the registry); the pipe pages show the result and the query, and answer which tools can read what a step writes. `python py/lp_formats.py --self-test` shows that a wrong copy of the pipe is reported.
- The tool registry page shows the formats taken from the chublets.

- Playground (`docs/playground.html`): build a pipe from the tools of the registry, tick the file formats of the data stores and see at once whether they fit; find routes from one file format to another (`py/lp_route.py`, same algorithm in `docs/lpcheck.js`); take the pipe text, the formats and proposals for tool formats away or propose them on GitHub.
- `data/tool_formats.csv` and `py/import_formats.py` (confirmed file formats of tools, generated `linkedpipes-formats.ttl`); `py/suggest_formats.py` and `py/lookup_format_iris.py` suggest formats for tools that have none (a suggestion counts only after a person has confirmed it).
- A pipe text can name a registry tool by its id (`tool:<id>`).
- SHACL shapes (`ontology/shapes.ttl`, `py/lp_validate.py`), tests (`tests/`) and a GitHub Actions workflow that rebuilds everything and fails when a generated file is out of date.
- PNG and SVG download under every graphic; a main menu on every page (`py/lp_menu.py`).

### Changed
- The viewer draws pipes in the layout of the pipe pages (`docs/pipesvg.js`) instead of with flowchart.js.
- The JSON-LD files of the pipes are written in a fixed order (nodes by `@id`, values sorted): two builds give the same files. The graph is the same.
- The redirects of `https://w3id.org/linkedpipes/` are active (pull request merged, tested 2026-12-06).

## [0.4.0] - 2026-12-06

### Added
- Every pipe has its own URI and a page with its steps, tools, inputs and outputs and the RDF in Turtle and JSON-LD
  (`docs/pipe/`, `docs/pipe/alligator.html` as the reference example); an ontology page (`docs/ontology.html`).
- Base URI `https://w3id.org/linkedpipes/` for pipes and tools (registration files in `w3id/linkedpipes/`; the redirect works after the pull request to perma-id/w3id.org is merged).
- Start page, tool registry page with a search field, RDF in the browser.
- The chublets of the static demo as tools: `linkedpipes-chublets.ttl` (417 tools, generated by `py/import_chublets.py`, linked to Wikidata), next to the hand-kept `linkedpipes.ttl`.
- Python build scripts (`py/`), `CITATION.cff`, this changelog.

### Changed
- Pipe and tool URIs move from `lod.linkedpipes.xyz` to the w3id base; the namespace of the ontology (`http://linkedpipes.xyz/ontology/`) stays.

## [0.3.0] - 2022-04-04

### Added
- Ontology: extension of the Data Flow Diagram ontology with PROV-O (`ontology/dfd_lp_ext.ttl`, `dfd.owl`, `prov-o.owl`).
- Viewer on GitHub Pages (`docs/`, domain linkedpipes.xyz) with example pipes as text files: Alligator, Ogham (CIIC, CISP), Samian Research, CIIC Recogito and AAA.
- Registry draft `LinkedPipesRegistry.tll`, new logo.
- Contributions by Timo Homburg (viewer, pipe files, ontology draft).

## [0.2.0] - 2020-12-16

### Added
- Tools contributed by the community through pull requests (DeezyMatch, World Historical Gazetteer, further entries in `linkedpipes.ttl`).

### Changed
- New prefixes in the turtlenator, fix of the tool query.

## [0.1.0] - 2019-11-13

### Added
- First registry of Linked Data tools (`linkedpipes.ttl`).
- The helper pages turtlenator, toolinator and pipinator, logo, MIT licence.
- Tools added through pull requests (xTriples, peripleo, cURL, WikidataQueryServiceR, SPARQLWrapper, Recogito).
