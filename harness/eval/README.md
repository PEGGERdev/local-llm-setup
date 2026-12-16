# Eval-Set für den Harness

Ziel: messen, ob der Harness besser ist als ein einzelner Agent mit Karten, und Rückschritte erkennen.

## Aufgaben (`aufgaben.jsonl`)
Eine Zeile pro Aufgabe: `id`, `aufgabe`, `stufe`, `kriterium` (messbar), `pruefung` (`code`, `code+ziel`, `rubrik`), `referenz` (falls es eine richtige Antwort gibt). Vorlage: [aufgaben.beispiel.jsonl](aufgaben.beispiel.jsonl).

- 20 Aufgaben aus echter Arbeit, bevorzugt aus Fällen, in denen ein Agent danebenlag.
- Gemischt: Fragen (S), kleine Änderungen (S), Recherche (M), Umbau (L).
- Kriterium vor dem ersten Lauf festlegen, danach nicht mehr ändern.

## Laufen lassen
Jede Aufgabe 3-mal mit Harness, 3-mal ohne (nur Karten). Pro Lauf eine Zeile in `ergebnisse.jsonl`:

```json
{"aufgabe": "e01", "variante": "harness", "bestanden": true, "tokens": 41000, "eskaliert": false, "waechter_blockaden": 0, "mast": null}
```

`bestanden` kommt aus `pruefung-N.json` des Laufs. Tokens aus der Claude-Code-Statistik der Sitzung.

## Auswerten
```
python harness/eval/auswerten.py ergebnisse.jsonl
```
Gibt pro Aufgabe Quote und `pass^k` (alle k Läufe bestanden) aus, dazu Tokens, Eskalationen, Wächter-Blockaden und Fehlschläge nach MAST-Kategorie. Für den Vergleich die Datei nach `variante` filtern.

## Regeln
- Jedes 5. Transkript selbst lesen. Ein Prüfer, der falsch urteilt, fällt nur so auf.
- Bestandene Aufgaben bleiben als Regressions-Set. Nach jeder Änderung an Rollen, Karten oder Wächter erneut laufen lassen.
- Rolle auf kleineres Modell setzen nur, wenn ihre Aufgaben damit gleich gut bestehen (ADR-0008).
