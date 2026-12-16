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

## Offen
- [ ] Tokens pro Sekunde des 9B-Modells auf dem Laptop messen und in ADR-0004 eintragen.
- [ ] Trefferquote des Karten-Routings stichprobenartig prüfen (bekommt der Agent alle nötigen Regeln?).
- [ ] Abschluss des Downloads: alle Prüfsummen OK? Ergebnis hier eintragen.
