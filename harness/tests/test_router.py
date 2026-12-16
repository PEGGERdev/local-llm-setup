import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, ".."))
import router  # noqa: E402
from vertrag import pruefe  # noqa: E402

with open(router.SCHEMA_PFAD, encoding="utf-8") as f:
    SCHEMA = json.load(f)


class Index(unittest.TestCase):
    def test_lies_index(self):
        zeilen, immer = router.lies_index(router.STANDARD_INDEX)
        self.assertIn("a01-start", immer)
        self.assertIn("a03-fertig-und-uebergabe", immer)
        alle = {k for _, ks in zeilen for k in ks}
        self.assertIn("t01-testen-vorgehen", alle)
        self.assertIn("o01-rollen", alle)


class Rueckfall(unittest.TestCase):
    def test_bugfix(self):
        r = router.route("Bugfix: Test für Login schlägt fehl, bitte beheben", ohne_modell=True)
        self.assertEqual(pruefe(SCHEMA, r), [])
        self.assertIn("t01-testen-vorgehen", r["karten"])
        self.assertEqual(r["risiko"], "hoch")
        self.assertIn("pruefer", r["rollen"])
        self.assertEqual(r["karten"][:2], ["a01-start", "a03-fertig-und-uebergabe"])

    def test_frage_ist_klein(self):
        r = router.route("Was macht das lokale LLM Skript?", ohne_modell=True)
        self.assertEqual(r["aufwand"], "S")
        self.assertFalse(r["aenderung"])
        self.assertNotIn("umsetzer", r["rollen"])

    def test_recherche(self):
        r = router.route("Recherchiere und vergleiche Quellen zu mehreren Agenten parallel", ohne_modell=True)
        self.assertIn("rechercheur", r["rollen"])
        self.assertIn("a05-agenten-parallel", r["karten"])

    def test_ollama_aus_faellt_zurueck(self):
        with mock.patch.dict(os.environ, {"OLLAMA_HOST": "http://127.0.0.1:9"}):
            r = router.route("Pakete updaten")
        self.assertEqual(r["quelle"], "schluesselwort")
        self.assertEqual(r["risiko"], "mittel")


class Modell(unittest.TestCase):
    def test_erfundene_karten_werden_verworfen(self):
        falsch = {"karten": ["x99-erfunden", "t01-testen-vorgehen"], "aufwand": "M", "risiko": "niedrig",
                  "aenderung": True, "rollen": ["umsetzer"], "begruendung": "b"}
        with mock.patch.object(router, "modell_route", return_value=falsch):
            r = router.route("egal")
        self.assertEqual(r["quelle"], "modell")
        self.assertNotIn("x99-erfunden", r["karten"])
        self.assertIn("t01-testen-vorgehen", r["karten"])
        self.assertEqual(r["rollen"][0], "orchestrator")
        self.assertIn("pruefer", r["rollen"])  # Änderung ohne Prüfer gibt es nicht

    def test_ungueltiges_modell_ergebnis(self):
        with mock.patch.object(router, "modell_route", return_value={"aufwand": "XXL"}):
            r = router.route("Bugfix im Test")
        self.assertEqual(r["quelle"], "schluesselwort")


class Lauf(unittest.TestCase):
    def test_neuer_lauf(self):
        basis = tempfile.mkdtemp()
        try:
            r = router.route("Grösse prüfen", ohne_modell=True)
            o = router.neuer_lauf(basis, "Grösse prüfen", r)
            for name in ("aufgabe.md", "route.json", "ledger.md", "auftraege", "berichte"):
                self.assertTrue(os.path.exists(os.path.join(o, name)), name)
            self.assertTrue(o.endswith("groesse-pruefen"))
            self.assertNotEqual(router.neuer_lauf(basis, "Grösse prüfen", r), o)
        finally:
            shutil.rmtree(basis)


if __name__ == "__main__":
    unittest.main()
