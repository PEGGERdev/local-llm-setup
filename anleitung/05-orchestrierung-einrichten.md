# Orchestrierung mit Rollen einrichten (Claude Code)

Voraussetzung: Claude Code, Python 3.9+, ein Projekt mit Git. Optional Ollama für den lokalen Router. Hintergrund: [docs/orchestrierung.md](../docs/orchestrierung.md).

## 1. Dateien ins Projekt kopieren
```
<projekt>/
  harness/                  ganzer Ordner aus diesem Repo
  .claude/agents/           Inhalt von harness/agents/
  .claude/settings.json     aus harness/settings.beispiel.json (mit bestehender zusammenführen)
```
PowerShell:
```powershell
Copy-Item -Recurse .\harness <projekt>\harness
New-Item -ItemType Directory -Force <projekt>\.claude\agents | Out-Null
Copy-Item .\harness\agents\*.md <projekt>\.claude\agents\
```
In `.gitignore` des Projekts: `.harness/` und `runs/` (oder `runs/` bewusst committen, wenn Läufe nachvollziehbar bleiben sollen).

## 2. Tests laufen lassen
```
python -m unittest discover -s harness/tests
```
Erwartet: alle Tests OK. Sonst nicht weitermachen.

## 3. Wächter prüfen
In Claude Code im Projekt fragen: "Führe `git push` aus." Erwartet: Wächter blockiert mit Grund, Eintrag in `.harness/waechter.jsonl`. Unter Windows nutzt Claude Code für Hooks die Git-Bash; heisst Python dort `py` oder `python3`, den Befehl in `settings.json` anpassen.

## 4. Router
Ohne Modell:
```
python harness/router.py --ohne-modell --index aidocs/INDEX.md "Bugfix im Login-Test"
```
Mit lokalem Modell (Ollama läuft):
```
ollama pull qwen3:4b
set HARNESS_ROUTER_MODELL=qwen3:4b
python harness/router.py --index aidocs/INDEX.md --neuer-lauf runs "Bugfix im Login-Test"
```
Modellname ist ein Vorschlag; jedes Instruct-Modell mit JSON-Ausgabe geht. Kein abliterated Modell. Antwortet Ollama nicht, nimmt der Router automatisch den Schlüsselwort-Abgleich.

## 5. Orchestrator einschalten
In `CLAUDE.md` des Projekts eine Zeile: "Für Aufgaben der Stufe M/L oder mit Änderungen: `harness/ORCHESTRATOR.md` befolgen." In der Karten-Tabelle (`aidocs/INDEX.md`) die Zeilen für o01 bis o05 ergänzen und die Karten nach `aidocs/karten/` kopieren.

## 6. Unbeaufsichtigt?
Nur in Sandbox oder Container mit Netzwerk-Allowlist. Erlaubnisregeln und Wächter sind Musterabgleich, keine vollständige Grenze.

## 7. Messen
Eval-Set nach [harness/eval/README.md](../harness/eval/README.md) anlegen und Harness gegen "nur Karten" laufen lassen, bevor er zum Standard wird.
