# Arbeitsprotokoll

Laufendes Protokoll: was wann warum passiert ist. Neueste Einträge unten. Entscheidungen mit Folgen stehen ausführlich in [entscheidungen/](entscheidungen/), hier nur der Verweis.

## 2026-12-16: Wissen aus gespeicherten Kurzvideos destilliert
- Gespeicherte Reels zu Coding, Security, Gamedev und lokaler KI durchgesehen.
- Nur Punkte übernommen, die für die Arbeit mit Agenten relevant sind. Gestrichen: Unbelegtes, Werbung, Jailbreak-Prompts, Meinungsbeiträge.
- Alles aus Videos, was nicht selbst geprüft ist, als `[ungeprüft]` markiert.
- Ergebnis: sechs thematische Langfassungen mit einer Routing-Tabelle im README.

## 2026-12-16: Umstellung auf Kontext-Karten
- Problem erkannt: Agenten laden pro Aufgabe ganze Langfassungen.
- Optionen verglichen, Karten + Index gewählt → [ADR-0001](entscheidungen/0001-karten-statt-langdokumente.md).
- 49 Karten geschnitten, `INDEX.md` und kurze `AGENTS.md` als Einstieg geschrieben.
- Langfassungen bleiben wegen ca. 20 verlinkender Projekte → [ADR-0002](entscheidungen/0002-langfassungen-behalten.md).

## 2026-12-16: Modell-Backup geplant
- Kriterien vor der Suche festgelegt → [ADR-0003](entscheidungen/0003-modellauswahl-kriterien.md).
- Model Cards und Dateilisten der Kandidaten geprüft. Zwei verworfen (Teil-Ablation; Original-Quants im Unterordner).
- Hardware ausgelesen, Modellmix danach gewählt → [ADR-0004](entscheidungen/0004-hardware-dimensionierung.md).
- Download-Skript mit Fortsetzen und SHA256-Prüfung geschrieben. Download auf dem Laptop gestartet.

## 2026-12-16: Dieses Repo
- Entschieden, echte Arbeit statt Demo zu dokumentieren → [ADR-0005](entscheidungen/0005-dieses-repo.md).
- Material bereinigt (Pfade, Namen, Domains), Kennzahlen nachgemessen: 6,5- bis 7,9-mal weniger Kontext statt der zuvor geschätzten 10x.

## 2026-12-16: Orchestrierung mit Rollen entworfen
- Quellen verglichen: Anthropic (Agenten-Muster, Research-System, Kontext, Evals), OpenAI (Agenten-Leitfaden), Cognition, LangChain-Benchmark, MAST, Magentic-One, CrewAI, OWASP Agentic Top 10, Prompt-Injection-Muster, LLM-as-a-Judge.
- Orchestrator mit Arbeitern in festem Gerüst gewählt, Schwarm und Frameworks verworfen → [ADR-0006](entscheidungen/0006-orchestrator-worker-mit-geruest.md).
- 7 Rollen mit Vertrag, Web und Repo getrennt → [ADR-0007](entscheidungen/0007-rollen-mit-vertrag-und-trifecta-trennung.md). Modelle pro Rolle → [ADR-0008](entscheidungen/0008-modelle-pro-rolle.md). Prüfung → [ADR-0009](entscheidungen/0009-pruefung-code-zuerst-dann-richter.md). Grenzen im Code → [ADR-0010](entscheidungen/0010-grenzen-im-code-nicht-im-prompt.md).
- Harness gebaut (Wächter-Hook, Router mit Ollama und Rückfall, Verträge, Eval-Auswertung), 30 Tests grün. Karten o01-o05 ergänzt.
- Noch nicht gemessen, ob der Harness besser ist. Siehe Offen.

## 2026-12-18: Anleitung für das lokale LLM-Setup
- Elf Seiten (01 bis 11), `AGENTS.md`, Vorlagen und vier Skripte ergänzt. Zahlen stammen aus dem eigenen [Messprotokoll](06-messen.md#messprotokoll) vom Desktop (RTX 4070 12 GB, 32 GB RAM).
- Skripte in einem leeren Ordner ausprobiert, gefundene Fehler behoben (z. B. nimmt `Expand-Archive` unter PowerShell 5.1 nur eine Datei pro Aufruf).
- Beispiel-Agent in drei Fällen getestet. Der Koordinator legt Karten an, verteilt sie mit dem lokalen Modell aber nicht zuverlässig selbst; die Anleitung sagt das offen.
- Blindtest: Ein frischer Agent ohne Vorwissen folgt nur der Anleitung und meldet jede Stelle, an der er raten müsste. Danach nachgebessert und wiederholt.

## 2026-12-18: Koordinator nur noch lesend
- Der Koordinator schreibt nichts mehr, auch nicht ins Board. Der Planer führt das Board, jeder umsetzende Agent pflegt nur den Status seiner Karte.
- Anlass: Im Test wollte er eine gesperrte Datei per Shell schreiben. Grenzen stehen deshalb in den Rechten, nicht nur im Auftrag ([ADR-0010](entscheidungen/0010-grenzen-im-code-nicht-im-prompt.md)).

## 2026-12-18: Kritiker belegt Behauptungen
- Anlass: Er gab ein README mit einer erfundenen Funktion frei. Jetzt braucht jede Behauptung eine Fundstelle (Ergebnis in [09](09-rollen-und-ablauf.md)).
- Agenten für alle Projekte liegen global, weil opencode Ordner über einem Git-Repo nicht durchsucht.

## Offen
- [ ] Tokens pro Sekunde des 9B-Modells auf dem Laptop messen und in ADR-0004 eintragen.
- [ ] Trefferquote des Karten-Routings stichprobenartig prüfen (bekommt der Agent alle nötigen Regeln?).
- [ ] Abschluss des Downloads: alle Prüfsummen OK? Ergebnis hier eintragen.
- [ ] Eval-Set (20 Aufgaben) anlegen, Harness gegen "nur Karten" messen, als Fallstudie 03 festhalten.
- [ ] Anleitung 01 bis 07 einmal komplett auf einem fremden PC durchführen, mit echten Downloads.
- [ ] Messen, ob das Agenten-Team besser arbeitet als ein einzelner Agent.
- [ ] Router mit lokalem Modell gegen Handauswahl der Karten messen.
