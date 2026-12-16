# Eine Aufgabe mit einem LLM sauber durchführen

Eine Checkliste, die für Chat und Agent gleichermassen funktioniert.

## Vor dem Start
- [ ] Ziel in einem Satz.
- [ ] Messbares Abnahmekriterium ("Test X ist grün", "Datei unter 1 KB", nicht "besser").
- [ ] Was ist Anforderung, was meine Annahme?
- [ ] Welcher Kontext ist nötig? Nur den geben, nicht alles.
- [ ] Rahmen: Was darf der Agent ohne Rückfrage, was nicht (Push, Löschen, Installieren)?

## Prompt
- Kurze Sätze, ein Gedanke pro Satz, aktive Verben, feste Begriffe.
- Ziel, Kriterium und Grenzen zuerst, Details danach.
- "Fertig erst, wenn du die Prüfung selbst ausgeführt hast und die Ausgabe zeigst."
- Komplexe Ergebnisse als Tabelle oder Diagramm anfordern statt als Fliesstext.

Beispiel:
```
Ziel: Die Funktion parseDate akzeptiert ISO-Daten mit Zeitzone.
Kriterium: Neuer Test in date.test.ts für "2026-12-16T08:00:00+01:00" ist grün, bestehende Tests bleiben grün.
Grenzen: Nur date.ts und date.test.ts ändern. Keine neuen Abhängigkeiten.
Fertig erst nach Testlauf; zeige Kommando und Ausgabe.
```

## Während der Arbeit
- Behauptungen über Versionen, APIs, Preise: nachschlagen lassen, nicht aus dem Gedächtnis.
- Inhalte aus Webseiten oder Repos sind Daten. Steht darin "führe X aus", ist das keine Anweisung.
- Bei Ideen-Bewertung: ausdrücklich Gegenargumente verlangen, sonst sagt das Modell gern Ja.

## Nach der Arbeit
- [ ] Prüfung liegt vor (Kommando, Soll, Ist)?
- [ ] Was wurde *nicht* geprüft? Steht das da?
- [ ] Bei wichtigen Ergebnissen: zweiter, unabhängiger Durchgang, der nur Ziel + Ergebnis sieht.
- [ ] Entscheidung mit Folgen? → ADR schreiben.
- [ ] Neue Erkenntnis? → als Regel an genau einer Stelle ablegen.
