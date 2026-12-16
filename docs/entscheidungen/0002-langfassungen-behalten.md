# ADR-0002: Langfassungen nicht löschen

- Status: angenommen
- Datum: 2026-12-16

## Kontext
Nach der Umstellung auf Karten (ADR-0001) lagen die alten Langfassungen noch da. Rund 20 Projekte verweisen in ihren `AGENTS.md`/`CLAUDE.md` auf diese Dateien.

## Optionen
1. **Löschen.** Sauber, aber alle Verweise brechen. Agenten in diesen Projekten fänden ihre Regeln nicht mehr.
2. **Durch Weiterleitungen ersetzen.** Jede Langfassung wird zu einem Einzeiler "siehe INDEX.md". Bricht nichts, aber Details, die (noch) in keiner Karte stehen, gingen verloren.
3. **Behalten als Nachschlagewerk "nur bei Unklarheit".** Index und Karten sind der Normalweg; die Langfassung wird nur bei Unklarheit gelesen.

## Entscheidung
Option 3.

## Gründe
Kein Projekt bricht, und kein Wissen geht verloren. Der Normalweg ist trotzdem der schlanke.

## Folgen
- Doppelte Pflege: Regeländerungen müssen in Karte und Langfassung nachgezogen werden. Steht als Pflegeregel im Index.
- Später möglich: Projekte schrittweise auf den Index umstellen, dann Option 2.
