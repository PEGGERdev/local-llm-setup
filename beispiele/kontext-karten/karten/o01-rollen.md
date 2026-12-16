# Rollen im Harness
Langfassung: docs/orchestrierung.md, Abschnitt 5.
- Router (lokal): Karten, Aufwand S/M/L, Risiko. Löst nichts.
- Orchestrator: Ziel → messbares Kriterium, Plan, Aufträge, Ledger. Einziger Kontakt zum Menschen. Ändert nie Code, schreibt nur runs/.
- Erkunder: Repo lesen, kein Web. Rechercheur: Web lesen, kein Repo. Nie beides in einer Rolle.
- Umsetzer: einziger Schreiber, ein Auftrag, eigener Branch, kein Push.
- Prüfer: frischer Kontext, anderes Modell, sieht nur Ziel + Kriterium + Ergebnis. Ändert nichts.
- Chronist: Protokoll + Vorschläge. Karten nie direkt ändern.
- Wächter (Code) prüft jeden Aufruf. Push, Löschen, Kartenänderung: nur Mensch.
