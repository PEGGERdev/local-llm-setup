# 09 Rollen und Ablauf

Ziel: mehrere Agenten so einsetzen, dass niemand seine eigene Arbeit abnimmt. Das ist die kleine Fassung für das lokale Modell mit opencode. Die ausführliche mit Quellen, Wächter-Hook und Tests für Claude Code steht in [orchestrierung.md](orchestrierung.md).

## Grundregeln
1. Eine Rolle pro Agent.
2. Nur der Entwickler ändert Code. Koordinator und Prüfer schreiben nichts, auch nicht ins Board.
3. Nie zwei Agenten gleichzeitig an denselben Dateien.
4. Jede Übergabe nutzt das Format unten, jede Rückgabe endet mit einem Status.
5. Nach zwei gescheiterten Runden am selben Paket: stoppen und den Menschen fragen.

## Rollen
| Rolle | Aufgabe | Schreibt | Modell |
|---|---|---|---|
| [`koordinator`](../vorlagen/agents/koordinator.md) | Lesen, Auftrag in kleine Pakete teilen, jede Aufgabe an genau einen Agenten geben | nichts | Denken an |
| [`planer`](../vorlagen/agents/planer.md) | Paket beschreiben: Ziel, Pfade, Abnahme, Prüfbefehl; Board führen | `BOARD.md`, `docs/plan/` | Denken an |
| [`entwickler`](../vorlagen/agents/entwickler.md) | Paket umsetzen, Prüfbefehl ausführen | genannte Pfade, Status der eigenen Karte | Denken an |
| [`kritiker`](../vorlagen/agents/kritiker.md) | Plan oder Änderung gegen das Ziel prüfen | nichts | Denken an |
| [`sicherheit`](../vorlagen/agents/sicherheit.md) | Angriffsfläche prüfen: Login, Daten, Zahlungen, Schlüssel, LLM | nichts | Denken an |
| [`rechercheur`](../vorlagen/agents/rechercheur.md) | Fakten mit Fundstelle finden | nichts | schnell |
| Blindtest | Ergebnis ohne Vorwissen benutzen und berichten | Bericht | Mensch oder frische Sitzung |

## Ablauf je Aufgabe
Der Koordinator lässt vor jeder Umsetzung den Planer die Karte anlegen.

| Aufgabe | Reihenfolge |
|---|---|
| Neue Funktion | planer → kritiker (Plan) → entwickler → kritiker (Änderung) → Blindtest |
| Fehler beheben | rechercheur (Stelle finden) → entwickler (nachstellen, Test erst rot, dann grün) → kritiker |
| Umbau ohne neues Verhalten | planer → entwickler (kleine Schritte) → kritiker |
| Frage | rechercheur |
| Login, Daten, Zahlungen, LLM berührt | zusätzlich sicherheit vor der Freigabe |
| Tippfehler, Umbenennen | planer (Karte) → entwickler, Prüfbefehl bleibt Pflicht |

Liegt der Fehler im Ziel, geht es zurück zum Planer. Liegt er in der Umsetzung, zurück zum Entwickler. Danach prüft der Kritiker erneut.

## Übergabe
```text
Paket: <ID> <Name>
Ziel (beobachtbar): <was danach messbar anders ist>
Quellen: <höchstens 5 Dateien oder Abschnitte>
Schreibpfade: <erlaubte Dateien oder Ordner>
Abnahme: <Eingabe -> erwartetes Ergebnis>
Prüfbefehl: <Befehl>
Offen/Annahmen: <oder "keine">
```
Ein Subagent startet ohne Vorwissen. Was nicht in der Übergabe steht, weiss er nicht.

## Rückgabe
```text
Paket: <ID> | Status: freigegeben | Überarbeitung nötig | blockiert
Ergebnis: <1 bis 3 Sätze>
Nachweis: <Befehl und Kern der Ausgabe>
Befunde: <je: Situation, Abweichung, Auswirkung, Vorschlag>
Nächster: <Rolle>
```

## Board
Eine Datei `BOARD.md` im Projekt mit den Spalten **Backlog → Bereit → In Arbeit → Prüfung → Erledigt**, dazu **Blockiert**. Höchstens eine Karte pro Rolle in "In Arbeit". Erst Karte verschieben, dann arbeiten. "Erledigt" nur mit Nachweis. Der Planer führt das Board und trägt auch die Ergebnisse der nur lesenden Agenten ein.

## Schritt 1: Team in ein Projekt legen
- **Ziel:** alle sechs Agenten und ein leeres Board im Projekt.
- **Befehl** (Ordner `local-llm-setup`):
```powershell
$p = "<PFAD-ZU-DEINEM-PROJEKT>"
New-Item -ItemType Directory -Force "$p\.opencode\agents" | Out-Null
Copy-Item vorlagen\agents\*.md "$p\.opencode\agents\"
if (-not (Test-Path "$p\BOARD.md")) { Copy-Item vorlagen\BOARD.md "$p\BOARD.md" }
powershell -ExecutionPolicy Bypass -File .\skripte\start-opencode.ps1 -Ordner $p
```
  Das Team in **allen** Projekten nutzen: die sechs Dateien stattdessen nach `$env:USERPROFILE\.config\opencode\agents\` kopieren, `BOARD.md` weiterhin je Projekt.
- **Erwartet:** Die Oberfläche öffnet sich. Mit Tab erscheint `koordinator`.
- **Prüfen:** Mit Tab `koordinator` wählen und einen kleinen Auftrag geben, z. B. "Ergänze im README einen Abschnitt Installation". Danach steht eine Karte in `BOARD.md` (vom Planer), und das README ist ergänzt (vom Entwickler). Vor Befehlen fragt opencode nach; lies die Rückfrage und erlaube nur, was zur Karte passt.
- **Zurück:** `/exit`, dann die sechs Dateien und `BOARD.md` löschen.

## Schritt 2: Wenn der Koordinator nicht weitergibt
- **Ziel:** Das Paket läuft trotzdem durch alle Rollen.
- **Befehl** (in der opencode-Oberfläche, nur die Rollen, die noch fehlen):
```text
@planer Lege eine Karte in BOARD.md an: <AUFTRAG>
@entwickler Setze Karte <ID> aus BOARD.md um und führe den Prüfbefehl aus.
@kritiker Prüfe das Ergebnis von Karte <ID> gegen ihre Abnahme. Nur Ziel und Ergebnis, nicht den Lösungsweg.
```
- **Erwartet:** je eine Rückgabe im Format oben.
- **Prüfen:** `git diff` im Projekt zeigt nur `BOARD.md` und die Pfade aus der Karte. Dann selbst committen; der Entwickler tut das nicht.
- **Zurück:** `git restore <DATEI>` im Projekt (vor dem Commit).

**Warum der Koordinator nichts schreiben darf:** In den ersten Tests (2026-12-18, `qwen36`) wollte er das README selbst ändern und nach der Ablehnung per Shell schreiben. Jetzt hat er `edit: deny`, und in der Shell gehen nur fünf feste Git-Lesebefehle. Auch die eingebauten Agenten `general` und `explore` sind für ihn gesperrt, weil sie Schreibrechte oder eine Shell haben.

**Was danach im Test passierte:** Der Koordinator schrieb nichts. Der Planer legte die Karte an, der Entwickler ergänzte das README. Mit `-Frage` gestartet, endet der Ablauf aber oft beim Prüfbefehl, weil dort niemand Rückfragen beantworten kann: Das Team deshalb in der Oberfläche benutzen. **Ergebnis trotzdem selbst prüfen:** In einem Test beschrieb der Entwickler eine Funktion, die es im Code nicht gab, und der Kritiker gab das frei. Seither muss er jede Behauptung mit einer Fundstelle belegen. Mit diesem Fall neu geprüft (11 Läufe ohne Bediener): 5-mal abgelehnt, 6-mal ohne Urteil abgebrochen, weil er einen Testbefehl starten wollte, nie freigegeben. Kein Urteil heisst nicht freigegeben. Ob das Team bessere Ergebnisse liefert als ein einzelner Agent, ist nicht gemessen [ungeprüft].

## Prüfen
Jedes erledigte Paket hat einen Nachweis (Befehl und Ausgabe), und der Nachweis stammt nicht nur vom Entwickler.

Weiter mit: [10 Fehlerbehebung](10-fehlerbehebung.md)
