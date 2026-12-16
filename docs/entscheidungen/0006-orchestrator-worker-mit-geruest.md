# ADR-0006: Orchestrator mit Arbeitern in festem Gerüst statt Schwarm oder Framework

- Status: vorgeschlagen
- Datum: 2026-12-16

## Kontext
Bisher arbeitet ein Agent allein mit den Kontext-Karten ([ADR-0001](0001-karten-statt-langdokumente.md)). Er plant, setzt um und prüft sich selbst. Gewünscht: bessere Antworten, mehr Kontrolle, mehr Sicherheit durch genau beschriebene Rollen. Messbares Ziel und Details: [orchestrierung.md](../orchestrierung.md).

## Optionen
1. **Status quo: ein Agent + Karten.** Billig, ein Kontext. Aber keine unabhängige Prüfung und keine Rechte-Trennung.
2. **Orchestrator mit Arbeitern in festem Ablauf.** Ein Lead plant und führt zusammen, Arbeiter mit engem Auftrag, unabhängiger Prüfer. Anthropic mass +90,2 % gegenüber einem Agenten bei Recherche, bei rund 15-fachem Tokenverbrauch.
3. **Schwarm (Agenten übergeben sich gegenseitig).** Im LangChain-Benchmark leicht besser als Supervisor, aber niemand hat den Überblick, Rechte und Abbruch schwer zu kontrollieren.
4. **Framework (CrewAI, LangGraph, AutoGen).** Fertige Bausteine, aber neue Abhängigkeit, verdeckte Prompts, Lieferkettenrisiko (siehe Karte s04).
5. **Mehrere schreibende Agenten parallel.** Schnell, aber laut Cognition widersprüchliche implizite Entscheidungen.

## Entscheidung
Option 2, mit diesen Einschränkungen:
- Der Ablauf ist fest (Workflow), das Modell entscheidet nur innerhalb eines Schritts.
- Parallel laufen nur lesende Rollen. Geschrieben wird in einem Faden.
- Rollen reden nur mit dem Orchestrator, über Dateien im Lauf-Ordner.
- Stufe S (einfache Aufgaben) bleibt praktisch Option 1 plus Prüfer.
- Gebaut direkt mit Claude-Code-Subagenten, Hooks und kleinen Python-Skripten ohne Fremdpakete.

## Gründe
- Anthropic und OpenAI empfehlen beide, einfach anzufangen und nur bei messbarem Nutzen aufzuteilen. Das feste Gerüst ist die einfachste Form, die Rechte-Trennung und unabhängige Prüfung erlaubt.
- MAST zeigt: Multi-Agenten-Systeme scheitern meist an unklarer Spezifikation und fehlender Prüfung, nicht am Modell. Genau das adressieren feste Rollen und ein Prüfer.
- Cognitions Einwand trifft parallele Schreiber, nicht parallele Leser. Deshalb ein schreibender Faden.
- Die gute Idee aus Frameworks (Ledger aus Magentic-One, Rolle/Ziel aus CrewAI, unverändertes Weiterreichen aus LangGraph) lässt sich ohne die Abhängigkeit übernehmen.

## Folgen
- Mehr Tokens pro Aufgabe. Gegenmittel: Stufe S als Standard.
- Neue Dateien zu pflegen: Rollendateien, Verträge, Wächter, Router.
- Offenes Risiko: Nutzen ist nicht gemessen. Wenn das Eval-Set keinen Vorteil gegenüber Option 1 zeigt, wird der Harness für diese Aufgabenart nicht genutzt.

Quellen: [orchestrierung.md, Abschnitt Quellen](../orchestrierung.md#quellen) (A1, A2, O1, C1, L1, M1, M2, CR1).
