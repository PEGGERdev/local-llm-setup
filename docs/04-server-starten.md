# 04 Server starten

Ziel: `llama-server` läuft auf `http://127.0.0.1:8080`, nur für diesen PC und nur mit Schlüssel. Alle Befehle: PowerShell, im Ordner `local-llm-setup`.

## Schritt 1: `.env` anlegen
- **Ziel:** eine lokale Einstellungsdatei mit eigenem, zufälligem Schlüssel.
- **Befehl:**
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\neue-env.ps1
```
- **Erwartet:** `.env angelegt (Schluessel erzeugt, wird nicht angezeigt).` Beim zweiten Mal: `.env existiert schon, nichts geaendert.` Auch das ist in Ordnung.
- **Prüfen:** `Test-Path .env` ergibt `True`, `git status --short` zeigt `.env` **nicht**.
- **Zurück:** `.env` löschen.

**Nur bei `qwen35-9b`:** `.env` öffnen (`notepad .env`) und zwei Zeilen ändern. Für `qwen36` ist nichts zu tun.
```text
LLAMA_MODEL_FILE=modelle\Huihui-Qwen3.5-9B-abliterated.Q5_K_M.gguf
LLAMA_MTP=0
```

## Schritt 2: Server starten
- **Ziel:** Modell geladen, API bereit.
- **Befehl** (das Fenster bleibt offen, der Server läuft darin):
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\start-llama.ps1
```
- **Erwartet:** zuerst die vollständige Argumentliste, dann viele Ladezeilen, am Ende `listening on http://127.0.0.1:8080`.
  Meldung `Port 8080 ist belegt`: Hast du den Server selbst schon gestartet (etwa im Quickstart), weiter mit "Prüfen". Sonst gehört der Port einem anderen Programm: `LLAMA_PORT` ändern wie in der Tabelle unten.
- **Prüfen:** in einem zweiten PowerShell-Fenster (gleicher Ordner):
```powershell
Invoke-RestMethod http://127.0.0.1:8080/health
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1 -Frage "Was ist 17*23? Nur die Zahl."
```
Soll: `status` ist `ok`, die Antwort ist `391`.
- **Zurück:** Strg+C im Server-Fenster. VRAM und RAM sind danach wieder frei.

Nur ansehen, was gestartet würde: `start-llama.ps1` mit `-NurAnzeigen` aufrufen.

## Referenz: jede Zeile in `.env`
Nach jeder Änderung den Server neu starten (Strg+C, dann Schritt 2). Relative Pfade gelten ab dem Repo-Ordner.

| Variable | Standard | Wirkung | Warum dieser Standard |
|---|---|---|---|
| `LLAMA_API_KEY` | zufällig erzeugt | Ohne diesen Schlüssel antwortet die API mit 401 | Sperrt andere Programme und Webseiten auf demselben PC aus |
| `LLAMA_EXE` | `engine\b13403\llama-server.exe` | Welche Engine startet | Feste Version, leicht zurückzustellen |
| `LLAMA_MODEL_FILE` | `qwen36`-Datei | Welches Modell geladen wird; bei mehrteiligen Modellen den ersten Teil angeben | Schnellstes Modell im Vergleich |
| `LLAMA_ALIAS` | `local-agent` | Modellname in der API | opencode bleibt gleich, auch wenn das Modell wechselt |
| `LLAMA_PORT` | `8080` | Port auf `127.0.0.1` | Üblicher Wert; bei Konflikt ändern, dann auch `baseURL` in [`vorlagen/opencode.json`](../vorlagen/opencode.json) und `8080` in den Prüfbefehlen dieser Anleitung |
| `LLAMA_CTX` | `32768` | Kontext in Tokens | Reicht für Agenten; mehr kostet VRAM und damit Tempo. Wer ihn ändert, ändert dann auch `limit.context` bei beiden Modellen in [`vorlagen/opencode.json`](../vorlagen/opencode.json) |
| `LLAMA_N_CPU_MOE` | `auto` | `auto`: llama.cpp verteilt selbst und lässt 1 GB VRAM frei. Zahl: so viele MoE-Schichten bleiben im RAM | Passt sich an, wenn andere Programme VRAM belegen |
| `LLAMA_LOAD_MODE` | `none` | `none`: Modell ganz in den RAM lesen. `mmap`: Datei nur einblenden | Schneller und gleichmässiger. `mmap` nur, wenn das Modell nicht in RAM + VRAM passt |
| `LLAMA_MTP` | `1` | Mehrere Tokens auf einmal vorhersagen | Nur für Modelle mit MTP-Köpfen, sonst `0` |
| `LLAMA_MTP_DRAFT` | `3` | Wie viele Tokens vorhergesagt werden | Knapp schneller als 2 |
| `LLAMA_THREADS` | `auto` | CPU-Threads | llama.cpp wählt selbst |
| `LLAMA_MMPROJ` | leer | Zusatzdatei für Bildeingabe | Kostet VRAM, deshalb nur bei Bedarf |
| `LLAMA_EXTRA` | leer | Weitere Argumente für Versuche, durch Leerzeichen getrennt | Versuche ohne Skriptänderung |

Was die Werte an Tempo bringen, steht nur in [05 Tuning](05-tuning.md).

## Fest im Skript
| Argument | Warum |
|---|---|
| `--host 127.0.0.1` | Nur dieser PC. Nie `0.0.0.0` ([11 Sicherheit](11-sicherheit.md)) |
| `-np 1` | Eine Anfrage zur Zeit, der ganze Kontext gehört ihr |
| `-fa on` | Flash Attention: weniger Speicher pro Kontext-Token |
| `-ctk q8_0 -ctv q8_0` | Kontext-Speicher komprimiert, etwa halb so gross |
| `--jinja` | Chat-Vorlage des Modells, nötig für Werkzeug-Aufrufe |
| `--no-webui` | Keine eingebaute Weboberfläche, weniger Angriffsfläche |

Der Schlüssel geht als Umgebungsvariable an den Server und steht damit nicht in der Prozessliste.

## Prüfen
```powershell
try { Invoke-RestMethod http://127.0.0.1:8080/v1/models } catch { [int]$_.Exception.Response.StatusCode }
```
Soll: `401`. Die API lehnt Anfragen ohne Schlüssel ab.

Weiter mit: [05 Tuning](05-tuning.md) oder direkt [07 opencode](07-opencode.md)
