"""Wertet Eval-Läufe aus.

Eingabe: JSONL, eine Zeile pro Lauf:
  {"aufgabe": "e01", "bestanden": true, "tokens": 41000, "eskaliert": false,
   "waechter_blockaden": 0, "mast": null}
mast: null | "spezifikation" | "abstimmung" | "pruefung"

Aufruf: python harness/eval/auswerten.py ergebnisse.jsonl
Gibt pro Aufgabe Bestehensquote und pass^k aus, dazu Summen.
"""
import collections
import json
import sys


def auswerten(zeilen):
    pro = collections.defaultdict(list)
    for z in zeilen:
        pro[z["aufgabe"]].append(z)
    tabelle = []
    for aufgabe in sorted(pro):
        laeufe = pro[aufgabe]
        ok = sum(1 for l in laeufe if l["bestanden"])
        tabelle.append({
            "aufgabe": aufgabe,
            "laeufe": len(laeufe),
            "bestanden": ok,
            "quote": ok / len(laeufe),
            "pass_hoch_k": ok == len(laeufe),
        })
    alle = [z for l in pro.values() for z in l]
    mast = collections.Counter(z.get("mast") for z in alle if not z["bestanden"])
    summe = {
        "aufgaben": len(pro),
        "laeufe": len(alle),
        "quote_gesamt": sum(z["bestanden"] for z in alle) / len(alle) if alle else 0.0,
        "pass_hoch_k_anteil": sum(t["pass_hoch_k"] for t in tabelle) / len(tabelle) if tabelle else 0.0,
        "tokens_mittel": sum(z.get("tokens", 0) for z in alle) / len(alle) if alle else 0.0,
        "eskalationen": sum(1 for z in alle if z.get("eskaliert")),
        "waechter_blockaden": sum(z.get("waechter_blockaden", 0) for z in alle),
        "fehler_nach_mast": {str(k): v for k, v in mast.items()},
    }
    return tabelle, summe


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        zeilen = [json.loads(z) for z in f if z.strip()]
    tabelle, summe = auswerten(zeilen)
    print("| Aufgabe | Läufe | bestanden | Quote | pass^k |")
    print("|---|---|---|---|---|")
    for t in tabelle:
        print(f"| {t['aufgabe']} | {t['laeufe']} | {t['bestanden']} | {t['quote']:.0%} | {'ja' if t['pass_hoch_k'] else 'nein'} |")
    print()
    print(json.dumps(summe, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
