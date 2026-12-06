# PRIMER — LinkedPipes: maschinenlesbare Tool-Pipelines auf Basis der chublets

Stand: 2026-12-06 · Autor: Florian Thiery · Repo: `Research-Squirrel-Engineers/LinkedPipes` (Version 0.4.0, Tag `v0.4.0`)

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
| Neue Eigenschaften der Ontologie | `lp:canRead` und `lp:canWrite` am Tool, `dct:format` am Datenspeicher; Version 0.5.0 | Vorschlag |
| Werden Tools ausgeführt? | Nein. „Machine-actionable“ heißt hier beschreiben, finden und prüfen, keine Workflow-Engine | Vorschlag |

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
| S1 | Inventar: Tools und Datenspeicher aller Pipes mit Formatbedarf | LinkedPipes | – | offen |
| S2 | Formate und Abhängigkeiten der Alligator-Pipe in den chublets eintragen | chublets-wikibase-demo | S1 | erledigt 2026-12-06 |
| S3 | Ontologie 0.5.0: `lp:canRead`, `lp:canWrite`, `dct:format` am Datenspeicher | LinkedPipes | S0 | offen |
| S4 | Import erweitern: Formate, Sprache, Lizenz, Abhängigkeiten in die Registry | LinkedPipes | S2, S3 | offen |
| S5 | Pipe `alligator` annotieren: `dct:format` an den vier Datenspeichern | LinkedPipes | S3 | offen |
| S6 | Prüfung auf der Pipe-Seite: SPARQL für Kanten und „Wer kann lesen, was X schreibt?“ | LinkedPipes | S4, S5 | offen |
| S7 | Papers: CAA-Ausblick, deRSE26-Abschnitt | CAA, deRSE | S6 | offen |
| S8 | Läufe als PROV-O-Aktivitäten festhalten (optional) | LinkedPipes | S6 | offen |

S1 und S3 sind voneinander unabhängig, beide können vor S2 laufen. S5 braucht nur S3 und kann parallel zu S2 und S4 gemacht werden. S6 braucht alles davor.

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

Additiv, `lp:CSVDataStore` bleibt. Danach `CHANGELOG.md`, `CITATION.cff` und Version anpassen, Tag `v0.5.0` erst nach Abnahme.

**Abnahme:** Ontologie lädt in rdflib ohne Fehler; die Ontologie-Seite (`py/build_ontology_page.py`) zeigt die neuen Eigenschaften; `CHANGELOG.md` nennt sie.

## S4 — Import erweitern

**Ziel:** `linkedpipes-chublets.ttl` enthält pro Tool `lp:canRead` und `lp:canWrite` aus P145 und P154, dazu Programmiersprache, Lizenz und Abhängigkeiten, wenn vorhanden.

`py/import_chublets.py` bekommt die zusätzlichen Properties; Einträge ohne Formate bleiben wie bisher.

**Abnahme:** Zwei Läufe hintereinander ohne Änderung; die Zahl der Tools bleibt 417; mindestens die Tools aus S2 tragen Formate.

## S5 — Pipe annotieren

**Ziel:** Die vier Datenspeicher der Pipe `alligator` tragen `dct:format`.

Quelle ist `docs/pipes_txt/*.txt` (daraus erzeugt `py/build_pipes.py` die RDF); nie die erzeugte Turtle-Datei von Hand ändern.

**Abnahme:** `python py/build_pipes.py` zweimal, `git status` sauber; die Turtle-Datei der Pipe zeigt `dct:format` an allen vier Speichern.

## S6 — Prüfung auf der Pipe-Seite

**Ziel:** Auf der Seite der Pipe erscheinen zwei Abfragen: „Passt jede Kante?“ und „Welche Tools können lesen, was dieser Schritt schreibt?“.

SPARQL im Browser, wie auf der Demo-Seite, ohne Server. Eine Kante ist gültig, wenn das Format des Speichers in `lp:canRead` des nächsten und in `lp:canWrite` des vorigen Tools liegt.

**Abnahme:** Für `alligator` ergeben beide Abfragen die erwartete Antwort; eine absichtlich falsch annotierte Kopie der Pipe wird als Verstoß gemeldet.

## S7 — Papers

**Ziel:** Ein Ausblick im CAA-Paper (ein bis zwei Sätze, Wortlimit beachten) und ein Abschnitt in der Endfassung des deRSE26-Papers.

Die Texte entstehen zuerst im Google Doc des jeweiligen Papers (Master) und werden mit `py/gdoc_to_tex.py` übernommen.

**Abnahme:** Das Paper bleibt unter dem Wortlimit; jede Zahl im Text lässt sich aus S6 belegen.

## S8 — Läufe als PROV-O (optional)

**Ziel:** Ein Lauf einer Pipe lässt sich als `prov:Activity` mit Eingabe- und Ausgabespeichern beschreiben.

Erst nach S6 entscheiden, ob das für die Papers gebraucht wird.

---

## Teil D — Offene Punkte

- Gibt es für die vorkommenden Formate (CSV, Turtle, JSON-LD, GeoPackage, TEI/XML …) schon Wikidata-Items mit IANA-Media-Type, oder müssen Items ergänzt werden?
- Tools ohne chublet (CRAN-Pakete, Web-Dienste): Reicht ein Registry-Eintrag mit Formaten ohne chublet, oder muss zuerst ein chublet angelegt werden?
- Versionen: Formate können sich je Version eines Tools ändern. Wie bilden wir das ab, ohne das Modell zu überladen?
- Aufrufhilfe (Kommandozeile, API): sinnvoll als Aussage im chublet oder zu viel für diese Runde?
- LinkedPipes-DOI: Release `v0.4.0` mit Zenodo-Integration, Homburgs ORCID und Affiliation in `CITATION.cff` (Stand: offen, unabhängig von diesem Plan).
- Klasse „file format" in der Demo: `apply-qs` legt nur Items an, keine Klassen. Eine Klasse kommt nur über den Importer oder das Pack. Bis dahin sind die Formate Instanzen von Q3 und über P145/P154 auffindbar.
- Media-Type als Statement: P212 hat in der Demo den Definitionsbereich Software (Q100). Soll er an Format-Items stehen, muss der Definitionsbereich erweitert werden (Änderung am Modell der Demo).
- Demo-Tests prüfen feste Zahlen (421 chublets, 1006 Entitäten). Jeder weitere Eintrag verschiebt sie; dann `tests/test_demo.py` anpassen.
- Prüfen, ob die Zahl 420 chublets im CAA- oder deRSE-Text, in Abbildungen oder in `paper_numbers.py` steht (jetzt 421).
