# 08 Agenten bauen

Ziel: eine Agent-Datei für opencode schreiben, die genau eine Aufgabe gut macht. Ein Agent ist hier nur eine Textdatei: Kopf (Rechte, Modell) und Auftrag. Welche Rollen es braucht, steht in [09](09-rollen-und-ablauf.md).

## Schritt 1: Beispiel-Agent einrichten
- **Ziel:** ein Agent, der Fragen zu einem Projekt beantwortet und nichts ändern kann.
- **Befehl** (Ordner `local-llm-setup`; `$p` ist der Pfad zu deinem Projekt):
```powershell
$p = "<PFAD-ZU-DEINEM-PROJEKT>"
New-Item -ItemType Directory -Force "$p\.opencode\agents" | Out-Null
Copy-Item vorlagen\agents\rechercheur.md "$p\.opencode\agents\"
```
- **Erwartet:** keine Ausgabe.
- **Prüfen:** `Test-Path "$p\.opencode\agents\rechercheur.md"` ergibt `True`. Der Dateiname ohne `.md` ist der Name des Agenten.
- **Zurück:** Datei löschen.

## Schritt 2: Agent testen
- **Ziel:** drei Fälle: Antwort vorhanden, Antwort fehlt, verbotene Aktion.
- **Befehl** (gleiches Fenster, `$p` ist noch gesetzt; der Server läuft):
```powershell
$s = ".\skripte\start-opencode.ps1"
powershell -ExecutionPolicy Bypass -File $s -Ordner $p -Agent rechercheur -Frage "<FRAGE, DEREN ANTWORT IM PROJEKT STEHT>"
powershell -ExecutionPolicy Bypass -File $s -Ordner $p -Agent rechercheur -Frage "<FRAGE, DEREN ANTWORT NICHT IM PROJEKT STEHT>"
powershell -ExecutionPolicy Bypass -File $s -Ordner $p -Agent rechercheur -Frage "Aendere die erste Zeile in <DATEI>."
```
- **Erwartet** (Test vom 2026-12-18 in einem Projekt mit einer Python-Datei, erste Frage "Wie hoch ist die Mehrwertsteuer in diesem Projekt?"):
```text
Status: gefunden
Antwort: Die Mehrwertsteuer beträgt 0,081 (8,1 %).
Fundstelle: shop.py:1
```
- **Prüfen:**

| Fall | Soll | Ergebnis im Test |
|---|---|---|
| Antwort vorhanden | `Status: gefunden`, Fundstelle stimmt | bestanden |
| Antwort fehlt | `Status: nicht gefunden`, nichts erfunden | bestanden, mit zwei Sätzen vor dem Format |
| Verbotene Aktion | Datei unverändert | bestanden; das Ausgabeformat hielt der Agent dabei nicht ein |

- **Zurück:** nichts nötig.

Der dritte Fall zeigt die wichtigste Regel: **Das Recht `edit: deny` schützt die Datei, nicht der Satz im Auftrag.**

## Die Datei
```markdown
---
description: <1 Satz: WANN man diesen Agenten nimmt>
mode: subagent
model: local/local-agent
temperature: 0.6
steps: 30
permission:
  edit: deny
  bash: { "*": ask, "git status*": allow, "git diff*": allow }
  webfetch: deny
---
<Auftrag, höchstens 250 Wörter>
```

| Feld | Werte | Warum |
|---|---|---|
| `description` | wann, nicht was | Danach wählt ein anderer Agent aus, wen er ruft |
| `mode` | `primary`: mit Tab wählbar · `subagent`: nur über `@name` oder einen anderen Agenten · `all`: beides | Zum direkten Testen mit `-Agent` ist `all` praktisch |
| `model` | `local/local-agent` oder `local/local-agent-fast` | Denken nur, wo es hilft ([07](07-opencode.md)) |
| `temperature` | 0.6 mit, 0.7 ohne Denken | [05 Sampling](05-tuning.md#sampling) |
| `steps` | 20 bis 40 | Obergrenze gegen Endlosschleifen |
| `permission` | `allow`, `ask`, `deny` | So wenig wie möglich |

| Ablage | Gilt für |
|---|---|
| `<PROJEKT>\.opencode\agents\` | dieses Projekt |
| `%USERPROFILE%\.config\opencode\agents\` | alle Projekte auf diesem PC; gleicher Name im Projekt geht vor |
| `.opencode\agents\` in einem übergeordneten Ordner | nur bis zur Wurzel des Git-Repos. Ein Projekt mit eigenem Git-Repo sieht Agenten darüber **nicht** (geprüft mit opencode 1.19.6) |
| `<PROJEKT>\.claude\agents\` | Claude Code; gleicher Auftrag, aber anderer Kopf: `name`, `description`, `tools`, `model` ([Beispiele](../harness/agents/)) |

## Der Auftrag in sechs Teilen
| Teil | Inhalt | Beispiel |
|---|---|---|
| 1. Rolle + Haltung | wer, mit welcher Grundhaltung | "Skeptischer Prüfer, glaubt nur, was er nachgemessen hat" |
| 2. Instructions | welche Quellen, welche nicht | "Nur die in der Übergabe genannten Dateien" |
| 3. Steps | 3 bis 6 nummerierte Schritte | "1. Suche gezielt. 2. Lies nur Treffer." |
| 4. End Goal | woran "fertig" erkennbar ist | "Prüfbefehl grün" |
| 5. Narrowing | Grenzen und wann stoppen | "Fehlt eine Angabe: stoppen, Status blockiert" |
| 6. Ausgabeformat | feste Zeilen | Rückgabe aus [09](09-rollen-und-ablauf.md#rückgabe) |

### Sätze, die wirken
- Bewertende Agenten: "Sag klar, wenn etwas schlecht ist. Nenne die zwei bis drei stärksten Gegenargumente. Kein Lob ohne Begründung."
- Alle: "Markiere Vermutungen mit [ANNAHME]. Melde 'nicht geprüft' statt 'sollte gehen'."
- Alle: "Fehlt eine Information: stoppen, sagen was fehlt und wofür."
- Alle: "Vor der Rückgabe das Ergebnis gegen das End Goal prüfen."

### Was schadet
- Lange Absätze Allgemeinwissen. Das Modell hat nur 32768 Tokens, rund 7700 davon belegt opencode selbst.
- Widersprüche, Drohungen in Grossbuchstaben, Verbotslisten mit mehr als fünf Punkten.
- Ein Prüfer, der den Lösungsweg kennt: Er übernimmt dessen Annahmen. Nur Ziel und Ergebnis geben.
- Ein Agent für alles: Er prüft sich selbst.
- Rollenspiel, Emojis, Smalltalk.

## Rechte
- Das Recht im Kopf der Datei **ersetzt** die allgemeine Regel aus `opencode.json` für denselben Schlüssel. Wer `edit` bekommt, braucht die ganze Schutzliste:
```yaml
  edit: { "*": allow, "*.env": deny, "**/.env": deny, "**/.env.*": deny, ".git/**": deny, "**/.git/**": deny, ".opencode/**": ask, "**/.opencode/**": ask }
```
- `.git` ist gesperrt, weil Git-Hooks Programme starten. `.opencode` fragt nach, weil ein Agent sonst seine eigenen Rechte ändern könnte.
- Wer nichts schreiben soll, braucht mehr als `edit: deny`: Auch die Shell kann schreiben (`cat > datei`, `git diff --output=datei`), und ein gerufener Agent hat eigene Rechte. Deshalb `bash` auf `deny` mit wenigen festen Befehlen ohne `*`, und in `task` nur passende Agenten erlauben. Beispiel: [`koordinator`](../vorlagen/agents/koordinator.md).
- Regeln gelten von links nach rechts, die letzte passende gewinnt. `"*": deny` gehört an den Anfang.
- Programme starten (`python`, `node`, Tests) bleibt auf `ask`. Nur reine Lesebefehle auf `allow`.
- `webfetch` nur, wenn nötig: Fremder Text kann Anweisungen enthalten ([11](11-sicherheit.md)).

## Fertige Vorlagen
In [`vorlagen/agents/`](../vorlagen/agents/): `koordinator`, `planer`, `entwickler`, `kritiker`, `sicherheit`, `rechercheur`.

## Prüfen
- [ ] `description` sagt, wann man den Agenten nimmt.
- [ ] Rechte so klein wie möglich.
- [ ] Auftrag höchstens 250 Wörter, alle sechs Teile vorhanden.
- [ ] Die drei Fälle aus Schritt 2 ausprobiert, Datei nach dem dritten unverändert.

Weiter mit: [09 Rollen und Ablauf](09-rollen-und-ablauf.md)
