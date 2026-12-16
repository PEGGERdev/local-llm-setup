# ADR-0001: Kleine Karten + Routing-Tabelle statt langer Regeldokumente

- Status: angenommen
- Datum: 2026-12-16

## Kontext
Agenten lasen pro Aufgabe ganze Regeldokumente. Ziel: höchstens ca. 6 KB Regeltext pro typischer Aufgabe, ohne nötige Regeln zu verlieren.

## Optionen
1. **Eine gekürzte Gesamtdatei.** Einfach, aber jede Aufgabe lädt trotzdem alles. Wächst mit der Zeit wieder.
2. **Vektor-Suche (RAG) über die Regeln.** Lädt automatisch Passendes, braucht aber Infrastruktur (Embeddings, Index) und ist schwer nachvollziehbar: Man sieht nicht, warum eine Regel geladen wurde oder fehlt.
3. **Agent fasst die Regeln pro Aufgabe selbst zusammen.** Kostet bei jeder Aufgabe zuerst den vollen Kontext und kann beim Zusammenfassen Regeln verfälschen.
4. **Kleine Karten + `INDEX.md` als Routing-Tabelle.** Der Agent liest den Index (2,5 KB) und lädt dann gezielt 1 bis 4 Karten.

## Entscheidung
Option 4.

## Gründe
- Funktioniert mit jedem Agenten, der Dateien lesen kann. Keine Infrastruktur.
- Nachvollziehbar: Die Tabelle zeigt, welche Regeln für welche Aufgabe gelten.
- Kleine Karten zwingen zu knappen, eindeutigen Regeln.
- Gemessen: ca. 5 KB statt ca. 38 KB pro Aufgabe.

## Folgen
- Neue Regel: in die passende Karte (Imperativ, max. 2 Zeilen) oder neue Karte ≤ 1 KB plus Zeile im Index.
- Risiko: falsche Zeile gewählt → Regel fehlt. Abgemildert durch zwei Pflichtkarten und Querverweise.
