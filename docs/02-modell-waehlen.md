# 02 Modell wählen

Ziel: genau ein Modell festlegen. Auswahlkriterien und Prüfung der Model Card stehen in [anleitung/02](../anleitung/02-lokale-modelle-auswaehlen.md), hier geht es nur um "passt es und ist es schnell".

## Entscheidungstabelle
Von oben lesen, die erste passende Zeile gilt.

| VRAM | RAM | Nimm | `LLAMA_MTP` | tok/s |
|---|---|---|---|---|
| 12 GB oder mehr, aber Spiele laufen nebenher | 16 GB oder mehr | `qwen35-9b` | 0 | 70,7 (12 GB VRAM) |
| **12 GB oder mehr** | **32 GB oder mehr** | **`qwen36` (Standard dieser Anleitung)** | 1 | **73,0** (12 GB VRAM); mit mehr VRAM schneller [ungeprüft] |
| 24 GB oder mehr | 16 GB | `qwen36` | 1 | [ungeprüft] |
| 8 GB oder mehr | 16 GB oder mehr | `qwen35-9b` | 0 | 70,7 mit 12 GB VRAM; mit 8 GB knapp [ungeprüft] |
| 4 bis 7 GB | 16 GB oder mehr | `qwen35-9b`, teils auf der CPU | 0 | [ungeprüft], deutlich langsamer |
| weniger | weniger | nicht abgedeckt | | |

Die Messwerte stammen von einer RTX 4070 12 GB mit 32 GB DDR4-3600; alle Werte und Bedingungen stehen im [Modellvergleich](06-messen.md).

## Die zwei empfohlenen Modelle
| Kurzname | Modell | Datei | Grösse | Besonderheit |
|---|---|---|---|---|
| `qwen36` | Qwen3.6-35B-A3B abliterated, Q4_K | `Huihui-Qwen3.6-35B-A3B-abliterated-ggml-model-Q4_K.gguf` | 21,7 GB | MoE, MTP-Köpfe enthalten |
| `qwen35-9b` | Qwen3.5-9B abliterated, Q5_K_M | `Huihui-Qwen3.5-9B-abliterated.Q5_K_M.gguf` | 6,5 GB | dicht, passt ganz in 12 GB VRAM |

Weitere getestete Modelle lädt [skripte/download-modelle.ps1](../skripte/README.md). Auf 12 GB VRAM lohnten sie sich nicht als Standard (siehe Modellvergleich).

## Selbst ausrechnen, ob ein Modell passt
1. Modelldatei in GB × 1,2 (die 20 % sind für den Kontext).
2. Ergebnis kleiner als der **freie VRAM**: passt ganz auf die Karte, schnellster Fall.
3. Ergebnis kleiner als **freier VRAM + freier RAM**: läuft verteilt. Bei MoE-Modellen gut nutzbar, bei dichten Modellen sehr langsam.
4. Sonst: kleineres Modell oder kleinere Quantisierung.

Beispiel `qwen36`: 21,7 × 1,2 = 26 GB. Mit 12 GB VRAM und rund 20 GB freiem RAM passt es verteilt.

## Begriffe
| Begriff | Bedeutung |
|---|---|
| MoE (z. B. 35B-A3B) | 35 Mrd. Parameter, aber nur rund 3 Mrd. pro Token aktiv. Deshalb ist ein Teil im RAM erträglich. |
| Dicht (z. B. 27B) | Alle Parameter bei jedem Token. Gemessen: 27B Q6_K halb im RAM nur 2,9 tok/s. |
| Quantisierung (Q4, Q5, Q6) | Kleiner = weniger Speicher, etwas weniger Qualität. Q4 ist der Einstieg. Q3 nur nach eigenem Qualitätstest. |
| MTP | Das Modell sagt mehrere Tokens voraus. Nur mit Modellen, die MTP-Köpfe enthalten. |
| abliterated | Das Ablehnungsverhalten wurde entfernt. Das Modell filtert nichts: nie öffentlich anbieten, Ergebnisse selbst verantworten ([11 Sicherheit](11-sicherheit.md)). |

**Andere Modelle,** etwa das Original statt der abliterierten Fassung, gehen genauso, sind hier aber nicht gemessen:
1. Auf Hugging Face eine GGUF-Datei wählen ([Kriterien](../anleitung/02-lokale-modelle-auswaehlen.md)) und den SHA256-Wert von ihrer Dateiseite notieren.
2. In [03, Schritt 3](03-llama-cpp.md) `$repo` und `$datei` durch die eigenen Werte ersetzen.
3. In [04, Schritt 1](04-server-starten.md) `LLAMA_MODEL_FILE=modelle\<DATEI>` setzen, dazu `LLAMA_MTP=1` nur, wenn die Model Card MTP-Köpfe nennt, sonst `0`.

## Prüfen
Du hast einen Kurznamen (`qwen36` oder `qwen35-9b`) und weisst, dass Dateigrösse × 1,2 in deinen Speicher passt.

Weiter mit: [03 llama.cpp und Modell laden](03-llama-cpp.md)
