# PRIMER — LinkedPipes: maschinenlesbare Tool-Pipelines auf Basis der chublets

Stand: 2026-12-06 · Autor: Florian Thiery · Repo: `Research-Squirrel-Engineers/LinkedPipes` (Version 0.6.0, Tag `v0.6.0`)

Dieses Dokument ist ein interner Arbeitsplan. Es wird zu Beginn jedes Chats hochgeladen und am Ende zurückgeschrieben. Alles andere im Repo (Code, README, Ontologie) ist Englisch.

Gekoppelt an: CAA-2026-Paper (`florianthiery/CAA_2026_Chublets-Software`, privat), deRSE26-Paper (Major Revision, Endfassung), Demo `n4o-rse/chublets-wikibase-demo`.

---

## Teil A — Immer gültig

### A1 Ausgangslage

| Was | Wo | Rolle |
|---|---|---|
| Ontologie | `ontology/dfd_lp_ext.ttl` | Erweiterung von DFD und PROV-O (`lp:LinkedPipe`, `lp:Script`, `lp:CSVDataStore`) |
| Pipes | `docs/rdf/*.ttl`, `*.jsonld`, `docs/pipe/*.html` | `alligator`, `alligator_legacy`, `AAA`, `julesverne`, Ogham-Pipes, `samianresearch` |
| Registry, handgepflegt | `linkedpipes.ttl` | 16 Tools mit `owl:sameAs` auf Wikidata |
| Registry, generiert | `linkedpipes-chublets.ttl` | 417 Tools aus den chublets, erzeugt von `py/import_chublets.py` |
| w3id | `w3id/linkedpipes/` (PR perma-id/w3id.org #7425) | `https://w3id.org/linkedpipes/{pipe,tool,ontology}/…` |
| Datenbasis | `chublets-wikibase-demo` (wikibase-static 0.32.0) | 422 chublets (P2 = Q106), 158 Properties, 10 Klassen, geprüft 2026-12-06 in `data/csv/entities.csv` und `statements.csv` |

**Befunde (geprüft 2026-12-06, vor S2; Befund 4 und 5 sind nach S2 überholt, siehe dort):**

1. Die Pipe `alligator` hat drei Schritte (`alligatorca`, `alligator`, `amt`) und vier Datenspeicher (`counts`, `alligatorfile`, `relations`, `chronology`). Jeder Schritt zeigt per `lp:usesTool` auf einen Registry-Eintrag.
2. Ein Datenspeicher kennt sein Format nur über die Klasse: `counts` ist ein `lp:CSVDataStore`, alle anderen sind `dfd:DataStore` ohne Formatangabe. Eine Kante lässt sich deshalb nicht prüfen.
3. Die Registry-Einträge der chublets tragen nur Name, Beschreibung, Wikidata-Item, Repository, Website, open-archaeo-Seite und die Seite in der statischen Kopie. `import_chublets.py` liest dafür P2, P119, P4, P125, P120 und P115.
4. Das chublets-Modell kann mehr, als die Daten tragen. Es hat `readable file format` (P145), `writable file format` (P154), `file format` (P194), `depends on software` (P109), `operating system` (P142) und `platform` (P143). **Im Stand vom 2026-12-06 hat kein chublet ein Statement mit P145, P154, P194, P142 oder P143, und P109 kommt 34-mal vor.** (Zählung in `data/csv/statements.csv` der Demo.)
5. Der Import erzeugt 417 Tools bei 422 chublets. Laut Skript wird ein chublet nicht doppelt angelegt, wenn sein Wikidata-Item schon in `linkedpipes.ttl` steht. Die Differenz ist nicht nachgezählt.
6. Die Zenodo-DOI `10.5281/zenodo.5795629` im Paper ist die Kurzfassung der Session „Linked Pipes at Linked Pasts 7, Ghent“ (2021), nicht das Repo. Eine DOI für Version 0.4.0 braucht ein eigenes Release mit Zenodo-Integration.

### A2 Zielbild

```
chublet (Wikibase)                     Pipe (RDF, w3id)
 P145 readable format  ─┐               lp:Script ── lp:usesTool ──► Registry-Tool
 P154 writable format   ├─ Import ─►    Registry-Tool  lp:canRead / lp:canWrite ► Wikidata-Dateiformat
 P109 depends on        ┘               dfd:DataStore ── dct:format ───────────► Wikidata-Dateiformat
                                                │
                                       SPARQL im Browser:  passt die Kante?  Wer kann lesen, was X schreibt?
```

Eigenschaften, die das Ergebnis haben muss:

- Für jede Kante der Pipe `alligator` lässt sich mit einer SPARQL-Abfrage entscheiden, ob das Ausgabeformat des vorigen Schritts im Lesbaren des nächsten liegt.
- Die Formate stammen aus den chublets (Wikibase), nicht aus einer zweiten, handgepflegten Liste in LinkedPipes.
- Die Abfrage „Welche Tools können lesen, was Tool X schreibt?“ liefert Treffer aus den 417 generierten Tools, soweit deren chublets Formate tragen.
- Ein Lauf des Imports zweimal hintereinander lässt `git status` sauber.

### A3 Querschnittsregeln

- Generierte Dateien (`linkedpipes-chublets.ttl`, `docs/rdf/*`, `docs/pipe/*.html`) werden nie von Hand geändert, sondern über `py/` neu erzeugt.
- Kein Zeitstempel in der Ausgabe; Daten kommen aus den Quellen.
- Zwei Läufe hintereinander, `git status` muss beim zweiten sauber bleiben.
- Netzwerkzugriff nur im Schritt, der Daten holt. Der Rest läuft gegen lokale Dateien.
- w3id: nur minimale Angaben, kein „KI-Overhead“ (siehe PR #7002); eigene Änderungen am w3id-Eintrag bleiben klein.
- Änderungen an den chublets laufen über QuickStatements-Dateien (`data/edits/*.qs`) in der Demo, nie per Hand in der Wikibase.
- Windows-Befehle in **einer Zeile** (mit `&&`). Auslieferung an Flo als Patch-ZIP.

### A4 Beschlusslage

| Frage | Beschluss | seit |
|---|---|---|
| Wie werden Formate benannt? | Als Wikidata-Dateiformat-Items; der IANA-Media-Type hängt am Item | 2026-12-06 |
| Womit wird eine Pipe geprüft? | SPARQL-Abfragen im Browser (wie auf der Demo-Seite), kein SHACL im ersten Schritt | 2026-12-06 |
| Gehört die Erweiterung ins CAA- und ins deRSE-Paper? | Ja, in beide; im CAA-Paper wegen des Wortlimits (Stand 4.820 von 5.000) nur ein kurzer Ausblick, die Endfassung des deRSE26-Papers bekommt den ganzen Abschnitt | 2026-12-06 |
| Wo steht, was ein Tool kann? | Am chublet (P145, P154, P109); der Registry-Eintrag übernimmt es beim Import | Vorschlag |
| Wo steht, was in einer Pipe fließt? | Am Datenspeicher der Pipe mit `dct:format` (Wikidata-IRI) | Vorschlag |
| Wie werden Formate in der Demo angelegt? | Als Items, Instanzen von Q3, mit Wikidata-Twin (P4) wo es einen gibt; Cypher mit dem Twin der Abfragesprache Q16834355, die Alligator-Datei (.agt) ohne Twin. Der Media-Type steht in der Beschreibung | 2026-12-06 |
| Hat alligator-ca ein chublet? | Ja, Q941, von Hand angelegt (kein Wikidata-Item, kein open-archaeo-Eintrag) | 2026-12-06 |
| Was liest AMT? | Turtle (RDF), Aussage der Flo | 2026-12-06 |
| Wie bekommen die Datenspeicher einer Pipe ihre Formate? | Über eine Begleitdatei `docs/pipes_txt/<id>.formats.csv` (Spalten store, format); der Flowchart-Text bleibt unverändert, weil die Website ihn einliest | 2026-12-06 |
| Wann passt ein Schritt zu einem Datenspeicher? | Wenn die Tools des Schritts zusammen mindestens ein Format des Speichers lesen (lp:canRead) bzw. schreiben (lp:canWrite) können. Ohne Formate an Speicher oder Tools: „unknown“, kein Fehler. Mehrere Tools eines Schritts zählen zusammen (Software und Repository-Eintrag) | 2026-12-06 |
| Neue Eigenschaften der Ontologie | `lp:canRead` und `lp:canWrite` am Tool, `dct:format` am Datenspeicher; Version 0.5.0 | Vorschlag |
| Werden Tools ausgeführt? | Nein. „Machine-actionable“ heißt hier beschreiben, finden und prüfen, keine Workflow-Engine | Vorschlag |
| Woher kommen die Formate der vielen Tools? | Nicht aus Wikidata: `P1072`/`P1073` stehen bei nur 1 von 16 Tools mit Wikidata-Item (Recogito liest TEI/XML, Q124622467); nur 6 von 421 chublets haben überhaupt einen Wikidata-Twin. Stattdessen: Vorschlagsskript (`py/suggest_formats.py`, bestätigt wird von Hand) und der Playground | 2026-12-06 |
| Wo stehen bestätigte Tool-Formate, die nicht aus einem chublet kommen? | In `data/tool_formats.csv` (tool, direction, format, label); `py/import_formats.py` macht daraus `linkedpipes-formats.ttl`. Bestätigte Zeilen (`status` = `yes`) aus `data/format_suggestions.csv` zählen mit | 2026-12-06 |
| Wird das Recogito-Chublet in der Demo angelegt? | Nein, Recogito steht nur in der handgepflegten Registry; die Aussage „liest TEI/XML“ steht in `data/tool_formats.csv`. Damit entfällt ein Demo-Patch | 2026-12-06 |
| Läuft die Prüfung im Browser über Pyodide oder in JavaScript? | JavaScript (`docs/lpcheck.js`), dieselben Regeln wie die SPARQL-Abfragen; `tests/test_lp.py` vergleicht beide Seiten (Urteile, Wege, Grafiken). Kein Pyodide, kein Server | 2026-12-06 |
| Wie kommen neue Pipes und Tool-Formate von Besuchern ins Repo? | Playground erzeugt Pipe-Text, `.formats.csv` und Tool-Formate; Link „auf GitHub vorschlagen“ (Datei anlegen bzw. Issue mit Zeilen). Ein Maintainer trägt eine neue Pipe in `PIPES` (`py/lp_pipes.py`) ein | 2026-12-06 |
| Was prüft SHACL? | `ontology/shapes.ttl` über `docs/rdf/all.ttl` und die Registries (`py/lp_validate.py`); läuft in der CI, nicht beim Bauen | 2026-12-06 |
| Wie sieht die Seite aus? | Ein Menü oben auf jeder Seite (`py/lp_menu.py`, eine Quelle; die handgepflegten Seiten tragen die Marken `<!--menu-->`); Viewer zeichnet im Layout der Pipe-Seiten (`docs/pipesvg.js`); PNG und SVG zum Herunterladen | 2026-12-06 |
| Bekommt jede Pipe eine DOI? | Nein, die `w3id`-URI genügt; eine DOI nur für das Repo (Zenodo-Release) | 2026-12-06 |
| Workshop auf der deRSE27 zum Playground? | Vorerst nicht | 2026-12-06 |
| Was steht im CAA-Paper? | Zwei Sätze als Ausblick im Absatz „Linked Pipes“ (Doc-Vorschlag 2026-12-06); die Zahlen „1,000 entities“ und „420 chublets“ bleiben, sie beziehen sich auf den Snapshot vom 2. November | 2026-12-06 |

### A5 Was in welchem Chat hochgeladen wird

Immer `PRIMER.md` und ein Bundle des Repos ohne Erzeugtes:

```
robocopy C:\git\LinkedPipes %TEMP%\lp-bundle /E /XD .git __pycache__ node_modules /XF *.pyc && powershell -Command "Compress-Archive -Path $env:TEMP\lp-bundle\* -DestinationPath C:\git\lp-bundle.zip -Force"
```

Für Schritte, die die Demo betreffen (S2): zusätzlich `data/csv/statements.csv` und `data/csv/entities.csv` aus `chublets-wikibase-demo`. Nicht hochladen: `.venv/`, `.git/`, lokale Konfiguration.

### A6 IRI-Landkarte

| Pfad | Inhalt | Ziel des Redirects | Status |
|---|---|---|---|
| `https://w3id.org/linkedpipes/pipe/<id>` | Pipe als Linked Data (HTML, Turtle, JSON-LD) | GitHub Pages `docs/pipe/` und `docs/rdf/` | aktiv, getestet 2026-12-06 |
| `https://w3id.org/linkedpipes/tool/<id>` | Registry-Tool | `docs/tools/` | aktiv, getestet 2026-12-06 |
| `https://w3id.org/linkedpipes/ontology` | Ontologie, 303 je nach Accept-Header | `docs/ontology.html`, `docs/ontology/dfd_lp_ext.ttl` | aktiv, getestet 2026-12-06 |

Offen: eigener Pfad für die Formatliste ist nicht nötig, solange Formate auf Wikidata verweisen.

---

## Teil B — Schrittübersicht

| ID | Schritt | Repo | hängt ab von | Status |
|---|---|---|---|---|
| S0 | Festlegungen: Formate, Prüfung, Papers | – | – | erledigt 2026-12-06 |
| S1 | Inventar: Tools und Datenspeicher aller Pipes mit Formatbedarf | LinkedPipes | – | offen (S2 bis S6 wurden ohne S1 gemacht, nur für die Alligator-Pipe) |
| S2 | Formate und Abhängigkeiten der Alligator-Pipe in den chublets eintragen | chublets-wikibase-demo | S1 | erledigt 2026-12-06 |
| S3 | Ontologie 0.5.0: `lp:canRead`, `lp:canWrite`, `dct:format` am Datenspeicher | LinkedPipes | S0 | erledigt 2026-12-06 |
| S4 | Import erweitern: Formate, Sprache, Lizenz, Abhängigkeiten in die Registry | LinkedPipes | S2, S3 | Formate erledigt 2026-12-06; Sprache, Lizenz, Abhängigkeiten offen |
| S5 | Pipe `alligator` annotieren: `dct:format` an den vier Datenspeichern | LinkedPipes | S3 | erledigt 2026-12-06 |
| S6 | Prüfung auf der Pipe-Seite: SPARQL für Kanten und „Wer kann lesen, was X schreibt?“ | LinkedPipes | S4, S5 | erledigt 2026-12-06 (läuft beim Bauen, nicht im Browser) |
| S7 | Papers: CAA-Ausblick, deRSE26-Abschnitt | CAA, deRSE | S6 | CAA-Ausblick als Doc-Vorschlag 2026-12-06; deRSE26-Abschnitt offen |
| S8 | Läufe als PROV-O-Aktivitäten festhalten (optional) | LinkedPipes | S6 | erledigt 2026-12-06 |
| S9 | Formate der vielen Tools beschaffen: Wikidata-Lookup, Begleitdatei, Vorschlagsskript | LinkedPipes | S4 | erledigt 2026-12-06 |
| S10 | Playground, Viewer im Pipe-Layout, Menü, PNG/SVG-Download | LinkedPipes | S6, S9 | erledigt 2026-12-06 |
| S11 | Von–nach-Suche: Tool-Ketten zwischen zwei Formaten | LinkedPipes | S9 | erledigt 2026-12-06 |
| S12 | SHACL-Shapes, Tests und CI | LinkedPipes | S6 | erledigt 2026-12-06 |
| S13 | Formate füllen: Vorschläge bestätigen, die eigenen Pipes (AAA, Ogham, Samian) annotieren | LinkedPipes | S9, S10 | Werkzeuge erledigt 2026-12-06; IRIs und Bestätigungen (Handarbeit) offen |
| S14 | Ontologie an DCAT / DCAT-AP, PROV-O und CIDOC CRM / CRMdig verankern | LinkedPipes | S6 | erledigt 2026-12-06 |

S9 bis S12 wurden in einem Chat gemacht. S13 ist Handarbeit und wächst mit dem Playground. S1 und S3 sind voneinander unabhängig, beide können vor S2 laufen. S5 braucht nur S3 und kann parallel zu S2 und S4 gemacht werden. S6 braucht alles davor.

---

## Teil C — Die Schritte

## S1 — Inventar der Pipes

**Ziel:** Eine Tabelle, die für jede Pipe jeden Schritt, sein Tool, die Datenspeicher davor und danach und die fehlenden Formatangaben zeigt.

**Uploads:** Standard-Bundle.

Ein Skript `py/inventory.py` liest `docs/rdf/*.ttl` und schreibt `dist/inventory.csv` (Pipe, Schritt, Tool, Wikidata-Item, Chublet vorhanden ja/nein, Eingabe-Speicher, Ausgabe-Speicher, Format bekannt ja/nein). Es ändert nichts an den Pipes.

**Abnahme:** `python py/inventory.py` zweimal hintereinander, `git status` sauber; die Tabelle nennt für `alligator` drei Schritte und vier Speicher; die Zeile je Tool sagt, ob es ein chublet gibt.

## S2 — Formate in den chublets

**Ziel:** Die Tools der Pipe `alligator` tragen P145, P154 und, wo bekannt, P109 in der Demo.

**Uploads:** `data/csv/statements.csv`, `data/csv/entities.csv` der Demo.

Eine `.qs`-Datei in `data/edits/` mit Statements aus dem Wikidata-Dateiformat-Vokabular. Jedes Statement trägt die Quelle (Repository oder Dokumentation). Zeige Flo die Zeilen, bevor sie angewandt werden.

**Abnahme:** `python main.py apply-qs <Datei> --dry-run` läuft; danach `--strict` ohne Warnung; CI der Demo grün; für Alligator liefert eine Abfrage mindestens ein lesbares und ein schreibbares Format.

### Erledigt 2026-12-06

Commit `ac734444` in `n4o-rse/chublets-wikibase-demo`, 85 Tests grün, Arbeitsbaum sauber. Drei `.qs`-Dateien in `data/edits/`:

| Datei | Inhalt |
|---|---|
| `2026-12-06-file-formats.qs` | fünf Format-Items: Q936 comma-separated values (Twin Q935809), Q937 Turtle (Q114409), Q938 HTML (Q8811), Q939 Cypher Query Language (Q16834355), Q940 Alligator file (ohne Twin) |
| `2026-12-06-pipe-formats.qs` | P145/P154 für Alligator (Q359) und AMT (Q358), neues chublet alligator-ca (Q941) mit Repository leiza-rse/alligator-ca, R, liest CSV, schreibt die Alligator-Datei |
| `2026-12-06-amt-reads.qs` | AMT liest Turtle (Q937) |

Zehn Statements mit P145/P154, alle mit der Pipe-Seite auf w3id als Referenz. Was sich beim Anlegen zeigte:

- `apply-qs` legt jedes neue Item als `item` an, eine Klasse „file format" ist damit nicht möglich. Die Prüfung der Demo verlangt P2 für Items und lässt Q3 als Klasse zu.
- P212 (media type) darf wegen des Definitionsbereichs nur an Software stehen. Der Media-Type steht deshalb in der Beschreibung der Format-Items.
- Die Demo hat jetzt 1006 Entitäten und 421 chublets (vorher 420). Das Skript `tools/s2_adjust_demo.py` hat `tests/test_demo.py` und die README angepasst; es kann gelöscht werden.
- Die Zahl der Format-Statements in der Demo ist klein (zehn). Die Prüfung der Pipe wird deshalb nur für die Alligator-Pipe aussagekräftig sein, nicht für die 417 importierten Tools.

## S3 — Ontologie 0.5.0

**Ziel:** `ontology/dfd_lp_ext.ttl` kennt `lp:canRead`, `lp:canWrite` (Domain `rset:Tool`, Range Wikidata-Dateiformat) und erlaubt `dct:format` am `dfd:DataStore`.

Additiv, `lp:CSVDataStore` bleibt. Danach `CHANGELOG.md`, `CITATION.cff` und Version anpassen, Tag `v0.5.0` erst nach Abnahme (gesetzt 2026-12-06).

**Abnahme:** Ontologie lädt in rdflib ohne Fehler; die Ontologie-Seite (`py/build_ontology_page.py`) zeigt die neuen Eigenschaften; `CHANGELOG.md` nennt sie.

### Erledigt 2026-12-06

`ontology/dfd_lp_ext.ttl`: Klasse `lp:FileFormat`, Eigenschaften `lp:canRead` und `lp:canWrite` (Domain `rset:Tool`), `owl:versionInfo "0.5.0"`; `dct:format` am Datenspeicher ist als Kommentar festgehalten (kein eigenes Axiom, `dct:format` wird nicht neu definiert). Die Registry kennt schon die gröberen Eigenschaften `rset:inputFormat`/`rset:outputFormat` mit Kurzcodes (`rset:CSV`, `rset:TTL`, 53 Aussagen in `linkedpipes.ttl`); sie bleiben, die Ontologie verweist darauf. CHANGELOG nennt 0.5.0 als „unreleased“, `CITATION.cff` und Tag `v0.5.0` kommen erst mit dem Release.

## S4 — Import erweitern

**Ziel:** `linkedpipes-chublets.ttl` enthält pro Tool `lp:canRead` und `lp:canWrite` aus P145 und P154, dazu Programmiersprache, Lizenz und Abhängigkeiten, wenn vorhanden.

`py/import_chublets.py` bekommt die zusätzlichen Properties; Einträge ohne Formate bleiben wie bisher.

**Abnahme:** Zwei Läufe hintereinander ohne Änderung; die Zahl der Tools bleibt 417; mindestens die Tools aus S2 tragen Formate.

### Erledigt 2026-12-06

`py/import_chublets.py` schreibt `lp:canRead`/`lp:canWrite` (zehn Aussagen) und fünf `lp:FileFormat`-Knoten, Wikidata-IRI wenn das Format-Item einen Twin hat (P4), sonst das Item der Demo. Neu: Ein Chublet ohne Wikidata-Item wird einem handgepflegten Tool zugeordnet, wenn dessen Repository dort schon als Link steht; so wird `alligator-ca` (Q941) dem Eintrag `K3M9QX7A` zugeordnet und nicht doppelt angelegt. Die Zahl der neuen Tools bleibt 417, verknüpfte vorhandene Tools sind 4 statt 3. Nur Formate; Sprache, Lizenz und Abhängigkeiten (P109) sind noch nicht übernommen.

## S5 — Pipe annotieren

**Ziel:** Die vier Datenspeicher der Pipe `alligator` tragen `dct:format`.

Quelle ist `docs/pipes_txt/*.txt` (daraus erzeugt `py/build_pipes.py` die RDF); nie die erzeugte Turtle-Datei von Hand ändern.

**Abnahme:** `python py/build_pipes.py` zweimal, `git status` sauber; die Turtle-Datei der Pipe zeigt `dct:format` an allen vier Speichern.

### Erledigt 2026-12-06

`docs/pipes_txt/alligator.formats.csv` mit acht Zeilen (counts: CSV; alligatorfile: Alligator-Datei; relations: Turtle, Cypher, CSV; chronology: Turtle, Cypher, HTML). `py/lp_pipes.py` liest die Datei und schreibt `dct:format` an die Speicher. Die JSON-LD-Dateien aller Pipes waren schon vorher nicht reproduzierbar (rdflib sortiert nach Hash); `build_pipes.py` schreibt sie jetzt in fester Reihenfolge, deshalb ändern sich einmalig alle acht Dateien.

## S6 — Prüfung auf der Pipe-Seite

**Ziel:** Auf der Seite der Pipe erscheinen zwei Abfragen: „Passt jede Kante?“ und „Welche Tools können lesen, was dieser Schritt schreibt?“.

SPARQL im Browser, wie auf der Demo-Seite, ohne Server. Eine Kante ist gültig, wenn das Format des Speichers in `lp:canRead` des nächsten und in `lp:canWrite` des vorigen Tools liegt.

**Abnahme:** Für `alligator` ergeben beide Abfragen die erwartete Antwort; eine absichtlich falsch annotierte Kopie der Pipe wird als Verstoß gemeldet.

### Erledigt 2026-12-06

`py/lp_formats.py` enthält die beiden SPARQL-Abfragen (Kanten, Leser) und läuft mit `python py/lp_formats.py`; Ergebnis für die Alligator-Pipe: 6 von 6 Kanten passen. `python py/lp_formats.py --self-test` meldet die absichtlich falsche Kopie (Allen-Relationen nur als HTML) an den zwei betroffenen Kanten. Die Pipe-Seite zeigt Ergebnis und Abfrage, Leser-Tabelle (Alligator → AMT für Turtle, Alligator → alligator-ca für CSV, alligator-ca → Alligator für die Alligator-Datei) und die Formate in der Tabelle der Speicher. **Abweichung vom Beschluss „im Browser“:** Die Abfragen laufen beim Bauen der Seite mit rdflib, nicht im Browser des Besuchers; die Abfrage steht auf der Seite und lässt sich auf `all.ttl` und den Registry-Dateien in jeder SPARQL-Engine ausführen. Eine Ausführung im Browser (Pyodide wie auf der Demo-Seite) ist nicht gemacht.

## S7 — Papers

**Ziel:** Ein Ausblick im CAA-Paper (ein bis zwei Sätze, Wortlimit beachten) und ein Abschnitt in der Endfassung des deRSE26-Papers.

Die Texte entstehen zuerst im Google Doc des jeweiligen Papers (Master) und werden mit `py/gdoc_to_tex.py` übernommen.

**Abnahme:** Das Paper bleibt unter dem Wortlimit; jede Zahl im Text lässt sich aus S6 belegen.

## S8 — Läufe als PROV-O (optional)

**Ziel:** Ein Lauf einer Pipe lässt sich als `prov:Activity` mit Eingabe- und Ausgabespeichern beschreiben.

Erst nach S6 entscheiden, ob das für die Papers gebraucht wird.

### Erledigt 2026-12-06

- Ontologie 0.7.0: `lp:Run` (Unterklasse von `prov:Activity` und `crmdig:D10`). `py/lp_pipes.py`: `load_runs()` liest `docs/pipes_txt/<id>.runs.csv` (`step`, `started`, `ended`, `software`), `add_runs()` schreibt `crm:P33`, `prov:used`/`prov:generated`, `crmdig:L10`/`L11`/`L23`, die Zeiten. SHACL: `RunShape`. Drei Tests.
- Beschluss (2026-12-06): Es gibt **keine** Laufdatei für die veröffentlichten Pipes, solange kein Lauf mit Zeit und Software wirklich aufgezeichnet wurde. **Überholt am 2026-12-07:** Für `alligator` gibt es jetzt drei aufgezeichnete Läufe; das D10-Kästchen im Paperbild (Abbildung 4) ist deshalb durchgezogen und heißt „Run of alligator-engine“. Sobald ein echter Lauf von alligator-engine vorliegt (Zeit, Version), eine Zeile in `docs/pipes_txt/alligator.runs.csv`.

### Erledigt 2026-12-07

- `py/record_run.py PIPE STEP [--software IRI] [--cwd DIR] -- BEFEHL`: führt den Befehl aus, misst die Zeit (UTC) und schreibt die Zeile nur bei Exit-Code 0; Datenspeicher, unbekannte Schritte und Software ohne IRI werden abgelehnt. Acht Tests (`tests/test_record_run.py`), 28 insgesamt.
- Die Kette ist laut Briefing von Flo (2026-12-07): alligator-ca 0.1.0 (Version-DOI 10.5281/zenodo.24950476) → `*.agt` → alligator-engine 0.16.0 (10.5281/zenodo.24950493, Phase `alligator`) → `<ds>_amt.ttl` → amt-engine (Phase `amt`, Commit dd076da362f0a64154a49ac963057144fd3c6c9d). Stolperstelle: die Phase `ca` schreibt `output/<ds>/<ds>_ca.agt`, `alligator` liest aber `data/<ds>/<ds>.agt`; die Datei muss von Hand kopiert werden.
- Registry und Pipe-Text zeigen auf die neuen Repositories (`alpaca-fair-framework/*`); der Eintrag `alligator-py` heißt jetzt `alligator-engine` (auch in `data/format_suggestions.csv`).

## S9 — Formate beschaffen

**Ziel:** Mehr Tools wissen, welche Dateiformate sie lesen und schreiben, ohne dass jedes chublet von Hand ergänzt werden muss.

**Abnahme:** `python py/import_formats.py` und `python py/suggest_formats.py` laufen zweimal hintereinander ohne Änderung (`git status` sauber); eine bestätigte Zeile erscheint in `linkedpipes-formats.ttl`.

### Erledigt 2026-12-06

- Lookup `py`-frei (einmaliges Skript, Windows): `P1072` = „readable file format“, `P1073` = „writable file format“ bestätigt. Von den 16 Tools mit Wikidata-Item (6 chublets, 13 handgepflegte, Überschneidung eingerechnet) hat nur Recogito eine Aussage: liest TEI/XML (Q124622467). Der Massenimport aus Wikidata entfällt.
- Recogito liest Klartext (`data/tool_formats.csv`): von Flo bestätigt 2026-12-06; der Speicher der Jules-Verne-Pipe heißt jetzt `booktext`.
- `data/tool_formats.csv` (tool, direction, format, label) mit der Recogito-Zeile; `py/import_formats.py` erzeugt `linkedpipes-formats.ttl`, `lp_pipes.load_registry()` liest sie mit. Das Recogito-Chublet existiert in der Demo nicht, deshalb kein Demo-Patch.
- `py/suggest_formats.py`: rät aus Name und Beschreibung (Formatnamen im Text, dazu Plattform-Hinweise wie QGIS) und schreibt `data/format_suggestions.csv` (Spalten tool, name, direction, label, format, confidence, evidence, status). Ergebnis auf dem Stand 2026-12-06: 53 Vorschläge für 24 Tools von 417, überwiegend QGIS-Hinweise. Nichts davon gilt, bis `status` = `yes` gesetzt ist. Ein neuer Lauf behält Handeingaben.
- `py/lookup_format_iris.py` (Netz, läuft bei Flo): schlägt Wikidata-Items für Formatnamen ohne IRI vor.
- Pipe-Texte können ein Tool jetzt über die Registry-Kennung nennen (`tool:K3M9QX7A` im Label); `lp_pipes.match_tools` findet es so auch ohne Wikidata-Item.

## S10 — Playground, Viewer, Menü

**Ziel:** Wer die chublets-Bibliothek nutzt, baut im Browser eine Pipe aus Tools, sieht, ob die Formate passen, und nimmt Text und Formate mit.

**Abnahme:** `node tests/playground_dom.js` (jsdom): Alligator-Beispiel 6 von 6 passend, eine falsche Kopie meldet 2 Verstöße, eine Route CSV nach Turtle lässt sich übernehmen und passt.

### Erledigt 2026-12-06

- `docs/playground.html`, `playground.js`, `lpcheck.js`, generiert `playground-data.js` (alle Tools mit Formaten, Formate, alle Pipes als Modell; `py/lp_playground.py`). Export: Pipe-Text, `.formats.csv`, Tool-Formate; Links zum Vorschlagen auf GitHub.
- Der Viewer zeichnet jetzt mit `docs/pipesvg.js` im Layout der Pipe-Seiten (kein flowchart.js, Raphael mehr); Test: die JavaScript-Grafik gleicht der Python-Grafik bei allen 8 Pipes (bis auf `.0` bei Zahlen). Download als SVG und PNG (`docs/svgdownload.js`, PNG im Browser über ein Canvas), auch unter den Grafiken der Pipe-Seiten.
- Ein Menü auf jeder Seite (`py/lp_menu.py`); die Seiten `index.html`, `viewer.html`, `playground.html` bekommen es beim Bauen an den Marken `<!--menu-->` eingesetzt.

## S11 — Von–nach-Suche

**Ziel:** „Ich habe CSV und will Turtle“: Ketten von Tools, deren Formate aneinander anschließen.

**Abnahme:** `python py/lp_route.py CSV Turtle` und die Suche im Playground liefern dieselben Ketten.

### Erledigt 2026-12-06

`py/lp_route.py` (Breitensuche, höchstens 4 Schritte, kein Format doppelt); gleicher Algorithmus in `docs/lpcheck.js`. Heutiger Stand: 4 Tools kennen Formate, Weg CSV → alligator-ca → Alligator-Datei → Alligator → Turtle (ein Treffer). Mehr Wege brauchen mehr Formate (S13).

## S12 — SHACL, Tests, CI

**Ziel:** Fehler in Pipes und Registry fallen bei jedem Push auf.

**Abnahme:** `.github/workflows/check.yml` läuft grün; `python py/lp_validate.py --self-test` meldet absichtlich falsche Daten.

### Erledigt 2026-12-06

`ontology/shapes.ttl` (Pipe, Schritt, Datenspeicher, Tool, Format), `py/lp_validate.py` (pyshacl; Daten: `docs/rdf/all.ttl`, Registries, Ontologie; Selbsttest findet 3 eingebaute Fehler). `tests/test_lp.py` (12 Tests: Formate, Wege, Importdatei, Vorschläge, JavaScript gegen Python) und `tests/playground_dom.js`. Die CI baut alles neu und verlangt, dass `git status` danach sauber ist. Datenspeicher-Formate sind in den Pipe-Graphen jetzt als `lp:FileFormat` getypt.

## S13 — Formate füllen

**Ziel:** Die Prüfung und die Suche tragen, weil genug Tools und Speicher Formate haben.

Vorgehen: `python py/suggest_formats.py`, die Datei `data/format_suggestions.csv` durchgehen (`status` `yes` oder `no`, `direction` und `format` ergänzen, IRIs mit `py/lookup_format_iris.py` suchen), `python py/import_formats.py`; die eigenen Pipes (AAA, Ogham, Samian) mit `.formats.csv` annotieren, am besten im Playground.

**Abnahme:** Mindestens drei Pipes haben Formate an allen Speichern; die Prüfung meldet dort keine Verstöße.

### Erledigt 2026-12-06 (Werkzeuge)

- `data/formats.csv` ist das Vokabular (Label, Regex, IRI, Notiz); `py/suggest_formats.py` liest daraus und übersetzt zusätzlich die alten Registry-Codes (`rset:inputFormat` / `outputFormat`, Vertrauen `legacy`) in Vorschläge: 91 Vorschläge für 36 Tools. Das Skript bestätigt nie selbst; nur `status=yes` zählt.
- `py/annotate_pipes.py` liest die Formate aus den Speicher-Beschriftungen (zum Beispiel „Allen relations (TTL, Cypher, CSV)“) und schreibt `docs/pipes_txt/<id>.formats.csv`; neu: AAA, alligator_legacy, ogham_recogito_qgis, oghamciic, oghamcisp, samianresearch. Nur im Fluss genannte Knoten ohne eigene Beschriftung werden übersprungen.
- Es fehlen IRIs für GeoJSON, PDF, PNG, SQL und Klartext. Nächster Schritt von Hand: `python py/lookup_format_iris.py`, IRIs in `data/formats.csv` eintragen, `annotate_pipes.py` und `suggest_formats.py` neu laufen lassen, Vorschläge in `data/format_suggestions.csv` bestätigen.

### Erledigt 2026-12-07

- IRIs für DOT (Q900927), LAS point cloud (Q27441566), OBJ (Q2119595) in `data/formats.csv`; QR code image bleibt ohne IRI (nur der Typ Barcode Q12203 existiert).
- `py/decide_formats.py` (idempotent) trägt die Entscheidungen aus den READMEs von sieben QGIS-Plugins ein: ja für Shapefile (ArchaeoAstroInsight, ede_interpolation liest) und LAS (OpenLidarToolbox liest), nein für GeoJSON/GeoPackage/Shapefile bei den übrigen; ergänzt in `data/tool_formats.csv`: ArchaeoAstroInsight liest LAS und schreibt CSV, ede_interpolation schreibt CSV und GeoTIFF. Ergebnis: alle 21 Zeilen entschieden, neun Format-Aussagen.
- Offen: SPARQLing Unicorn (Lese-/Schreibrichtung für GeoJSON/Shapefile unklar), sechs ungelesene Tools (QGIS-topographic-networks, ArkGrid, ArkSpatial, QSaurus, QSKOS, QGIS-scripts), Shapefile-Richtung bei Tachy2GIS_arch, Recogito/CSV (Handtest).

## S14 — Top-Anker: DCAT / DCAT-AP, PROV-O, CIDOC CRM / CRMdig

**Ziel:** Die Ontologie hängt an drei bekannten Modellen, damit Pipes in Datenportalen (DCAT-AP), in Provenienzwerkzeugen (PROV-O) und im CIDOC-CRM-Umfeld (NFDI4Objects) gefunden werden.

Festlegung: keine Imports (zu groß), sondern Unterklassen-Axiome und `skos:relatedMatch`; Tabelle im Kopf von `ontology/dfd_lp_ext.ttl`. Pipe = `prov:Plan`, `dcat:Dataset`, `crmdig:D1`, `crm:E29` (Beschluss Flo 2026-12-06: eine Pipe ist ein Datensatz und damit ein digitales Objekt); Schritt = `prov:Agent`, `crm:E29` (Lauf: `crmdig:D10`, nur `relatedMatch`); Speicher = `prov:Entity`, `dcat:Dataset`, `crmdig:D1`; Dateiformat = `dct:MediaTypeOrExtent`, `crm:E55`; Tool (`rset:Tool`) = `prov:SoftwareAgent`, `crmdig:D14`; `lp:PipeCatalogue` = `dcat:Catalog`, `prov:Collection`. Die Instanzdaten tragen die Typen ausdrücklich (kein Reasoner nötig), dazu `dct:title`, `dct:description`, `dct:identifier`; `docs/rdf/all.ttl` enthält den Katalog (`dcat:dataset` auf alle Pipes). Neue SHACL-Shapes in `ontology/shapes.ttl`. Ontologie-Version 0.6.0.

**Abnahme:** `python py/lp_validate.py` meldet „conforms“, zwei Läufe von `build_pipes.py` ändern nichts, `python -m unittest discover -s tests` besteht (17 Tests).

---

## Teil D — Offene Punkte

- (erledigt 2026-12-06, S10) Prüfung im Browser: JavaScript statt Pyodide.
- Alligator wird als Software (Q74004218) und als Repository-Eintrag (alligator-engine, früher alligator-py) geführt, ebenso AMT (amt-engine); die Formate hängen am Chublet und gelten nur für den Software-Eintrag. Die Prüfung zählt beide Einträge eines Schritts zusammen.
- Die übrigen Pipes (AAA, Ogham, Samian Research …) haben keine Formate; S1 (Inventar) würde zeigen, welche Tools und Speicher dafür fehlen.
- Wikidata-Items für weitere Formate (GeoPackage, GeoJSON, Shapefile …): mit `py/lookup_format_iris.py` suchen und von Hand auswählen; bisher gibt es CSV, Turtle, HTML, JSON-LD, TEI/XML.
- Vorschläge aus `py/suggest_formats.py` sind schwach (53 für 24 von 417 Tools, vor allem QGIS-Hinweise). Reicht das als Anschub, oder braucht es eine bessere Quelle (README der Repositories, GitHub-Themen)?
- (erledigt 2026-12-06) Neue Pipes aus dem Playground: jede Datei in `docs/pipes_txt/` wird gebaut; Titel und Beschreibung stehen in den Kommentarzeilen `# title:` und `# description:` (sonst gilt der Dateiname).
- (erledigt 2026-12-07) CRMdig: Die drei Läufe der Alligator-Pipe sind aufgezeichnet (`alligator.runs.csv`, `py/record_run.py`): alligator-ca 0.1.0, alligator-engine 0.16.0 (Tag `v0.16.0`, Commit c94e2a9) und amt-engine (Commit dd076da), Datensatz `lpdemo`. Hinweis: Die Installation von `.[amt]` hat rdflib 7.1.1 auf 7.6.0 angehoben (pyshacl); die Engine pinnt 7.1.1. Ob das die Ausgabe verändert, ist ungeprüft.
- PNG-Download und Playground sind nur im Browser getestet (jsdom, nicht echter Chrome); die Schrift Fira Sans fehlt im PNG, weil ein SVG als Bild keine Webschriften lädt.
- Tools ohne chublet (CRAN-Pakete, Web-Dienste): Reicht ein Registry-Eintrag mit Formaten ohne chublet, oder muss zuerst ein chublet angelegt werden?
- Versionen: Formate können sich je Version eines Tools ändern. Wie bilden wir das ab, ohne das Modell zu überladen?
- Aufrufhilfe (Kommandozeile, API): sinnvoll als Aussage im chublet oder zu viel für diese Runde?
- LinkedPipes-DOI: Release `v0.5.2` mit Zenodo-Integration; ORCID und Affiliation von Homburg stehen in `CITATION.cff` (2026-12-06). Offen: die DOI von v0.5.2 in `references.bib` und `CITATION.cff` eintragen. Für 2021 bleibt die Kurzfassung 10.5281/zenodo.5795629 das Zitat (Beschluss 2026-12-06); die Folien 5781274 und 5795628 werden nicht zitiert.
- Klasse „file format" in der Demo: `apply-qs` legt nur Items an, keine Klassen. Eine Klasse kommt nur über den Importer oder das Pack. Bis dahin sind die Formate Instanzen von Q3 und über P145/P154 auffindbar.
- Media-Type als Statement: P212 hat in der Demo den Definitionsbereich Software (Q100). Soll er an Format-Items stehen, muss der Definitionsbereich erweitert werden (Änderung am Modell der Demo).
- Demo-Tests prüfen feste Zahlen (421 chublets, 1006 Entitäten). Jeder weitere Eintrag verschiebt sie; dann `tests/test_demo.py` anpassen.
- Prüfen, ob die Zahl 420 chublets im CAA- oder deRSE-Text, in Abbildungen oder in `paper_numbers.py` steht (jetzt 421).
