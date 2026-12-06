# Patch LinkedPipes v4 (2026-12-06), kumulativ: enthält v1 bis v3, über dem bereits eingespielten v2 anwenden

Anwenden: ZIP im Wurzelordner des Repos entpacken (überschreiben), dann in Windows cmd (eine Zeile):
`pip install -r requirements.txt && cd py && python build_pipes.py && cd .. && git add -A && git commit -m "Start page, tool registry, browser RDF" && git push`

## Neu gegenüber v2
1. **Startseite** `docs/index.html` im Stil der alten linkedpipes.xyz (Idee, Links, Credits, Logo) mit Kacheln (Pipes, Viewer, Tool-Registry, Ontologie) und den Pipes Alligator (neues Design) und Samian Research als Grafik. Der Viewer liegt jetzt unter `docs/viewer.html`.
2. **Tool-Registry statt toter Link**: `docs/tools/index.html` wird aus `linkedpipes.ttl` erzeugt (16 Tools, Wikidata, Links, Formate, "Used in pipes"). Der alte Viewer unter `tools/` fragt einen externen SPARQL-Endpoint ab (java-dev.rgzm.de) und kennt die neuen Einträge nicht; er bleibt unangetastet im Repo, gehört aber nicht zur Site.
3. Alle Seiten verlinken untereinander (Start, Viewer, Ontologie, alle Pipes, Registry); die Tool-Links der Pipe-Seiten springen auf den Eintrag in der Registry. Alle relativen Links sind per Skript geprüft.
4. **Umwandlung im Browser** (aus v3): `docs/pipetordf.js`, `docs/registry.js`, `docs/pipemeta.js`, Panel "This pipe as RDF" im Viewer.
5. `docs/linkedpipes.ttl` und `docs/ontology/dfd_lp_ext.ttl` werden beim Build in die Site kopiert, damit die Downloads auf Pages funktionieren.
6. Pipe-Grafiken passen sich der Breite an (kein Abschneiden mehr).

## Zu prüfen
- GitHub Pages muss auf den Ordner `docs/` zeigen (Settings, Pages). Die Site liegt dann unter dem Pages-Pfad des Repos; die kanonischen URLs (linkedpipes.xyz, lod.linkedpipes.xyz) setzen eine passende Domain-Weiterleitung voraus.
- `viewer.linkedpipes.xyz` (falls auf diese Site zeigt) landet jetzt auf der Startseite; der Viewer ist unter `/viewer.html`.
- Weiter offen: Static-Q-Nummern für alligator-ca, alligator-py, AMT, amt-engine; amt-engine-Beschreibung prüfen; CITATION.cff-Lücken (Homburg, Version, DOI); Ja/Nein-Zweige gehen im RDF verloren; `cuneiform_3d` hat noch keine Seite.
