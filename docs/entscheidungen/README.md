# Entscheidungsprotokolle (ADR)

Jede Entscheidung mit Folgen bekommt ein kurzes Protokoll. Format nach Michael Nygards "Architecture Decision Records": Kontext, Optionen, Entscheidung, Gründe, Folgen. Verworfene Optionen bleiben drin. Wird eine Entscheidung geändert, entsteht ein neues ADR, das das alte ersetzt.

| Nr. | Titel | Status |
|---|---|---|
| [0001](0001-karten-statt-langdokumente.md) | Kleine Karten + Routing-Tabelle statt langer Regeldokumente | angenommen |
| [0002](0002-langfassungen-behalten.md) | Langfassungen nicht löschen | angenommen |
| [0003](0003-modellauswahl-kriterien.md) | Harte Kriterien für die Modellauswahl | angenommen |
| [0004](0004-hardware-dimensionierung.md) | Modellgrösse nach gemessener Hardware | angenommen |
| [0005](0005-dieses-repo.md) | Dieses Repo: echte Arbeit dokumentieren statt Demo-Projekt | angenommen |
| [0006](0006-orchestrator-worker-mit-geruest.md) | Orchestrator mit Arbeitern in festem Gerüst statt Schwarm oder Framework | vorgeschlagen |
| [0007](0007-rollen-mit-vertrag-und-trifecta-trennung.md) | Rollen mit festem Vertrag und Trennung nach dem "tödlichen Dreigespann" | vorgeschlagen |
| [0008](0008-modelle-pro-rolle.md) | Modell pro Rolle: stark anfangen, nach Eval herunterstufen | vorgeschlagen |
| [0009](0009-pruefung-code-zuerst-dann-richter.md) | Unabhängiger Prüfer, Code-Prüfungen vor LLM-Urteil, Eval-Set | vorgeschlagen |
| [0010](0010-grenzen-im-code-nicht-im-prompt.md) | Harte Grenzen im Code, nicht im Prompt | vorgeschlagen |

Vorlage: [vorlage.md](vorlage.md)
