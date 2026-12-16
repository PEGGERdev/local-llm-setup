# ADR-0009: Prüfung durch unabhängigen Prüfer, Code-Prüfungen vor LLM-Urteil, Eval-Set aus echten Aufgaben

- Status: vorgeschlagen
- Datum: 2026-12-16

## Kontext
Karte a05 kennt das Prüfer-Muster schon ("bekommt nur Ziel + Ergebnis"). MAST zählt fehlende oder falsche Prüfung zu den häufigsten Fehlerursachen (zusammen 17,3 %), und viele Prüfer prüfen nur oberflächlich (kompiliert es?).

## Optionen
1. **Selbstprüfung** durch den Umsetzer. Billig, aber er sieht seinen eigenen Weg und bestätigt ihn.
2. **Nur LLM-Richter.** Flexibel, aber nicht reproduzierbar und mit bekannten Verzerrungen (Position, Länge, Eigenlob).
3. **Gestuft:** Code-Prüfungen (Tests, Build, Schema) zuerst, dann Ziel-Prüfung gegen das Abnahmekriterium, dann Rubrik. Prüfer mit frischem Kontext und anderem Modell. Dazu ein Eval-Set für den Harness selbst.

## Entscheidung
Option 3. Prüfbericht als JSON mit Beleg pro Kriterium und MAST-Kategorie bei Fehlschlag. Eval-Set: 20 echte Aufgaben, je 3 Läufe, Kennzahlen Bestehensquote, `pass^3`, Tokens, Eskalationen. Jede 5. Aufgabe lese ich selbst.

## Gründe
- Anthropic: Code-Prüfer sind schnell und reproduzierbar, Modell-Richter für Offenes, Mensch zum Kalibrieren. 20-50 Aufgaben aus echten Fehlschlägen reichen am Anfang.
- MAST: Ein Prüfschritt auf das eigentliche Ziel brachte +15,6 %.
- Zheng et al.: Vertauschen der Reihenfolge und Referenzantworten reduzieren Richter-Fehler.

## Folgen
- Abnahmekriterien müssen vor der Umsetzung messbar formuliert sein, sonst kann der Prüfer nichts prüfen. Das wird im Ablauf erzwungen (Schritt "Planen").
- Ein falsch urteilender Prüfer bleibt möglich. Stichproben durch mich bleiben Pflicht.
