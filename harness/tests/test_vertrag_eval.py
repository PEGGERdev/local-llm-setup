import json
import os
import sys
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, ".."))
sys.path.insert(0, os.path.join(HIER, "..", "eval"))
from vertrag import pruefe  # noqa: E402
from auswerten import auswerten  # noqa: E402

with open(os.path.join(HIER, "..", "vertraege", "pruefbericht.schema.json"), encoding="utf-8") as f:
    PRUEF = json.load(f)


class Pruefbericht(unittest.TestCase):
    def test_gueltig(self):
        b = {"bestanden": False, "kriterien": [{"kriterium": "Test grün", "erfuellt": False, "beleg": "1 failed"}],
             "ausgefuehrte_pruefungen": [{"kommando": "npm test", "soll": "0 failed", "ist": "1 failed"}],
             "mast_kategorie": "pruefung", "befund": "Randfall leere Liste fehlt"}
        self.assertEqual(pruefe(PRUEF, b), [])

    def test_ohne_kriterium_ungueltig(self):
        b = {"bestanden": True, "kriterien": [], "ausgefuehrte_pruefungen": [], "befund": "passt"}
        self.assertTrue(pruefe(PRUEF, b))

    def test_falsche_mast_kategorie(self):
        b = {"bestanden": True, "kriterien": [{"kriterium": "k", "erfuellt": True, "beleg": "b"}],
             "ausgefuehrte_pruefungen": [], "befund": "", "mast_kategorie": "sonstwas"}
        self.assertTrue(pruefe(PRUEF, b))


class Eval(unittest.TestCase):
    def test_pass_hoch_k(self):
        zeilen = [
            {"aufgabe": "e01", "bestanden": True, "tokens": 100},
            {"aufgabe": "e01", "bestanden": True, "tokens": 100},
            {"aufgabe": "e02", "bestanden": True, "tokens": 100},
            {"aufgabe": "e02", "bestanden": False, "tokens": 300, "mast": "pruefung", "eskaliert": True},
        ]
        tabelle, summe = auswerten(zeilen)
        self.assertTrue(tabelle[0]["pass_hoch_k"])
        self.assertFalse(tabelle[1]["pass_hoch_k"])
        self.assertAlmostEqual(summe["quote_gesamt"], 0.75)
        self.assertAlmostEqual(summe["pass_hoch_k_anteil"], 0.5)
        self.assertEqual(summe["eskalationen"], 1)
        self.assertEqual(summe["fehler_nach_mast"], {"pruefung": 1})


if __name__ == "__main__":
    unittest.main()
