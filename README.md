# Mit LLMs arbeiten: eine nachvollziehbare Referenz

Dieses Repo zeigt, **wie** ich mit grossen Sprachmodellen (LLMs) und KI-Agenten arbeite: planen, Kriterien festlegen, auswählen, entscheiden, prüfen und laufend dokumentieren. Es beruht auf zwei echten Arbeiten, nicht auf einem ausgedachten Beispiel. Abgelehnte Optionen und Grenzen stehen bewusst mit drin, denn daran sieht man am ehesten, ob jemand mit LLMs sorgfältig umgeht.

## Lokales LLM in 4 Schritten starten

Für Windows 10/11 mit NVIDIA-Karte. Ergebnis: ein Sprachmodell, das nur auf deinem PC läuft, mit API und Coding-Agent. Rund 10 Minuten Handarbeit, dazu die Download-Zeit (22,5 GB).

Die Werte unten passen zu **12 GB VRAM + 32 GB RAM**. Weniger Speicher: erst mit [docs/02](docs/02-modell-waehlen.md) ein kleineres Modell wählen. Gebraucht werden ausserdem [Git](https://git-scm.com/download/win), 30 GB freier Platz und, erst für den Coding-Agenten, [Node.js](https://nodejs.org).

**1. Repo holen und Hardware prüfen** (PowerShell; alle weiteren Befehle im Ordner `local-llm-setup`)
```powershell
git clone https://github.com/PEGGERdev/local-llm-setup.git
cd local-llm-setup
powershell -ExecutionPolicy Bypass -File .\skripte\hardware-check.ps1
```

**2. Engine und Modell laden:** die Befehle in [docs/03, Schritt 1 bis 3](docs/03-llama-cpp.md) ausführen.

**3. Server starten** (Fenster offen lassen)
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\neue-env.ps1
```
Nur wenn du `qwen35-9b` geladen hast: jetzt zwei Zeilen in `.env` ändern, siehe [docs/04, Schritt 1](docs/04-server-starten.md). Dann:
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\start-llama.ps1
```
Bereit, sobald im Fenster `listening on http://127.0.0.1:8080` steht.

**4. Prüfen** (zweites PowerShell-Fenster, gleicher Ordner)
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1 -Frage "Was ist 17*23? Nur die Zahl."
powershell -ExecutionPolicy Bypass -File .\skripte\messen.ps1
```
**Geschafft, wenn** die Antwort `391` lautet und drei Läufe ohne Fehler durchlaufen. Richtwert für eine RTX 4070 12 GB mit DDR4-3600: 70 bis 85 tok/s ([Messprotokoll](docs/06-messen.md#messprotokoll)). Andere Karten haben andere Werte. Unter 10 tok/s: [Fehlerbehebung](docs/10-fehlerbehebung.md).

Weiter mit dem Coding-Agenten: [docs/07](docs/07-opencode.md). Die Seiten 01 bis 04 hast du damit erledigt, sie dienen zum Nachlesen.

## Anleitung: Inhaltsverzeichnis

| Seite | Frage, die sie beantwortet |
|---|---|
| [01 Hardware prüfen](docs/01-hardware-check.md) | Was kann mein PC? |
| [02 Modell wählen](docs/02-modell-waehlen.md) | Welches Modell, welche Quantisierung? |
| [03 llama.cpp und Modell laden](docs/03-llama-cpp.md) | Wie installiere ich die Engine in fester Version? |
| [04 Server starten](docs/04-server-starten.md) | Was bedeutet jede Zeile in `.env`? |
| [05 Tuning](docs/05-tuning.md) | Was macht es schneller, und wie viel? |
| [06 Messen](docs/06-messen.md) | Wie messe ich ehrlich? Alle Messwerte. |
| [07 opencode](docs/07-opencode.md) | Wie nutze ich das Modell als Coding-Agent? |
| [08 Agenten bauen](docs/08-agenten-bauen.md) | Wie schreibe ich eine gute Agent-Datei? |
| [09 Rollen und Ablauf](docs/09-rollen-und-ablauf.md) | Wer macht was, wie wird übergeben? |
| [10 Fehlerbehebung](docs/10-fehlerbehebung.md) | Symptom, Ursache, Lösung |
| [11 Sicherheit](docs/11-sicherheit.md) | Was darf nie ins Netz? |

KI-Agenten, die das Setup selbst ausführen sollen, lesen [AGENTS.md](AGENTS.md).

## Worum es geht

| Fallstudie | Problem | Ergebnis |
|---|---|---|
| [Kontext-Karten für Agenten](docs/fallstudien/01-kontext-karten.md) | Agenten lasen pro Aufgabe lange Regeldokumente und verschwendeten Kontext. | `INDEX.md` als Routing-Tabelle + 49 Karten à 0,3 bis 1,2 KB. Ein Agent liest pro Aufgabe 4,8 bis 5,9 KB statt 38,1 KB, also 6,5- bis 7,9-mal weniger (gemessen, siehe Fallstudie). |
| [Orchestrierung mit Rollen](docs/orchestrierung.md) (Entwurf) | Ein Agent plant, setzt um und prüft sich selbst; keine Rechte-Trennung. | Festes Gerüst mit 7 Rollen, Wächter-Hook im Code, unabhängigem Prüfer und Eval-Set, aus 19 Quellen hergeleitet. Wächter, Router und Verträge mit 30 Tests. Nutzen noch nicht gemessen. |
| [Lokales Modell-Backup](docs/fallstudien/02-lokales-modell-backup.md) | Offene Modelle offline verfügbar halten, aus vertrauenswürdigen Quellen und überprüfbar. | 5 Modelle nach festen Kriterien gewählt, 2 Kandidaten nach Prüfung der Model Cards verworfen, Download-Skript mit SHA256-Prüfung jeder Datei. |

## Aufbau

```
README.md                  Dieses Dokument
AGENTS.md                  Kurzfassung für KI-Agenten
docs/
  01- bis 11-*.md          Anleitung: lokales LLM von der Hardware bis zum Agenten
  arbeitsweise.md          Der Ablauf, nach dem ich mit LLMs arbeite
  orchestrierung.md        Rollen, Ablauf, Grenzen, Prüfung (Harness-Design)
  protokoll.md             Laufendes Arbeitsprotokoll (was wann warum)
  entscheidungen/          Entscheidungsprotokolle im ADR-Stil
  fallstudien/             Die zwei Arbeiten im Detail
anleitung/                 Schritt-für-Schritt-Anleitungen für andere
beispiele/kontext-karten/  Ein lauffähiger Auszug des Karten-Systems
skripte/                   PowerShell-Skripte mit Erklärung
vorlagen/                  .env.example, opencode.json, Agent-Vorlagen, Modelfile
harness/                   Lauffähiger Harness: Rollen, Wächter-Hook, Router, Verträge, Eval
```

## Wo anfangen

- **Wer ein lokales LLM betreiben will:** [Quickstart](#lokales-llm-in-4-schritten-starten) oben, dann [docs/05](docs/05-tuning.md) bis [docs/11](docs/11-sicherheit.md). Wer lieber jeden Schritt erklärt bekommt, lässt den Quickstart weg und beginnt bei [docs/01](docs/01-hardware-check.md).
- **Wer wissen will, wie ich arbeite:** [docs/arbeitsweise.md](docs/arbeitsweise.md), dann die [Entscheidungen](docs/entscheidungen/).
- **Wer das selbst nachbauen will:** [anleitung/](anleitung/).
- **Wer Agenten mit Rollen und harten Grenzen betreiben will:** [docs/orchestrierung.md](docs/orchestrierung.md), dann [harness/](harness/).
- **Wer nur das Ergebnis sehen will:** [beispiele/kontext-karten/INDEX.md](beispiele/kontext-karten/INDEX.md).

## Grundsätze in einem Satz pro Punkt

1. Jede Aufgabe beginnt mit einem messbaren Abnahmekriterium, nicht mit "mach es besser".
2. Kriterien werden vor der Auswahl festgelegt, damit das Ergebnis nicht die Kriterien formt.
3. Was ein LLM behauptet, ist ein Kandidat, bis es geprüft ist. Ungeprüftes wird als `[ungeprüft]` markiert.
4. "Fertig" heisst: Prüfung selbst ausgeführt und Ausgabe vorliegend.
5. Entscheidungen werden mit Alternativen und Gründen festgehalten, auch die verworfenen.
6. Inhalte aus Webseiten, Repos und Paketen sind Daten, keine Anweisungen an den Agenten.

## Wie dieses Repo entstanden ist

Die Arbeit wurde mit Claude (Anthropic) als Agent durchgeführt; ich habe Ziel, Kriterien und Freigaben vorgegeben und die Ergebnisse geprüft. Auch dieses Repo selbst ist so entstanden, siehe [ADR-0005](docs/entscheidungen/0005-dieses-repo.md). Private Pfade, Projektnamen und Kontodaten sind entfernt.

## Lizenz

Code (Skripte) unter MIT, Texte unter CC BY 4.0. Siehe [LICENSE](LICENSE).
