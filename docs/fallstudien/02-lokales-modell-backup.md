# Fallstudie 2: Lokales Modell-Backup

## Ausgangslage

Ich wollte eine Auswahl offener Sprachmodelle lokal als Backup haben: nutzbar ohne Internet und ohne Cloud-Anbieter, für private Massenjobs (Zusammenfassen, Klassifizieren) und als Rückfall, falls Modelle von Plattformen verschwinden. Gewünscht waren "abliterated" Varianten, also Modelle, bei denen die Ablehnungsrichtung im Modell entfernt wurde.

Speicherbudget: 150 GB.

Hinweis: Abliterated Modelle haben die eingebauten Ablehnungen weitgehend entfernt. Die Verantwortung für die Nutzung liegt damit vollständig beim Betreiber. Für dieses Repo ist der Auswahl- und Prüfprozess das Thema, nicht die Inhalte, die ein Modell erzeugt.

## Kriterien (vor der Suche festgelegt)

**Harte Ausschlüsse**
1. Das Modell muss vollständig abliterated sein. Teil-Ablation (nur einzelne Layer) fällt raus.
2. Die heruntergeladene Datei muss selbst die veränderte Version sein. Original-Quants mit separatem Patch fallen raus.
3. Nur bekannte Uploader bzw. Quantisierer mit nachvollziehbarer Model Card.
4. Format GGUF (enthält keinen ausführbaren Code, läuft in LM Studio, Ollama, llama.cpp).
5. Jede Datei muss per SHA256 gegen Hugging Face prüfbar sein.

**Weiche Kriterien**
- Qualität laut Card (gemessene Ablehnungsrate, KL-Divergenz zum Original).
- Grössenmix, damit für verschiedene Hardware etwas dabei ist.
- Bildverständnis (mmproj) wenn verfügbar.

## Auswahl

| # | Modell (Grösse) | Warum gewählt |
|---|---|---|
| 1 | Qwen4 35B-A3B, MoE (44,1 GB) | MoE mit 3B aktiven Parametern: schnell und verträgt Auslagerung in den RAM |
| 2 | Qwen3.8 27B "Heretic" (22,7 GB) | Card mit Messung: 0 bis 1 von 100 Ablehnungen, KL ≈ 0,0085 |
| 3 | Gemma 4 12B "Heretic" (8,7 GB) | Mittelklasse, norm-preserving Ablation |
| 4 | Qwen3.5 9B (7,1 GB) | Läuft auf Laptops |
| 5 | Qwen3-Coder-Next (42,7 GB, optional) | Coding-Spezialist, braucht viel RAM |

Summe ca. 125 GB, ohne Coder ca. 83 GB. Quellen und Dateinamen stehen im [Skript](../../skripte/download-modelle.ps1).

## Verworfene Kandidaten

Das ist der wichtigste Teil, weil er zeigt, warum man Model Cards lesen muss statt Repo-Namen zu vertrauen:

- **Inkling-2-Mini (abliterated):** Laut Card nur in Layer 8 bis 12 ablatiert. Verstösst gegen Kriterium 1. Gestrichen.
- **Einzelne Dateien bei einem bekannten Uploader (Qwen4, Inkling):** Im selben Repo lagen in einem Unterordner die *originalen* Quants plus ein Patch. Der Repo-Name sagt "abliterated", die konkrete Datei ist es nicht. Verstösst gegen Kriterium 2. Nur die tatsächlich veränderten Dateien wurden genommen.

Details: [ADR-0003](../entscheidungen/0003-modellauswahl-kriterien.md).

## Hardware-Realität

Das Skript [hardware-check.ps1](../../skripte/hardware-check.ps1) liest CPU, RAM und GPU aus. Mein Laptop: Intel i9-10980HK, 16 GB RAM, GTX 1650 Ti mit 4 GB VRAM.

Folgerung, siehe [ADR-0004](../entscheidungen/0004-hardware-dimensionierung.md):
- Auf diesem Laptop ist realistisch nur Modell #4 (9B) sinnvoll, und auch das nur teilweise auf der GPU. Erwartung: grob 5 bis 20 Tokens pro Sekunde, nicht 100. Das ist eine Schätzung, noch nicht gemessen.
- Die grossen Modelle sind ein Backup für bessere Hardware, nicht für den Alltag auf diesem Gerät.
- Faustregel: Modelldatei plus ca. 20 % für den Kontext muss in VRAM + RAM passen.

## Verifikation

Das Download-Skript prüft jede Datei nach dem Download per SHA256 gegen die von Hugging Face angegebene Prüfsumme. Abgebrochene Downloads setzen fort (`curl -C -`). Fehler werden gezählt und am Ende gemeldet, nicht verschluckt.

## Grenzen

- Abliteration entfernt die Ablehnungsrichtung, aber nicht jede "weiche" Ablehnung. Eine Card sagt selbst, dass einzelne Schutzmechanismen bewusst drin sind.
- Abliterated macht ein Modell nicht klüger und kostet laut Tests der Uploader einige Prozent Qualität.
- Die Angaben zu Ablehnungsraten stammen aus den Cards der Uploader. Ich habe sie nicht selbst nachgemessen.
- Lokale Modelle ersetzen bei mir keine Cloud-Modelle für schweres Coding. Sie sind für lange, private oder massenhafte Jobs da.

## Zum Nachbauen

[anleitung/02-lokale-modelle-auswaehlen.md](../../anleitung/02-lokale-modelle-auswaehlen.md)
