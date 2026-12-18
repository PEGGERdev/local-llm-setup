# 09 Rollen und Ablauf

Ziel: mehrere Agenten so einsetzen, dass niemand seine eigene Arbeit abnimmt. Das ist die kleine Fassung für das lokale Modell mit opencode. Die ausführliche mit Quellen, Wächter-Hook und Tests für Claude Code steht in [orchestrierung.md](orchestrierung.md).

## Grundregeln
1. Eine Rolle pro Agent.
2. Nur der Entwickler ändert Code. Prüfer lesen nur.
3. Nie zwei Agenten gleichzeitig an denselben Dateien.
4. Jede Übergabe nutzt das Format unten, jede Rückgabe endet mit einem Status.
5. Nach zwei gescheiterten Runden am selben Paket: stoppen und den Menschen fragen.

## Rollen
| Rolle | Aufgabe | Schreibt | Modell |
|---|---|---|---|
| [`koordinator`](../vorlagen/agents/koordinator.md) | Auftrag in kleine Pakete teilen, verteilen, Board führen | `BOARD.md` | Denken an |
| [`planer`](../vorlagen/agents/planer.md) | Paket beschreiben: Ziel, Pfade, Abnahme, Prüfbefehl | `docs/plan/` | Denken an |
| [`entwickler`](../vorlagen/agents/entwickler.md) | Paket umsetzen, Prüfbefehl ausführen | nur genannte Pfade | Denken an |
| [`kritiker`](../vorlagen/agents/kritiker.md) | Plan oder Änderung gegen das Ziel prüfen | nichts | Denken an |
| [`sicherheit`](../vorlagen/agents/sicherheit.md) | Angriffsfläche prüfen: Login, Daten, Zahlungen, Schlüssel, LLM | nichts | Denken an |
| [`rechercheur`](../vorlagen/agents/rechercheur.md) | Fakten mit Fundstelle finden | nichts | schnell |
| Blindtest | Ergebnis ohne Vorwissen benutzen und berichten | Bericht | Mensch oder frische Sitzung |

## Ablauf je Aufgabe
| Aufgabe | Reihenfolge |
|---|---|
| Neue Funktion | planer → kritiker (Plan) → entwickler → kritiker (Änderung) → Blindtest |
| Fehler beheben | rechercheur (Stelle finden) → entwickler (nachstellen, Test erst rot, dann grün) → kritiker |
| Umbau ohne neues Verhalten | planer → entwickler (kleine Schritte) → kritiker |
| Frage | rechercheur |
| Login, Daten, Zahlungen, LLM berührt | zusätzlich sicherheit vor der Freigabe |
| Tippfehler, Umbenennen | entwickler allein, Prüfbefehl bleibt Pflicht |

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
Eine Datei `BOARD.md` im Projekt mit den Spalten **Backlog → Bereit → In Arbeit → Prüfung → Erledigt**, dazu **Blockiert**. Höchstens eine Karte pro Rolle in "In Arbeit". Erst Karte verschieben, dann arbeiten. "Erledigt" nur mit Nachweis.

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
- **Erwartet:** Die Oberfläche öffnet sich. Mit Tab erscheint `koordinator`.
- **Prüfen:** Mit Tab `koordinator` wählen und einen kleinen Auftrag geben, z. B. "Ergänze im README einen Abschnitt Installation". Danach steht eine Karte in `BOARD.md`. Ist das README noch unverändert: weiter mit Schritt 2. Ist es schon geändert, hat der Koordinator den Entwickler selbst gerufen: in Schritt 2 nur die Kritiker-Zeile nehmen.
- **Zurück:** `/exit`, dann die sechs Dateien und `BOARD.md` löschen.

## Schritt 2: Pakete weitergeben
- **Ziel:** Der Entwickler setzt die Karte um, der Kritiker prüft.
- **Befehl** (in der opencode-Oberfläche, nacheinander):
```text
@entwickler Setze Karte <ID> aus BOARD.md um und führe den Prüfbefehl aus.
@kritiker Prüfe das Ergebnis von Karte <ID> gegen ihre Abnahme. Nur Ziel und Ergebnis, nicht den Lösungsweg.
```
- **Erwartet:** je eine Rückgabe im Format oben. Vor Befehlen fragt opencode nach.
- **Prüfen:** `git diff` im Projekt zeigt nur die Pfade aus der Karte. Dann selbst committen; der Entwickler tut das nicht.
- **Zurück:** `git restore <DATEI>` im Projekt (vor dem Commit).

**Was im Test passierte (2026-12-18, `qwen36`):** Der Koordinator legte die Karte an, gab sie aber nicht von selbst weiter. Er versuchte zuerst, das README selbst zu ändern; die Rechte in seiner Datei verhinderten das. Deshalb gibst du die Pakete mit `@name` selbst weiter und verlässt dich nicht auf automatische Verteilung. Ob das Team bessere Ergebnisse liefert als ein einzelner Agent, ist nicht gemessen [ungeprüft].

## Prüfen
Jedes erledigte Paket hat einen Nachweis (Befehl und Ausgabe), und der Nachweis stammt nicht nur vom Entwickler.

Weiter mit: [10 Fehlerbehebung](10-fehlerbehebung.md)
