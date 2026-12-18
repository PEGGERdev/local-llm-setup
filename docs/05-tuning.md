# 05 Tuning

Ziel: wissen, welche Einstellung wie viel bringt, und nur das ändern, was messbar hilft. Alle Zahlen stehen mit Bedingungen im [Messprotokoll](06-messen.md#messprotokoll): RTX 4070 12 GB, Ryzen 7 5800X, 32 GB DDR4-3600, Modell `qwen36`, gemessen am 2026-12-17.

**Kurzfassung:** Die Standardwerte aus `.env` sind bereits das beste gemessene Ergebnis (69,6 tok/s gegenüber rund 30 tok/s mit Ollama am Anfang). Der grösste Hebel danach ist kein Schalter, sondern freier VRAM.

## Stellschrauben nach Wirkung
| Nr. | Stellschraube | Vorher → nachher (tok/s) | Standard hier |
|---|---|---|---|
| 1 | VRAM frei halten (Spiele zu) | 0,4 mit offenem Roblox-Client, früheres Setup, Bedingungen nicht protokolliert | kein Schalter |
| 2 | `LLAMA_LOAD_MODE=none` statt `mmap` | 53,9 → 69,6 (auto, MTP 3); 60,5 → 67,7 (Split 24, MTP 2) | `none` |
| 3 | `LLAMA_MTP=1` statt `0` | 50,0 → 67,4 (Entwurf 2) → 69,6 (Entwurf 3) | `1`, Entwurf `3` |
| 4 | `LLAMA_N_CPU_MOE` | Zahl 26: 63,2 · Zahl 24: 67,7 · `auto`: 67,4 (alle MTP 2, `none`) | `auto` |
| 5 | Denken aus für Routine | gleiche Rate, aber 4 statt 68 Tokens für `17*23` | Modell `local-agent-fast` |
| 6 | Kontext klein halten | Einlesen rund 600 tok/s; 7700 Tokens dauern rund 13 s | `32768` |

### Warum das so ist
1. **VRAM:** Was nicht auf die Karte passt, liegt im RAM, und der ist etwa zehnmal langsamer. Belegt ein Spiel den VRAM, rutscht mehr vom Modell dorthin.
2. **Laden:** Bei `mmap` holt Windows Teile der Datei erst beim Zugriff von der SSD. Bei `none` liegt alles im RAM, und die ersten Antworten sind so schnell wie die späteren.
3. **MTP:** Das Modell schlägt mehrere Tokens vor und prüft sie gemeinsam. Angenommen wurden 78 % der Vorschläge bei Entwurf 3 und 87 % bei Entwurf 2. Entwurf 3 war trotzdem knapp schneller.
4. **Split:** `auto` lässt 1 GB VRAM frei und passt sich beim Start an. Eine feste Zahl war nicht schneller, aber riskanter: 22 füllte den VRAM auf 11,8 von 12 GB und schwankte zwischen 23 und 61 tok/s.
5. **Denken:** Qwen3.6 schreibt sonst vor jeder Antwort lange Überlegungen. Für Planung und Kritik lohnt sich das, für Umbenennen nicht.
6. **Kontext:** opencode schickt vor der ersten Frage rund 7700 Tokens Anweisungen und Werkzeuge. Danach greift der Zwischenspeicher.

## Eine Einstellung ändern
- **Ziel:** wissen, ob eine Änderung auf deinem PC hilft.
- **Befehl:**
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1
Copy-Item .env .env.vorher
notepad .env
```
  Genau **eine** Zeile ändern und speichern. Server mit Strg+C beenden und mit `start-llama.ps1` neu starten. Dann noch einmal messen:
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1
```
- **Erwartet:** zwei Mediane, einer vorher, einer nachher.
- **Prüfen:** Unterschiede unter 5 % nicht werten. In den eigenen Messungen schwankten schon die Läufe derselben Einstellung stärker (73 / 77 / 70).
- **Zurück:** `Move-Item -Force .env.vorher .env`, Server neu starten.

## Was man bei anderer Hardware zuerst ändert
| Lage | Änderung |
|---|---|
| Start bricht mit `out of memory` ab | `LLAMA_CTX=16384` (dann auch `limit.context` bei beiden Modellen in [`vorlagen/opencode.json`](../vorlagen/opencode.json)). Reicht das nicht: bei `qwen36` `LLAMA_N_CPU_MOE=26` und in 2er-Schritten erhöhen; bei `qwen35-9b` auf `auto` lassen und `LLAMA_CTX=8192`. Das reicht nur für einzelne Fragen mit `messen.ps1`, nicht für opencode (das belegt schon rund 7700 Tokens). Für opencode dann VRAM frei machen oder ein kleineres Modell nehmen |
| Modell ist grösser als freier VRAM + freier RAM | `LLAMA_LOAD_MODE=mmap`, besser ein kleineres Modell |
| Modell ohne MTP-Köpfe | `LLAMA_MTP=0` |
| Modell passt ganz in den VRAM | `auto` lassen, es gibt nichts zu verteilen |

[ungeprüft] Bei Dauerlast kann ein etwas niedrigeres Power-Limit der Karte Wärme sparen und kostet meist wenig Tempo.

## Sampling
| Modus | `temperature` | `top_p` |
|---|---|---|
| mit Denken | 0.6 | 0.95 |
| ohne Denken | 0.7 | 0.8 |

Das sind die Empfehlungen von Qwen. Im Denkmodus nie `temperature` 0: Das Modell kann sich dann in Wiederholungen festlaufen. In opencode steht der Wert in der Agent-Datei ([08](08-agenten-bauen.md)). `messen.ps1` nutzt 0, aber ohne Denken, damit die Läufe vergleichbar sind.

## Obergrenze
Pro Token liest das Modell rund 2 GB. Läge alles im VRAM (rund 500 GB/s), wären rechnerisch höchstens etwa 250 tok/s ohne MTP möglich. Das ist eine Rechnung, keine Messung. Mit 12 GB VRAM liegt ein Teil im RAM, deshalb ist deutlich weniger normal.

## Prüfen
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1
```
Soll: Der Median ist mindestens so hoch wie vor deiner Änderung, und `VRAM` in der letzten Zeile liegt mindestens 0,5 GB unter dem Maximum.

Weiter mit: [06 Messen](06-messen.md)
