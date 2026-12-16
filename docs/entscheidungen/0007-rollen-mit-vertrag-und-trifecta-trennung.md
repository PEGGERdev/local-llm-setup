# ADR-0007: Rollen mit festem Vertrag und Trennung nach dem "tödlichen Dreigespann"

- Status: vorgeschlagen
- Datum: 2026-12-16

## Kontext
Rollen nur mit Namen ("du bist ein Senior-Entwickler") verbessern wenig. MAST fand, dass klarere Rollenbeschreibungen bei gleichem Modell +9,4 % brachten, aber nur zusammen mit Änderungen am Ablauf. Gleichzeitig ist jeder Agent, der private Daten sieht, fremde Inhalte liest und nach aussen senden kann, per Prompt Injection angreifbar (Willison).

## Optionen
1. **Rollen als Persona** (Rolle, Ziel, Hintergrund wie bei CrewAI). Leicht zu schreiben, regelt aber keine Rechte.
2. **Rollen als Vertrag**: Mandat, Eingabe, Ausgabeformat, Darf/Darf-nicht, Modell, Abbruchbedingung. Rechte technisch durchgesetzt.
3. **Eine allmächtige Rolle mit Prompt-Verboten.** Einfach, aber Verbote im Prompt sind nicht verlässlich.

## Entscheidung
Option 2. Sieben Rollen (Router, Orchestrator, Erkunder, Rechercheur, Umsetzer, Prüfer, Chronist) plus Wächter (Code) und Mensch. Die Rechte-Matrix in [orchestrierung.md](../orchestrierung.md#81-rechte-matrix) teilt das Dreigespann auf: Wer Web liest, sieht nichts Privates und schreibt nichts. Wer Privates sieht, hat kein Web. Senden nach aussen und Push: nur der Mensch.

## Gründe
- Der Auftrag an einen Subagenten braucht laut Anthropic Ziel, Ausgabeformat, Werkzeuge/Quellen und Grenzen. Der Vertrag macht das zur Pflicht.
- Getrennte Erkunder (Code) und Rechercheur (Web) statt eines "Researchers" ist die einfachste Umsetzung von "Dreigespann vermeiden".
- Feste Ausgabeformate (Bericht, Prüfbericht als JSON) erlauben Prüfung durch Code statt durch Lesen.

## Folgen
- Mehr Rollen als nötig wären teuer. Neue Rolle nur, wenn eine bestehende widersprüchliche Rechte bräuchte.
- Erkunder und Rechercheur können nicht direkt kombinieren ("finde im Web, ob unser Code betroffen ist"). Das macht der Orchestrator aus zwei Berichten.
