# Fallstudie 1: Kontext-Karten für KI-Agenten

## Ausgangslage

Ich arbeite an rund 20 Projekten mit KI-Agenten (Claude Code, OpenCode). Gemeinsame Regeln (Arbeitsweise, Tests, Security, Git) lagen in langen Markdown-Dateien. Jeder Agent las zu Beginn einer Aufgabe ganze Dokumente, obwohl er meist nur zwei oder drei Regeln brauchte.

Folgen:
- Viel Kontext pro Aufgabe verbraucht, bevor überhaupt gearbeitet wird.
- Wichtige Regeln gingen in langen Texten unter ("lost in the middle").
- Regeln standen teils doppelt und widersprachen sich.

## Ziel und Kriterium

Ziel: Ein Agent lädt nur die Regeln, die zur Aufgabe passen.
Kriterium: höchstens ca. 6 KB Regeltext pro typischer Aufgabe, ohne dass eine nötige Regel fehlt. Keine bestehende Verlinkung aus den Projekten darf brechen.

## Vorgehen

1. **Bestand sichten.** Alle Regeln aus den Langfassungen gesammelt und nach Aufgabentyp gruppiert (Start, Tests, Frontend, Security, Git, ...).
2. **Optionen bewerten.** Siehe [ADR-0001](../entscheidungen/0001-karten-statt-langdokumente.md). Verworfen: eine gekürzte Gesamtdatei, Vektor-Suche (RAG), automatische Zusammenfassung pro Aufgabe.
3. **Format festlegen.** Jede Karte: ein Thema, Imperativ, höchstens ca. 1 KB, keine Prosa. Dazu eine `INDEX.md` als Routing-Tabelle "Aufgabe → Karten".
4. **Pflichtkarten.** Zwei Karten gelten immer (Start einer Aufgabe, Fertig erst mit Beweis). Alles andere nur nach Tabelle.
5. **Einstieg.** Eine `AGENTS.md` mit fünf Zeilen verweist auf `INDEX.md`. Projektregeln schlagen globale Karten.
6. **Altbestand behalten.** Die Langfassungen blieben bestehen, weil Projekte darauf verlinken. Siehe [ADR-0002](../entscheidungen/0002-langfassungen-behalten.md).
7. **Unsicheres Wissen markieren.** Ein Teil der Regeln stammt aus Kurzvideos. Solche Punkte tragen `[ungeprüft]` und sind Kandidaten, keine Fakten.

## Messung

Gemessen mit `wc -c` an den echten Dateien (Bytes, UTF-8; 1 KB = 1000 Bytes):

| Was | Grösse |
|---|---|
| Alle 49 Karten zusammen | 35,6 KB (35 607 Bytes) |
| `INDEX.md` | 2,5 KB (2 454 Bytes) |
| Typische Aufgabe "Bugfix mit Tests": INDEX + 2 Pflichtkarten + 2 Testkarten | 5,9 KB (5 863 Bytes) |
| Typische Aufgabe "Lokales LLM": INDEX + 2 Pflichtkarten + 1 Karte | 4,8 KB (4 811 Bytes) |

Statt 38,1 KB (Index + alle Karten) liest ein Agent also 4,8 bis 5,9 KB, das ist **6,5- bis 7,9-mal weniger**. Bytes sind dabei ein Näherungswert für Tokens; die Tokenzahl hängt vom Modell ab und wurde nicht separat gezählt. Gegenüber dem früheren Zustand, in dem zusätzlich lange Prosa-Leitfäden geladen wurden, ist der Unterschied grösser; diesen Ausgangswert habe ich aber nicht sauber gemessen und nenne deshalb keine Zahl dafür.

## Grenzen und offene Punkte

- **Routing-Fehler:** Wenn der Agent die falsche Zeile in der Tabelle wählt, fehlt ihm eine Regel. Gegenmittel: Pflichtkarten und Querverweise zwischen Karten. Systematisch gemessen habe ich die Trefferquote nicht.
- **Pflegeaufwand:** Jede Regeländerung muss in Karte und gegebenenfalls Langfassung nachgezogen werden. Das sind die bewussten Kosten von ADR-0002.
- **Qualitätseffekt nicht belegt:** Weniger Kontext ist gemessen. Dass Agenten dadurch bessere Ergebnisse liefern, ist mein Eindruck, kein Messwert.

## Zum Nachbauen

[anleitung/01-kontext-karten-aufbauen.md](../../anleitung/01-kontext-karten-aufbauen.md) und der Auszug in [beispiele/kontext-karten/](../../beispiele/kontext-karten/).
