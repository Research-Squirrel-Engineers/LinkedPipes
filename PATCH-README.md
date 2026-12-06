# LinkedPipes patch v5 (cumulative: contains v1 to v4 and everything below)

## What is in it
- **w3id base URI**: pipes `https://w3id.org/linkedpipes/pipe/<id>`, tools `https://w3id.org/linkedpipes/tool/<id>` (replaces `http://lod.linkedpipes.xyz/data/...`) in the converter (Python and browser), registry, pages, RDF, README. The ontology namespace `http://linkedpipes.xyz/ontology/` is unchanged.
- **w3id registration** `w3id/linkedpipes/` (README.md + .htaccess): `linkedpipes` is free in `ids/` of perma-id/w3id.org. Copy the folder to `ids/linkedpipes/` in a fork and open a pull request. The pages must be live before (they are).
- **All chublets as tools**: `py/import_chublets.py` + generated `linkedpipes-chublets.ttl` (417 new tools, 3 existing tools linked via Wikidata id). `linkedpipes.ttl` is untouched except for the URI base.
- **Tool registry page** `docs/tools/index.html` with search field; pipes match generated tools by Wikidata id only.
- Rebuilt `docs/` (pipes, RDF, SVG, ontology page). JS and Python give isomorphic RDF for all 8 pipes.

## Apply (Windows cmd, one line, from the repo root)
```
tar -xf LinkedPipes_patch_v5.zip && pip install -r requirements.txt && cd py && python build_pipes.py && cd .. && git add -A && git commit -m "w3id base URI, chublets as tools, registry search" && git push
```
(Rebuilding is optional; `docs/` is already built. To refresh the chublets: `python py/import_chublets.py PATH\TO\dist\n4o-rse.github.io-chublets-wikibase-demo.ttl`.)

## Check
Open `https://research-squirrel-engineers.github.io/LinkedPipes/tools/` (search "alligator"), `.../pipe/alligator.html` (URIs start with w3id.org/linkedpipes).
