# Mit LLMs arbeiten: eine nachvollziehbare Referenz

Dieses Repo zeigt, **wie** ich mit grossen Sprachmodellen (LLMs) und KI-Agenten arbeite: planen, Kriterien festlegen, auswählen, entscheiden, prüfen und laufend dokumentieren. Es beruht auf zwei echten Arbeiten, nicht auf einem ausgedachten Beispiel. Abgelehnte Optionen und Grenzen stehen bewusst mit drin, denn daran sieht man am ehesten, ob jemand mit LLMs sorgfältig umgeht.

## Worum es geht

| Fallstudie | Problem | Ergebnis |
|---|---|---|
| [Kontext-Karten für Agenten](docs/fallstudien/01-kontext-karten.md) | Agenten lasen pro Aufgabe lange Regeldokumente und verschwendeten Kontext. | `INDEX.md` als Routing-Tabelle + 49 Karten à 0,3 bis 1,2 KB. Ein Agent liest pro Aufgabe 4,8 bis 5,9 KB statt 38,1 KB, also 6,5- bis 7,9-mal weniger (gemessen, siehe Fallstudie). |
| [Orchestrierung mit Rollen](docs/orchestrierung.md) (Entwurf) | Ein Agent plant, setzt um und prüft sich selbst; keine Rechte-Trennung. | Festes Gerüst mit 7 Rollen, Wächter-Hook im Code, unabhängigem Prüfer und Eval-Set, aus 19 Quellen hergeleitet. Wächter, Router und Verträge mit 30 Tests. Nutzen noch nicht gemessen. |
| [Lokales Modell-Backup](docs/fallstudien/02-lokales-modell-backup.md) | Offene Modelle offline verfügbar halten, aus vertrauenswürdigen Quellen und überprüfbar. | 5 Modelle nach festen Kriterien gewählt, 2 Kandidaten nach Prüfung der Model Cards verworfen, Download-Skript mit SHA256-Prüfung jeder Datei. |

## Aufbau

```
README.md                  Dieses Dokument
docs/
  arbeitsweise.md          Der Ablauf, nach dem ich mit LLMs arbeite
  orchestrierung.md        Rollen, Ablauf, Grenzen, Prüfung (Harness-Design)
  protokoll.md             Laufendes Arbeitsprotokoll (was wann warum)
  entscheidungen/          Entscheidungsprotokolle im ADR-Stil
  fallstudien/             Die zwei Arbeiten im Detail
anleitung/                 Schritt-für-Schritt-Anleitungen für andere
beispiele/kontext-karten/  Ein lauffähiger Auszug des Karten-Systems
skripte/                   PowerShell-Skripte mit Erklärung
harness/                   Lauffähiger Harness: Rollen, Wächter-Hook, Router, Verträge, Eval
```

## Wo anfangen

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
