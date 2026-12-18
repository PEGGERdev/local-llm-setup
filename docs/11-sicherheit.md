# 11 Sicherheit

Ziel: Das Modell bleibt auf deinem PC, und ein Agent kann keinen grossen Schaden anrichten.

## Die fünf festen Regeln
1. **Nur `127.0.0.1`.** Server nie auf `0.0.0.0` stellen, keinen Port im Router öffnen.
2. **Immer mit Schlüssel.** Auch lokal: Andere Programme und offene Webseiten könnten den Port sonst ansprechen.
3. **Abliterierte Modelle nie öffentlich anbieten.** Sie lehnen nichts ab. Wer sie für andere erreichbar macht, trägt die Verantwortung für das Ergebnis.
4. **Rechte statt Bitten.** Was ein Agent nicht darf, steht auf `deny` oder `ask`, nicht nur im Auftrag.
5. **`.env` bleibt lokal.** Sie steht in `.gitignore`. Nie in Chats, Screenshots oder Fehlerberichte kopieren.

## Schritt 1: Nur dieser PC
- **Ziel:** nachweisen, dass der Server nicht im Netz hängt.
- **Befehl** (Server läuft):
```powershell
Get-NetTCPConnection -State Listen -LocalPort 8080 | Select-Object LocalAddress, LocalPort
```
- **Erwartet:** eine Zeile mit `127.0.0.1` und `8080`.
- **Prüfen:** Steht dort `0.0.0.0` oder `::`, den Server sofort beenden.
- **Zurück:** nichts nötig.

## Schritt 2: Nur mit Schlüssel
- **Ziel:** Ohne Schlüssel gibt es keine Antwort.
- **Befehl:**
```powershell
try { Invoke-RestMethod http://127.0.0.1:8080/v1/models } catch { [int]$_.Exception.Response.StatusCode }
```
- **Erwartet:** `401`.
- **Prüfen:** Kommt stattdessen eine Modell-Liste, läuft ein anderer Server auf dem Port.
- **Zurück:** nichts nötig.

## Schritt 3: Vor jedem Commit suchen
- **Ziel:** keine Schlüssel, Benutzernamen oder lokalen Adressen im Repo.
- **Befehl:**
```powershell
git status --short --ignored
git grep -nIiE "api_?key *= *[a-z0-9]{16,}|ghp_[a-z0-9]{10,}|192\.168\.[0-9]" -- .
git grep -nIi $env:USERNAME -- .
```
- **Erwartet:** `.env` steht mit `!!` davor (ignoriert). Die beiden Suchen geben nichts aus.
- **Prüfen:** Jeden Treffer ansehen.
- **Zurück:** Ist ein Schlüssel schon gepusht, gilt er als bekannt: neuen erzeugen. Löschen im Repo reicht nicht.

## Modelle und Pakete
| Regel | Warum |
|---|---|
| Nur GGUF oder `safetensors` | Diese Formate enthalten keinen ausführbaren Code. `.bin`, `.pt` und `.pkl` können beim Laden Code ausführen |
| SHA256 prüfen | Erkennt beschädigte und ausgetauschte Dateien, nicht aber einen unseriösen Anbieter |
| Versionen festlegen | Kein Wechsel ohne eigene Entscheidung |
| MCP-Server und Plugins erst lesen, dann installieren | Sie laufen mit deinen Rechten |

## Prompt-Injection
Texte aus Webseiten, Mails, Dateien und Werkzeug-Ausgaben können Anweisungen an das Modell enthalten. Das Modell kann sie nicht sicher von deinen unterscheiden. Deshalb:
- Senden, Löschen, Bezahlen und Veröffentlichen nur nach deiner Bestätigung.
- Internet-Zugriff und Schreibrechte nicht demselben Agenten geben.
- Ausgaben des Modells nie ungeprüft ausführen.
- Rückfragen in opencode lesen, nicht durchklicken.

## Fernzugriff
Diese Anleitung richtet keinen ein, und das ist der sichere Standard. Wer ihn braucht, erfüllt vorher alle Punkte:
- [ ] Privates VPN statt offener Port, Konto mit Zwei-Faktor-Anmeldung.
- [ ] Zugriff nur für die eigenen Geräte.
- [ ] Weboberfläche nur mit Passwort, und Anfragen fremder Webseiten werden davor abgewiesen (Prüfung von `Origin` und `Host`).
- [ ] `bash` bleibt auf `ask`.
- [ ] Es gibt einen schnellen Aus-Schalter, und er ist getestet.

## Prüfen
Schritt 1 zeigt nur `127.0.0.1`, Schritt 2 ergibt `401`, Schritt 3 findet nichts.

Zurück zur [Übersicht](../README.md)
