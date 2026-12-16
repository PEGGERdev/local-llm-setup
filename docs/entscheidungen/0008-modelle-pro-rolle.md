# ADR-0008: Modell pro Rolle: stark anfangen, nach Eval herunterstufen, lokal nur für Klassifizieren und Zusammenfassen

- Status: vorgeschlagen
- Datum: 2026-12-16

## Kontext
Der Laptop hat 4 GB VRAM und 16 GB RAM ([ADR-0004](0004-hardware-dimensionierung.md)). Lokale Modelle sparen Kosten und halten Daten lokal, sind aber kleiner. Das Backup enthält abliterated Modelle ([ADR-0003](0003-modellauswahl-kriterien.md)).

## Optionen
1. **Alles lokal.** Kostenlos, privat. Auf 4 GB VRAM aber nur 3-9B-Modelle, und die werden in langen, mehrstufigen Werkzeug-Abläufen deutlich schwächer (BFCL Multi-Turn, Context Rot).
2. **Alles Cloud, stärkstes Modell.** Beste Qualität, höchste Kosten.
3. **Pro Rolle: mit stärkstem Modell anfangen, nach Eval herunterstufen.** Empfehlung von OpenAI; Anthropic nutzt Opus als Lead und Sonnet als Arbeiter.

## Entscheidung
Option 3. Startbelegung: Router lokal (3-4B, JSON-Schema, Schlüsselwort-Rückfall), Chronist Cloud klein mit Ziel lokal 9B, Orchestrator und Prüfer Cloud stark, Erkunder/Rechercheur/Umsetzer Cloud mittel. Prüfer nutzt ein anderes Modell als der Umsetzer.

Abliterated Modelle werden in keiner Rolle mit Werkzeugen oder Schreibrechten eingesetzt.

## Gründe
- Router und Chronist machen Klassifizieren und Zusammenfassen, das was kleine Modelle laut Anthropic und OpenAI gut und billig können. Fehler dort sind harmlos und werden vom Orchestrator korrigiert.
- Orchestrator und Prüfer entscheiden über das Ergebnis. Dort kostet ein schwaches Modell mehr als es spart.
- Ein anderes Modell als Prüfer senkt die Neigung, das eigene Ergebnis zu bevorzugen (Zheng et al.).
- Abliterated heisst: Ablehnungsverhalten entfernt. In einer Rolle mit Shell entfällt damit eine Schutzschicht, ohne Gewinn.

Ausnahme von "stark anfangen" ist nur der Router: Er hat einen deterministischen Rückfall, verwirft erfundene Karten per Code, und der Orchestrator darf fehlende Karten nachladen. Ein Fehler dort kostet wenig.

## Folgen
- Geschwindigkeit lokal ungemessen. Wird gemessen, bevor der Router im Alltag läuft.
- Jede Herunterstufung braucht einen Eval-Lauf als Beleg und wird hier oder in einem Folge-ADR vermerkt.
