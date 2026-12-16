# Kontext-Karten für KI-Agenten aufbauen

Für wen: Du arbeitest mit Claude Code, Cursor, OpenCode, Codex oder ähnlichen Agenten und hast Regeln, die in mehreren Projekten gelten sollen.

Ergebnis: Der Agent liest pro Aufgabe nur die passenden Regeln, typischerweise 3 bis 6 KB statt alles.

## Schritt 1: Regeln einsammeln
Sammle alle Regeln, die du deinen Agenten heute gibst: aus `CLAUDE.md`, `AGENTS.md`, Notizen, wiederkehrenden Korrekturen im Chat. Eine Regel pro Zeile.

## Schritt 2: Nach Aufgabe gruppieren, nicht nach Thema
Frage bei jeder Regel: *Bei welcher Aufgabe braucht der Agent das?* (Bugfix, neue Datei, UI, Push, Security vor Livegang ...). Daraus entstehen die Karten.

## Schritt 3: Karten schreiben
Regeln für jede Karte:
- Ein Thema, Dateiname mit Kürzel (`t01-testen-vorgehen.md`).
- Höchstens ca. 1 KB. Wird es länger, teilen.
- Imperativ, kurze Sätze, keine Begründungsprosa. ("Bugfix: erst Fehler reproduzieren, dann gleiche Prüfung grün.")
- Konkrete Beispiele schlagen abstrakte Regeln.
- Unsicheres mit `[ungeprüft]` markieren.

## Schritt 4: Zwei Pflichtkarten
Bestimme, was *immer* gilt. Bei mir: "Start einer Aufgabe" (Ziel + messbares Kriterium) und "Fertig erst mit Beweis". Halte diese zusammen unter 2 KB.

## Schritt 5: INDEX.md als Routing-Tabelle
```md
# INDEX (zuerst lesen, dann NUR passende Karten laden)
Immer: a01-start, a03-fertig-und-uebergabe.

| Aufgabe | Karten |
|---|---|
| Bugfix | t01-testen-vorgehen |
| Tests schreiben | t01-testen-vorgehen, t02-testmatrix |
```
Die linke Spalte in den Worten formulieren, in denen Aufgaben gestellt werden.

## Schritt 6: Einstieg für den Agenten
In `AGENTS.md` bzw. `CLAUDE.md` des Projekts:
```md
Lies zuerst <pfad>/INDEX.md und lade NUR die Karten, die zur Aufgabe passen.
Lokale Projektregeln schlagen die Karten.
```

## Schritt 7: Messen
```bash
wc -c INDEX.md karten/a01*.md karten/a03*.md karten/t01*.md
```
Vergleiche mit der Summe aller Regeln. Notiere beide Zahlen.

## Schritt 8: Pflegen
- Neue Regel → passende Karte oder neue Karte + Zeile im Index.
- Jede Regel nur an einer Stelle. Sonst verlinken.
- Falsche Regel löschen, nicht auskommentieren.
- Wenn du den Agenten im Chat korrigierst: Kerngedanke als Regel in die zuständige Karte.

## Typische Fehler
- Karten nach Thema statt nach Aufgabe schneiden → der Agent weiss nicht, welche er braucht.
- Index zu fein (50 Zeilen) → der Index selbst wird zur Langfassung.
- Alte Dokumente löschen, auf die noch Projekte verweisen. Lieber behalten und als "nur bei Unklarheit" kennzeichnen.

Beispiel: [beispiele/kontext-karten/](../beispiele/kontext-karten/)
