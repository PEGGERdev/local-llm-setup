# Harness: Rollen, Wächter, Router, Verträge

Lauffähiger Teil von [docs/orchestrierung.md](../docs/orchestrierung.md). Nur Python-Standardbibliothek, keine Fremdpakete.

| Datei | Zweck |
|---|---|
| [ORCHESTRATOR.md](ORCHESTRATOR.md) | Anweisungen für die Hauptsitzung (Orchestrator) |
| [agents/](agents/) | Rollen als Claude-Code-Subagenten: erkunder, rechercheur, umsetzer, pruefer, chronist |
| [hooks/waechter.py](hooks/waechter.py) | `PreToolUse`-Hook: blockiert gefährliche Aufrufe je Rolle, schreibt Audit-Log |
| [settings.beispiel.json](settings.beispiel.json) | Erlaubnisregeln + Hook-Eintrag für `.claude/settings.json` |
| [router.py](router.py) | Aufgabe → Karten, Aufwand, Risiko, Rollen. Lokal über Ollama, sonst Schlüsselwort-Abgleich |
| [vertrag.py](vertrag.py) | Prüft JSON gegen die Schemas in [vertraege/](vertraege/) |
| [vertraege/](vertraege/) | Vorlagen für Auftrag und Bericht, Schemas für Router und Prüfbericht |
| [eval/](eval/) | Eval-Set-Format und Auswertung |
| [tests/](tests/) | Tests für Wächter, Router, Verträge, Auswertung |

## Tests
```
python -m unittest discover -s harness/tests -v
```

## Einrichten
Siehe [anleitung/05-orchestrierung-einrichten.md](../anleitung/05-orchestrierung-einrichten.md).
