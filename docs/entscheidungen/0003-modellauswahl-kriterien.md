# ADR-0003: Harte Kriterien für die Modellauswahl

- Status: angenommen
- Datum: 2026-12-16

## Kontext
Für das lokale Backup sollten nur vollständig abliterated Modelle aus vertrauenswürdigen Quellen genommen werden. Auf Hugging Face gibt es hunderte Uploads mit "abliterated" im Namen, von sehr unterschiedlicher Qualität.

## Optionen
1. **Nach Downloads/Likes auswählen.** Schnell, aber Popularität sagt nichts über die konkrete Datei.
2. **Repo-Namen vertrauen.** Schnell, aber falsch, wie die Prüfung gezeigt hat (siehe unten).
3. **Harte Kriterien + Model Card und Dateiliste jedes Kandidaten prüfen.**

## Entscheidung
Option 3 mit diesen Ausschlüssen: keine Teil-Ablation, keine Original-Quants, nur bekannte Uploader, GGUF, SHA256 verfügbar.

## Gründe
Bei der Prüfung fielen zwei Fälle auf, die Option 1 und 2 nicht erkannt hätten:
- Ein Modell war laut Card nur in Layer 8 bis 12 ablatiert.
- Ein bekannter Uploader legte im selben Repo in einem Unterordner die originalen Quants plus Patch ab. Der Repo-Name versprach etwas, das diese Dateien nicht waren.

## Folgen
- Auswahl dauert länger, ist aber begründbar.
- Ablehnungsraten stammen aus den Cards, nicht aus eigener Messung. Offener Punkt.
