# 07 opencode: das Modell als Coding-Agent

Ziel: ein Agent im Terminal, der mit dem lokalen Modell Dateien liest, ändert und vor Befehlen fragt. Voraussetzung: Der Server aus [04](04-server-starten.md) läuft.

## Schritt 1: opencode installieren
- **Ziel:** feste Version, nur in diesem Ordner, nicht global.
- **Befehl:** Zuerst [Node.js](https://nodejs.org) installieren (getestet mit v26.13.1). Dann ein **neues** PowerShell-Fenster im Ordner `local-llm-setup` öffnen; das Server-Fenster bleibt offen. Alle Befehle dieser Seite laufen in diesem neuen Fenster.
```powershell
npm.cmd install --prefix runtime opencode-ai@1.19.6
.\runtime\node_modules\opencode-ai\bin\opencode.exe --version
```
- **Erwartet:** `added 3 packages`, dann `1.19.6`. Eine Warnung zu `install scripts` ist hier unschädlich, opencode lief im Test ohne deren Freigabe.
- **Prüfen:** Die Versionsnummer stimmt.
- **Zurück:** Ordner `runtime` löschen.

**Warum `npm.cmd`:** Windows blockiert sonst je nach Einstellung die PowerShell-Variante von `npm`.

## Schritt 2: Verbindung prüfen
- **Ziel:** opencode erreicht das lokale Modell.
- **Befehl:**
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\start-opencode.ps1 -Modell local/local-agent-fast -Frage "Antworte nur mit dem Wort bereit."
```
- **Erwartet:** eine Zeile `> build · local-agent-fast`, dann `bereit`. Die erste Antwort kann rund 15 Sekunden dauern, weil opencode seine Anweisungen mitschickt.
- **Prüfen:** Das Wort kommt an.
- **Zurück:** nichts nötig.

## Schritt 3: In einem Projekt arbeiten
- **Ziel:** die Oberfläche im eigenen Projekt öffnen.
- **Befehl:**
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\start-opencode.ps1 -Ordner "<PFAD-ZU-DEINEM-PROJEKT>"
```
- **Erwartet:** die Oberfläche im Terminal. Frage eingeben, Enter. Tab wechselt den Agenten, `/models` das Modell, `/exit` beendet.
- **Prüfen:** Frage nach einer Datei, die es gibt. Die Antwort nennt ihren Inhalt.
- **Zurück:** `/exit`. Änderungen im Projekt macht `git` rückgängig, deshalb nur in Ordnern mit Git arbeiten.

## Welches Modell wofür
| Modell | Denken | Nimm es für |
|---|---|---|
| `local/local-agent` | an | Planung, Fehlersuche, Kritik |
| `local/local-agent-fast` | aus | Umbenennen, Formatieren, Suchen, kurze Fragen |

Beides ist derselbe Server und dasselbe Modell. Der Unterschied ist eine Zeile in [`vorlagen/opencode.json`](../vorlagen/opencode.json): `"chat_template_kwargs": { "enable_thinking": false }`.

## Was die Konfiguration festlegt
`start-opencode.ps1` verwendet [`vorlagen/opencode.json`](../vorlagen/opencode.json).

| Eintrag | Wert | Warum |
|---|---|---|
| `baseURL` | `http://127.0.0.1:8080/v1` | Nur dieser PC. Port muss zu `LLAMA_PORT` passen |
| `apiKey` | `{env:LLAMA_API_KEY}` | Das Skript liest den Schlüssel aus `.env`, er steht in keiner weiteren Datei |
| `limit.context` | 32768 | Muss zu `LLAMA_CTX` passen, sonst bricht opencode mit einem Kontextfehler ab |
| `enabled_providers` | `local` | Kein Cloud-Anbieter, nichts verlässt den PC über ein Modell |
| `share`, `autoupdate` | aus | Keine geteilten Sitzungen, feste Version |
| `bash`, `webfetch`, `websearch` | `ask` | Befehle und Internet nur nach Rückfrage |
| `.env`, `.git` | `deny` | Schutz von Schlüsseln und Git-Hooks |

`opencode run` (das Skript mit `-Frage`) kann nicht zurückfragen und lehnt alles ab, was auf `ask` steht. Das ist gewollt. Die Option `--auto` gibt alles frei; nicht verwenden.

## Grenzen des lokalen Modells
Gut für Routine-Code, Umbauten, Zusammenfassen und private Daten. Für grosse Architekturfragen und schwierige Fehler ist ein starkes Cloud-Modell meist klar besser. Meldet das Modell Erfolg, trotzdem den Prüfbefehl selbst ausführen: Im Test behauptete es einmal eine Änderung, die gesperrt war.

## Prüfen
Schritt 2 antwortet mit `bereit`.

Weiter mit: [08 Agenten bauen](08-agenten-bauen.md)
