# 06 Messen

Ziel: Tempo so messen, dass zwei Werte vergleichbar sind. Diese Seite enthält **alle** Messwerte der Anleitung.

## Schritt 1: Messen
- **Ziel:** ein Median in tok/s samt Bedingungen.
- **Befehl** (Server läuft, Ordner `local-llm-setup`):
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1
```
- **Erwartet** (Kontrolllauf auf dem Testgerät, 2026-12-18):
```text
Lauf 1: 84.3 tok/s
Lauf 2: 83.4 tok/s
Lauf 3: 72.8 tok/s
Median: 83.4 tok/s
Zeile fuer das Messprotokoll (docs/06-messen.md):
| 2026-12-18 | <Einstellung> | 83.4 (84.3 / 83.4 / 72.8) | VRAM 10.3/12.0 GB, RAM frei 9.8 GB, offen: <Apps> |
```
- **Prüfen:** drei Läufe, ein Median. Komma oder Punkt als Dezimalzeichen hängt von Windows ab.
- **Zurück:** nichts nötig, das Skript ändert nichts.

## Schritt 2: Aufschreiben
- **Ziel:** später noch wissen, was gemessen wurde.
- **Befehl:** die ausgegebene Zeile in eine eigene Datei kopieren, `<Einstellung>` und `<Apps>` ausfüllen:
```text
| Datum | Einstellung | tok/s Median (Läufe) | Bedingungen |
|---|---|---|---|
```
- **Erwartet:** eine Zeile pro Einstellung.
- **Prüfen:** Steht drin, welche Programme offen waren? Ohne das ist die Zahl wertlos.
- **Zurück:** Zeile löschen.

## Regeln
1. Vorher und nachher messen, dazwischen genau eine Änderung.
2. Drei Läufe, Median statt Bestwert.
3. Gleiche Programme offen. Während der Messung nichts anderes rechnen lassen.
4. Gleicher Prompt, Denken aus. Code ist mit MTP schneller als Prosa, weil er vorhersehbarer ist.
5. Der erste Lauf nach dem Start zählt nicht. `messen.ps1` macht dafür einen Aufwärmlauf.

## Messprotokoll
Testgerät: RTX 4070 12 GB, Ryzen 7 5800X, 32 GB DDR4-3600, Windows 10. Modell: `qwen36` (Q4_K, 32k Kontext). Ab der dritten Zeile: llama.cpp b13403, Prompt mit 400 Tokens Luau-Ausgabe, 5 Läufe, Roblox-Client, Wallpaper Engine, Discord und Epic offen.

| Datum | Einstellung | tok/s | Bedingungen |
|---|---|---|---|
| 2026-12-16 | Ollama | ~30 | Ausgangswert |
| 2026-12-17 | llama.cpp, Split von Hand, ohne MTP | ~35 | Roblox offen |
| 2026-12-17 | `auto`, MTP 2, `mmap` | 47,8 (27 bis 56) | RAM frei 1,2 GB |
| 2026-12-17 | `auto`, MTP 3, `mmap` | 53,9 | erster Lauf ~22 |
| 2026-12-17 | `auto`, MTP aus, `mmap` | 48,9 | |
| 2026-12-17 | `n-cpu-moe` 22, MTP 2, `mmap` | 51,1 (23 bis 61) | VRAM 11,8 GB: zu knapp, instabil |
| 2026-12-17 | `n-cpu-moe` 24, MTP 2, `mmap` | 60,5 | VRAM 11,1 GB |
| 2026-12-17 | `n-cpu-moe` 26, MTP 2, `mmap` | 56,2 | VRAM 10,2 GB |
| 2026-12-17 | `n-cpu-moe` 26, MTP 2, `none` | 63,2 | stabil, RAM frei danach 6,4 GB |
| 2026-12-17 | `n-cpu-moe` 24, MTP 2, `none` | 67,7 | VRAM 11,1 GB |
| 2026-12-17 | `auto`, MTP 2, `none` | 67,4 | VRAM 10,7 GB, MTP-Annahme 0,87 |
| 2026-12-17 | `auto`, MTP aus, `none` | 50,0 | |
| 2026-12-17 | **`auto`, MTP 3, `none` (Standard)** | **69,6** | MTP-Annahme 0,78 |
| 2026-12-18 | Standard, gemessen mit `messen.ps1` | 83,4 (84,3 / 83,4 / 72,8) | anderer Prompt (Lua-Fibonacci, Aufwärmlauf zählt nicht); Ollama und Wallpaper Engine offen, Roblox zu |

Die letzte Zeile ist wegen des anderen Prompts und der anderen Programme nicht direkt mit den Zeilen darüber vergleichbar. Sie zeigt, was `messen.ps1` auf diesem Gerät ausgibt.

### Modellvergleich
2026-12-18, Lua-Prompt, Denken aus, ohne Aufwärmlauf; Roblox-Client, Wallpaper Engine, Epic und Ollama offen. "Kurzaufgaben": drei Fragen (Bugfix, Erklärung auf Deutsch, Rechnen).

| Modell | Datei | Laden | tok/s Median (Läufe) | Kurzaufgaben | Urteil |
|---|---|---|---|---|---|
| **`qwen36`** Qwen3.6-35B-A3B Q4_K, MTP | 21,7 GB | `none` | **73,0** (73 / 77 / 70) | alle richtig | **Standard** |
| Qwen4-35B-A3B UD-Q4_K_M, MTP | 22 + 10,7 GB | `mmap` | 61,9 warm (7,5 / 56 / 62 / 62 / 62), neue Themen 11 bis 35 | alle richtig | passt nicht ganz in 32 GB RAM |
| Qwen4-35B-A3B UD-Q5_K_XL, MTP | 26 + 14,3 GB | `mmap` | 47,3 warm (6 / 47 / 47), neue Themen 4 bis 12 | alle richtig | zu gross |
| `qwen35-9b` Qwen3.5-9B Q5_K_M | 6,5 GB | `none` | 70,7 | alle richtig | gut, wenn Spiele VRAM brauchen |
| Gemma-4-12B Q5_K_M | 8 GB | `none` | 47,4 | alle richtig | Zweitmeinung |
| Qwen3.8-27B dicht, Q6_K | 21 GB | `none` | 2,9 (1 Lauf) | nicht geprüft | zu gross für 12 GB VRAM |
| Qwen3-Coder-Next IQ4_XS | 40 GB | `mmap` | 2,3 (1 Lauf) | nicht geprüft | zu gross für 32 GB RAM |

**Lehre:** Liegt ein MoE-Modell teils im RAM, gewinnt das Modell, das ganz in RAM + VRAM passt. Modelle mit `mmap` sind nach dem Aufwärmen schnell, bei jedem neuen Thema aber wieder langsam. Drei Kurzaufgaben sind kein Qualitätstest; sie zeigen nur grobe Ausfälle.

## Prüfen
Du hast mindestens eine eigene Zeile mit Datum, Einstellung, Median und offenen Programmen.

Weiter mit: [07 opencode](07-opencode.md)
