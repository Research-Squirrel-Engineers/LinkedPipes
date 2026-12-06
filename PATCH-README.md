# Patch LinkedPipes v3 (2026-12-04), kumulativ: enthält v1 und v2 und ersetzt beide

Anwenden: ZIP im Wurzelordner des Repos entpacken (überschreiben), dann in Windows cmd (eine Zeile):
`pip install -r requirements.txt && cd py && python build_pipes.py && cd .. && git add -A && git commit -m "Pipes as RDF: URIs, pages, ontology"`
(Alle Dateien in docs/rdf, docs/svg, docs/pipe und docs/ontology.html sind bereits erzeugt; der Lauf baut sie reproduzierbar neu.)

## Neu in v2
1. **Eine URI und eine Seite pro Pipe**: `http://lod.linkedpipes.xyz/data/pipe/<id>`, Seite `docs/pipe/<id>.html` (Veröffentlichung unter linkedpipes.xyz/pipe/<id>.html), Übersicht `docs/pipe/index.html`.
   Die Seite zeigt: Pipe-URI, was hineingeht und was herauskommt, Schritte mit Tools (Registry plus Wikidata), Datenspeicher mit Rolle (input, intermediate, output), das RDF-Modell als Grafik (dfd:fromEntity / dfd:toEntity als gelbe Chips) und das Turtle.
2. **RDF-Ausgabe** für alle Pipes: `docs/rdf/<id>.ttl`, `.jsonld`, `docs/rdf/all.ttl`.
   Modell: Datenspeicher = dfd:DataStore (lp:CSVDataStore nur bei reinem CSV), Schritt = lp:Script mit dfd:fromEntity/toEntity, lp:usesTool (Registry), owl:sameAs (Wikidata), prov:wasDerivedFrom/wasAttributedTo, lp:hasInput/hasOutput an der Pipe.
3. **Neue Visualisierung** (`docs/svg/<id>.svg`): Daten als Rechtecke, Schritte als Parallelogramme (Gold; Teal = Tool in Wikidata), waagerecht, ab 8 Knoten mit Zeilenumbruch.
4. **Ontologie zusammengeführt** (`ontology/dfd_lp_ext.ttl`): Klassen und Properties aus dem Entwurf plus Labels und Kommentare; neu lp:usesTool, lp:next, lp:hasInput, lp:hasOutput. Geändert gegenüber dem Entwurf: lp:pipeindex hat Domain lp:Script (im Entwurf lp:LinkedPipe, obwohl es an Skripten benutzt wurde); lp:partOf und lp:members sind invers.
5. **Viewer** (`docs/index.html`, `chartaction.js`): zeigt zur gewählten Pipe Links auf Seite, Turtle, SVG und URI.
6. Generatoren: `py/lp_pipes.py` (Parser und RDF), `py/build_pipes.py` (Seiten, SVG, RDF), `py/build_ontology_page.py`.
Aus v1 entfernt: `docs/alligator_pipe.ttl` (ersetzt durch `docs/rdf/alligator.ttl`, bitte im Repo löschen, falls v1 schon eingespielt war).

## Neu in v3: Umwandlung im Browser
- `docs/pipetordf.js` wandelt den Pipe-Text im Viewer beim Klick auf Run in Turtle um (Panel "This pipe as RDF": URI, Goes in, Comes out, Turtle, Download, Copy). Pipe-ID und Label sind editierbar.
- `docs/registry.js` (Tools aus linkedpipes.ttl) und `docs/pipemeta.js` (Pipe-Labels) werden von `py/build_pipes.py` erzeugt.
- Getestet: Browser-Code und Python-Generator liefern für alle 8 Pipes graph-isomorphes RDF.

## Bekannte Grenzen / offen
- Ja/Nein-Zweige an Entscheidungsknoten (Samian Research) gehen im RDF verloren (nur lp:next).
- `ogham_recogito_qgis.txt` ist eine Arbeitsfassung (3 nicht definierte Knoten, viele lose Enden); die Seite zeigt das als Hinweis.
- `cuneiform_3d` steht nur in files.js, nicht als .txt, und hat daher noch keine Seite.
- Die Domain lod.linkedpipes.xyz muss auf die Seiten umleiten (Hosting-Entscheidung); bis dahin sind die URIs reine Bezeichner.
- Weiter offen aus v1: Q-Nummern der Static-Kopie (alligator-ca, alligator-py, AMT, amt-engine), amt-engine-Beschreibung prüfen, CITATION.cff-Lücken.
- Der Viewer lädt flowchart.js, jQuery und Raphael weiter vom CDN; mit lokalen Kopien der Bibliotheken ausprobiert (Sandbox hat kein CDN), im echten Browser noch nicht.
