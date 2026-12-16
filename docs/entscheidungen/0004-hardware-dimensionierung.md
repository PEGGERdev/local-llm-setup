# ADR-0004: Modellgrösse nach gemessener Hardware

- Status: angenommen
- Datum: 2026-12-16

## Kontext
Ein LLM schlägt gern das grösste und beste Modell vor. Ob es auf der eigenen Hardware brauchbar läuft, ist eine andere Frage. Statt zu raten, wird die Hardware ausgelesen ([hardware-check.ps1](../../skripte/hardware-check.ps1), nur lesend).

Ergebnis Laptop: Intel i9-10980HK (8 Kerne), 16 GB RAM, GTX 1650 Ti mit 4 GB VRAM.

## Optionen
1. **Nur Modelle laden, die auf dem Laptop laufen.** Spart Platz, aber das Backup wäre für bessere Hardware wertlos.
2. **Nur grosse Modelle.** Bestes Backup, aber auf dem Laptop unbrauchbar.
3. **Gemischt:** ein Modell für den Laptop, die übrigen als Backup für stärkere Hardware, klar so beschriftet.

## Entscheidung
Option 3. Die Tabelle im Backup nennt pro Modell die passende Hardware.

## Gründe
- Faustregel: Modelldatei + ca. 20 % für Kontext muss in VRAM + RAM passen. Mit 4 + 16 GB kommt nur das 9B-Modell (7,1 GB) in Frage, teils auf der CPU.
- Erwartung auf dem Laptop: grob 5 bis 20 Tokens pro Sekunde. Das ist bewusst als Schätzung formuliert, damit niemand 100 Tokens pro Sekunde erwartet.

## Folgen
- Offener Punkt: Geschwindigkeit auf dem Laptop tatsächlich messen und hier eintragen.
