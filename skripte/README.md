# Skripte

Alle Skripte sind PowerShell (Windows, ab 5.1) und ohne Installation lauffähig. Aufruf immer aus dem Repo-Ordner: `powershell -ExecutionPolicy Bypass -File .\skripte\<name>.ps1`.

| Skript | Zweck | Anleitung |
|---|---|---|
| `hardware-check.ps1` | Hardware auslesen | [docs/01](../docs/01-hardware-check.md) |
| `neue-env.ps1` | `.env` mit zufälligem Schlüssel anlegen, überschreibt nie | [docs/04](../docs/04-server-starten.md) |
| `start-llama.ps1` | llama-server mit den Werten aus `.env` starten | [docs/04](../docs/04-server-starten.md) |
| `messen.ps1` | tok/s messen oder eine Frage stellen | [docs/06](../docs/06-messen.md) |
| `start-opencode.ps1` | opencode mit dem lokalen Modell starten | [docs/07](../docs/07-opencode.md) |
| `download-modelle.ps1` | Weitere Modelle laden und prüfen | unten |
| `gemeinsam.ps1` | Helfer für die anderen Skripte, nicht selbst starten | |

## hardware-check.ps1
Liest CPU, RAM und GPU (inkl. VRAM über `nvidia-smi`, falls vorhanden). Ändert nichts.
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\hardware-check.ps1
```
Zweck: Modellgrösse nach echter Hardware wählen statt nach Bauchgefühl ([ADR-0004](../docs/entscheidungen/0004-hardware-dimensionierung.md)).

## download-modelle.ps1
Lädt die ausgewählten GGUF-Modelle von Hugging Face und prüft jede Datei per SHA256.
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\download-modelle.ps1 -Ziel D:\KI-Modelle            # alles, ca. 125 GB
powershell -ExecutionPolicy Bypass -File .\skripte\download-modelle.ps1 -Ziel D:\KI-Modelle -OhneCoder # ca. 83 GB
```

Wie es aufgebaut ist:
- **Liste aus (Repo, Datei, Zielordner):** Jede Datei ist einzeln aufgeführt und kommentiert, warum sie gewählt wurde. Keine Wildcards, damit nicht versehentlich Original-Dateien aus demselben Repo mitkommen ([ADR-0003](../docs/entscheidungen/0003-modellauswahl-kriterien.md)).
- **Fortsetzen:** `curl -C -` setzt abgebrochene Downloads fort, `--retry 5` fängt Netzaussetzer ab. Einfach neu starten.
- **Prüfsummen fest im Skript:** Die SHA256-Werte wurden zum Zeitpunkt der Auswahl von Hugging Face übernommen. Lädt jemand später eine veränderte Datei unter gleichem Namen hoch, schlägt die Prüfung fehl, statt sie stillschweigend zu akzeptieren.
- **Fehler zählen statt abbrechen:** Ein fehlgeschlagener Download stoppt nicht den Rest; am Ende steht die Anzahl fehlerhafter Dateien.

Grenzen:
- Prüfsummen schützen vor beschädigten oder ausgetauschten Dateien, nicht vor einem Uploader, der von Anfang an etwas anderes hochgeladen hat. Dafür ist die Prüfung der Model Card da.
- `-ExecutionPolicy Bypass` gilt nur für diesen Aufruf. Lies ein Skript, bevor du es so startest.
