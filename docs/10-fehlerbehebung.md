# 10 Fehlerbehebung

Ziel: vom Symptom zur Lösung. "Beobachtet" heisst: auf dem Testgerät selbst erlebt. "Erwartbar" heisst: folgt aus der Einrichtung, hier nicht aufgetreten.

## Zuerst diese drei Befehle
```powershell
Invoke-RestMethod http://127.0.0.1:8080/health
nvidia-smi
"{0:N1} GB RAM frei" -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)
```
Sie zeigen: Läuft der Server? Wer belegt den VRAM? Ist noch RAM frei?

## Zu langsam
| Symptom | Ursache | Lösung | Herkunft |
|---|---|---|---|
| Unter 1 tok/s, vorher schnell | Ein Spiel belegt den VRAM (Roblox-Client: 0,4 tok/s) | Spiel schliessen, Server neu starten, damit `auto` neu verteilt | beobachtet |
| Nur die ersten Antworten langsam | `LLAMA_LOAD_MODE=mmap`: Teile kommen erst von der SSD | `none` setzen, falls das Modell in RAM + VRAM passt | beobachtet |
| Jede Antwort zu einem neuen Thema langsam | Modell ist grösser als RAM + VRAM | Kleineres Modell ([02](02-modell-waehlen.md)) | beobachtet |
| Tempo springt stark (23 bis 61 tok/s) | VRAM fast voll (11,8 von 12 GB) bei `LLAMA_N_CPU_MOE=22` | `auto`, oder Zahl auf 24 bis 26 erhöhen | beobachtet |
| Dichtes Modell mit 2 bis 3 tok/s | Passt nicht in den VRAM | MoE-Modell oder kleineres dichtes Modell | beobachtet |
| Erste Antwort in opencode braucht rund 15 s | opencode schickt rund 7700 Tokens Anweisungen mit | Normal, danach greift der Zwischenspeicher | beobachtet |
| Antwort lang, Ergebnis kurz | Denken ist an | `local/local-agent-fast` nehmen | beobachtet |

## Startet nicht
| Symptom | Ursache | Lösung | Herkunft |
|---|---|---|---|
| `Keine .env gefunden` | Schritt übersprungen | `skripte\neue-env.ps1` | beobachtet |
| `Port 8080 ist belegt` | Server läuft schon, oder anderes Programm | Altes Fenster schliessen, oder `LLAMA_PORT` in `.env` und `baseURL` in `vorlagen/opencode.json` ändern, dazu `8080` in den Prüfbefehlen dieser Anleitung ersetzen | beobachtet |
| `Datei fehlt: ...` | Pfad in `.env` stimmt nicht, Download unvollständig | Namen mit `Get-ChildItem modelle` vergleichen | erwartbar |
| `out of memory` beim Laden | Zu wenig freier VRAM | VRAM-Verbraucher schliessen, dann `LLAMA_CTX=16384` (dann auch `limit.context` bei beiden Modellen in [`vorlagen/opencode.json`](../vorlagen/opencode.json)). Reicht das nicht, siehe [05](05-tuning.md#was-man-bei-anderer-hardware-zuerst-ändert) | erwartbar |
| `--list-devices` zeigt kein `CUDA0` | Zweite ZIP fehlt oder Treiber zu alt | [03, Schritt 2](03-llama-cpp.md) | erwartbar |
| "Skripts ist auf diesem System deaktiviert" | Windows-Ausführungsrichtlinie | Aufruf mit `powershell -ExecutionPolicy Bypass -File ...` wie in der Anleitung | erwartbar |
| Fehler über MTP oder `draft` beim Laden | Modell hat keine MTP-Köpfe | `LLAMA_MTP=0` | erwartbar |
| `npm.cmd` oder `git` wird nicht erkannt | Nicht installiert, oder das Fenster war vorher schon offen | Installieren, dann ein neues PowerShell-Fenster öffnen | erwartbar |

## Falsche oder fehlende Antworten
| Symptom | Ursache | Lösung | Herkunft |
|---|---|---|---|
| `401` | Schlüssel fehlt oder alt, oder auf dem Port läuft ein fremder Server | Über die Skripte arbeiten; nach einer neuen `.env` den Server neu starten; bei fremdem Server `LLAMA_PORT` ändern ([04](04-server-starten.md)) | beobachtet |
| `request (92251 tokens) exceeds the available context size (32768 tokens)` | Zu viel auf einmal gelesen | Neue Sitzung (`/new`), weniger Dateien nennen, Aufgabe teilen | beobachtet |
| Agent wird nicht gefunden, `Unexpected server error` | opencode sucht im falschen Ordner. Aus Git Bash gestartet, erbt es die Variable `PWD` | `start-opencode.ps1 -Ordner ...` verwenden, es setzt `PWD` richtig | beobachtet |
| Eigene Agenten fehlen in einem Projekt | Sie liegen in einem Ordner über dem Projekt, und das Projekt ist ein eigenes Git-Repo | Agenten global ablegen ([08](08-agenten-bauen.md#die-datei)) | beobachtet |
| opencode lehnt eine Aktion ohne Rückfrage ab | `-Frage` kann nicht zurückfragen, `ask` wird zu "nein" | Oberfläche ohne `-Frage` öffnen | beobachtet |
| Modell meldet Erfolg, Datei ist unverändert | Aktion war gesperrt, das Modell behauptet es trotzdem | Immer selbst mit `git diff` prüfen | beobachtet |
| Antwort wiederholt sich endlos | `temperature` 0 im Denkmodus | 0.6 setzen ([05](05-tuning.md#sampling)) | erwartbar |

## Download
| Symptom | Ursache | Lösung | Herkunft |
|---|---|---|---|
| SHA256 stimmt nicht | Datei beschädigt | Umbenennen oder löschen, neu laden | beobachtet |
| Download abgebrochen | Netz | Denselben Befehl erneut starten, er setzt fort | beobachtet |

## Nicht dabei?
Notiere den Befehl, die letzten 20 Zeilen aus dem Server-Fenster und die Ausgabe der drei Befehle oben. Vor dem Weitergeben prüfen, dass kein Schlüssel und kein Benutzername darin steht.

## Prüfen
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1
```
Soll: drei Läufe ohne Fehler, Median nahe deinem letzten eigenen Wert.

Weiter mit: [11 Sicherheit](11-sicherheit.md)
