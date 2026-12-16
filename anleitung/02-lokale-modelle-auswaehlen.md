# Lokale Modelle auswählen und sicher herunterladen

Für wen: Du willst offene LLMs lokal mit LM Studio, Ollama oder llama.cpp betreiben.

## Schritt 1: Hardware auslesen
Windows (nur lesend):
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\hardware-check.ps1
```
Notiere RAM, GPU und VRAM.

## Schritt 2: Grösse abschätzen
Faustregel: **Modelldatei + ca. 20 % für den Kontext muss in VRAM (+ RAM) passen.**

| Speicher (VRAM, bei 4-bit) | Realistische Modellgrösse |
|---|---|
| 4 GB VRAM + 16 GB RAM | ~7-9B, teils auf CPU, langsam |
| 8-16 GB | ~9-14B |
| 24-32 GB | ~27B dicht oder MoE wie 35B-A3B |

- MoE-Modelle (z. B. "35B-A3B" = 3B aktiv) sind schneller und vertragen Auslagerung in den RAM besser.
- Zu wenig Speicher: kleinere Quantisierung (Q5 → Q4 → Q3), weniger Kontext, Layer auf die CPU.
- Erwartung realistisch halten: Auf einer Laptop-GPU mit 4 GB sind einstellige bis niedrige zweistellige Tokens pro Sekunde normal.

## Schritt 3: Kriterien festlegen, bevor du suchst
Beispiel:
- Format GGUF (kein ausführbarer Code).
- Bekannter Quantisierer mit Model Card.
- Prüfsumme verfügbar.
- Bei veränderten Modellen (Fine-Tunes, Ablation): die Card sagt klar, was verändert wurde und wie gemessen wurde.

## Schritt 4: Model Card UND Dateiliste prüfen
Der Repo-Name reicht nicht. Prüfe:
- Was genau wurde verändert, und am ganzen Modell oder nur an Teilen?
- Liegen im Repo Dateien verschiedener Art (z. B. Original plus Patch in Unterordnern)? Welche lädst du tatsächlich?
- Gibt es Messwerte (Benchmarks, KL-Divergenz zum Original), oder nur Behauptungen?

## Schritt 5: Herunterladen mit Prüfsumme
Die SHA256-Prüfsumme steht auf Hugging Face bei jeder Datei (Dateiansicht → "SHA256"). Nach dem Download:
```powershell
(Get-FileHash -Algorithm SHA256 .\modell.gguf).Hash.ToLower()
```
Stimmt sie nicht: Datei löschen, neu laden. Das Skript [download-modelle.ps1](../skripte/download-modelle.ps1) macht das automatisch und setzt abgebrochene Downloads fort.

## Schritt 6: Starten
- **LM Studio:** Ordner unter "My Models" hinzufügen.
- **Ollama:** `Modelfile` mit `FROM .\datei.gguf`, dann `ollama create name -f Modelfile`. Bei mehrteiligen Dateien den ersten Teil angeben.
- **llama.cpp:** `llama-server -m modell.gguf -ngl 99` (`--mmproj` für Bildverständnis).

## Schritt 7: Messen und notieren
Tokens pro Sekunde und Speicherverbrauch mit deinem typischen Prompt messen. Nicht die Zahlen aus Videos übernehmen.

## Wofür lokal, wofür Cloud
Lokal: lange, private oder massenhafte Jobs (Zusammenfassen, Klassifizieren, Extrahieren). Cloud: schweres Coding und komplexe Planung.
