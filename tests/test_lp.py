"""Tests of the Linked Pipes tools:  python -m unittest discover -s tests   (from the repository root; needs rdflib, pyshacl and, for the
JavaScript side, node). The registry data and docs/ must be built first (python py/build_pipes.py)."""
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "py"))

import import_formats as IF          # noqa: E402
import lp_formats as F               # noqa: E402
import lp_pipes as L                 # noqa: E402
import lp_route as R                 # noqa: E402
import suggest_formats as S          # noqa: E402
import annotate_pipes as AP          # noqa: E402

CSV_IRI, TTL_IRI = str(L.WD["Q935809"]), str(L.WD["Q114409"])
NODE = shutil.which("node")


def js(*args):
    out = subprocess.run([NODE, str(ROOT / "tests" / "roundtrip.js"), *args], capture_output=True, text=True, check=True, encoding="utf8")
    return json.loads(out.stdout)


def verdicts_py(g):
    return sorted((r["step"].rsplit("/", 1)[-1], r["direction"], r["store"].rsplit("/", 1)[-1], r["verdict"]) for r in F.edges(g))


def verdicts_js(rows):
    return sorted((r["step"], r["direction"], r["store"], r["verdict"]) for r in rows)


class Registry(unittest.TestCase):
    def test_formats_of_the_alligator_pipe_fit(self):
        rows = F.edges(F.graph_for("alligator", L.load_registry()))
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(r["verdict"] == "fits" for r in rows), rows)

    def test_self_test_reports_a_wrong_copy(self):
        self.assertEqual(F.main(["--self-test"]), 0)

    def test_route_csv_to_turtle(self):
        reg = L.load_registry()
        rs = R.routes(R.tool_formats(reg), {CSV_IRI}, {TTL_IRI})
        self.assertTrue(rs)
        names = [R.tool_formats(reg)[t]["name"] for t, _, _ in rs[0]]
        self.assertEqual(names, ["alligator-ca", "Alligator"])

    def test_recogito_reads_tei(self):
        reg = L.load_registry()
        self.assertIn((L.TOOL["7FGCEY65"], L.LP.canRead, L.WD["Q124622467"]), reg)


class ToolFormatFile(unittest.TestCase):
    def test_rows_are_checked(self):
        reg = L.load_registry()
        g, problems = IF.build([{"tool": "7FGCEY65", "direction": "writes", "format": TTL_IRI, "label": "Turtle"},
                                {"tool": "NOSUCHID", "direction": "reads", "format": TTL_IRI, "label": ""},
                                {"tool": "Q74692524", "direction": "both", "format": TTL_IRI, "label": ""},
                                {"tool": "7FGCEY65", "direction": "reads", "format": "Turtle", "label": ""}], reg)
        self.assertEqual(len(problems), 3)
        self.assertEqual(len(list(g.subject_objects(L.LP.canWrite))), 1)

    def test_only_confirmed_suggestions_count(self):
        tmp = ROOT / "data" / "_test_suggestions.csv"
        try:
            tmp.write_text("tool,name,direction,label,format,confidence,evidence,status\n"
                           f"P8T2WD5C,x,writes,Turtle,{TTL_IRI},mention,e,yes\nP8T2WD5C,x,reads,CSV,{CSV_IRI},mention,e,\n", encoding="utf8")
            rows = IF.read_rows(suggestions=tmp)
            self.assertEqual([(r["tool"], r["direction"]) for r in rows if r["tool"] == "P8T2WD5C"], [("P8T2WD5C", "writes")])
        finally:
            tmp.unlink(missing_ok=True)


class Suggestions(unittest.TestCase):
    def test_direction_from_the_verbs(self):
        m = re.search("Turtle", "Reads CSV and writes Turtle."); self.assertEqual(S.direction_of("Reads CSV and writes Turtle.", m), "writes")
        m = re.search("CSV", "Reads CSV and writes Turtle."); self.assertEqual(S.direction_of("Reads CSV and writes Turtle.", m), "reads")
        m = re.search("PDF", "A PDF tool."); self.assertEqual(S.direction_of("A PDF tool.", m), "unclear")

    def test_merge_keeps_what_a_person_entered(self):
        old = [{"tool": "A", "label": "Turtle", "status": "yes", "format": TTL_IRI, "direction": "writes", "name": "a"},
               {"tool": "B", "label": "PDF", "status": "no", "format": "", "direction": "reads", "name": "b"}]
        new = [{"tool": "A", "label": "Turtle", "status": "", "format": "", "direction": "unclear", "name": "a"}]
        merged = {(r["tool"], r["label"]): r for r in S.merge(new, old)}
        self.assertEqual(merged[("A", "Turtle")]["status"], "yes"); self.assertEqual(merged[("A", "Turtle")]["direction"], "writes")
        self.assertIn(("B", "PDF"), merged)                      # a decided line stays even when the guess is gone


class TopAnchors(unittest.TestCase):
    def test_ontology_is_aligned_with_dcat_prov_and_crm(self):
        from rdflib import Graph, RDFS
        o = Graph().parse(ROOT / "ontology" / "dfd_lp_ext.ttl", format="turtle")
        sup = lambda c: set(o.objects(c, RDFS.subClassOf))
        self.assertTrue({L.PROV.Plan, L.DCAT.Dataset, L.CRMDIG.D1_Digital_Object, L.CRM.E29_Design_or_Procedure} <= sup(L.LP.LinkedPipe))
        self.assertTrue({L.DCAT.Dataset, L.CRMDIG.D1_Digital_Object} <= sup(L.DFD.DataStore))
        self.assertIn(L.CRMDIG.D14_Software, sup(L.RSET.Tool))
        self.assertIn(L.DCAT.Catalog, sup(L.LP.PipeCatalogue))

    def test_pipe_data_carries_the_anchors(self):
        from rdflib import RDF
        p = L.parse("t", "a=>subroutine: Data (CSV)|data\nb=>subroutine: Step|script\na->b\n")
        g = L.to_graph(p, L.load_registry())
        pipe = L.PIPE["t"]
        for t in (L.PROV.Plan, L.DCAT.Dataset, L.CRMDIG.D1_Digital_Object, L.CRM.E29_Design_or_Procedure):
            self.assertIn((pipe, RDF.type, t), g)
        self.assertIn((L.PIPE["t/a"], RDF.type, L.DCAT.Dataset), g)
        c = L.catalogue(["t"])
        self.assertIn((L.PIPE["t"], None, None) and (None, L.DCAT.dataset, pipe), c)


class Runs(unittest.TestCase):
    TXT = "a=>subroutine: Data (CSV)|data\nb=>inputoutput: Step|script\nc=>subroutine: Result|data\na->b->c\n"

    def test_recorded_run_is_a_prov_activity_and_a_crmdig_execution(self):
        from rdflib import RDF, Literal, XSD
        p = L.parse("t", self.TXT)
        sw = "http://www.wikidata.org/entity/Q74004218"
        g = L.to_graph(p, L.load_registry(), runs=[{"step": "b", "started": "2026-12-06T10:00:00", "ended": "2026-12-06T10:01:00", "software": sw}])
        run, step = L.PIPE["t/run/1"], L.PIPE["t/b"]
        for t in (L.LP.Run, L.PROV.Activity, L.CRMDIG.D10_Software_Execution):
            self.assertIn((run, RDF.type, t), g)
        self.assertIn((run, L.CRM.P33_used_specific_technique, step), g)
        self.assertIn((run, L.CRMDIG.L10_had_input, L.PIPE["t/a"]), g)
        self.assertIn((run, L.CRMDIG.L11_had_output, L.PIPE["t/c"]), g)
        self.assertIn((run, L.PROV.startedAtTime, Literal("2026-12-06T10:00:00", datatype=XSD.dateTime)), g)
        self.assertIn((run, L.CRMDIG.L23_used_software_or_firmware, L.URIRef(sw)), g)

    def test_no_file_no_run_and_a_store_is_no_step(self):
        p = L.parse("t", self.TXT)
        self.assertFalse(list(L.to_graph(p, L.load_registry(), runs=[]).subjects(L.RDF.type, L.LP.Run)))
        L.to_graph(p, L.load_registry(), runs=[{"step": "a"}])
        self.assertTrue(any("not a step" in w for w in p.warnings))

    def test_published_pipes_record_no_invented_runs(self):
        for f in (L.ROOT / "docs" / "pipes_txt").glob("*.runs.csv"):
            self.assertTrue(f.read_text(encoding="utf8").strip().startswith("step"), f.name)


class Vocabulary(unittest.TestCase):
    def test_old_registry_codes_become_suggestions(self):
        rows = S.suggestions(L.load_registry())
        legacy = {(r["tool"], r["direction"], r["label"]) for r in rows if r["confidence"] == "legacy"}
        self.assertIn(("7FGCEY65", "reads", "JPEG"), legacy)          # Recogito: inputFormat JPG in the old registry
        self.assertIn(("7FGCEY65", "writes", "Turtle"), legacy)       # outputFormat TTL
        self.assertTrue(all(r["status"] == "" for r in rows), "nothing is confirmed by the script")

    def test_store_labels_name_formats(self):
        vocab = S.vocabulary()
        p = L.parse("t", "a=>subroutine: Allen relations (TTL, Cypher, CSV)|data\nb=>subroutine: Alligator file (.agt)|data\nc=>subroutine: Scan (QR code)|data\n")
        found, missing = AP.store_formats(p, vocab)
        self.assertEqual(sorted(f for s, f in found if s == "a"), sorted([str(L.WD["Q114409"]), str(L.WD["Q16834355"]), str(L.WD["Q935809"])]))
        self.assertEqual([s for s, _ in found if s == "b"], ["b"])
        self.assertIn("QR code image", missing)                                  # named, but the vocabulary has no IRI yet

    def test_a_pipe_file_with_a_title_joins_the_site(self):
        f = ROOT / "docs" / "pipes_txt" / "_testpipe.txt"
        try:
            f.write_text("# title: A test pipe\n# description: only for the test -> not a flow\na=>subroutine: Data (CSV)|data\n", encoding="utf8")
            L.discover()
            self.assertEqual(L.PIPES["_testpipe"][0], "A test pipe")
            self.assertEqual(list(L.parse("_testpipe", f.read_text(encoding="utf8")).nodes), ["a"])    # comment lines are no flow
        finally:
            f.unlink(missing_ok=True); L.PIPES.pop("_testpipe", None)


@unittest.skipUnless(NODE, "node is not installed")
class JavaScriptSide(unittest.TestCase):
    def test_same_verdicts_as_the_sparql_check(self):
        for pid in ("alligator",):
            g = F.graph_for(pid, L.load_registry())
            self.assertEqual(verdicts_js(js("check", pid)), verdicts_py(g))

    def test_same_routes(self):
        reg = L.load_registry()
        py = R.routes(R.tool_formats(reg), {CSV_IRI}, {TTL_IRI}, 4, 20)
        j = js("route", CSV_IRI, TTL_IRI)
        self.assertEqual([[(t.rsplit("/", 1)[-1], a, b) for t, a, b in c] for c in py], [[(s["tool"], s["from"], s["to"]) for s in c] for c in j])

    def test_pipe_built_from_a_route_is_read_back_the_same(self):
        built = js("built", CSV_IRI, TTL_IRI)
        reg = L.load_registry()
        p = L.parse("built", built["text"])
        g = L.to_graph(p, reg)
        for r in csv.DictReader(io.StringIO(built["csv"])):
            g.add((L.URIRef(f"{L.PIPE['built']}/{r['store']}"), L.DCTERMS.format, L.URIRef(r["format"])))
        self.assertEqual(verdicts_py(g + reg), verdicts_js(built["verdicts"]))
        self.assertTrue(all(v[3] == "fits" for v in verdicts_py(g + reg)))

    def test_same_graphic_as_the_python_one(self):
        norm = lambda s: re.sub(r"(\d+)\.0(?!\d)", r"\1", s)
        for pid, d in js("svg").items():
            self.assertEqual(norm(d["js"]), norm(d["py"]), pid)


if __name__ == "__main__":
    unittest.main()
