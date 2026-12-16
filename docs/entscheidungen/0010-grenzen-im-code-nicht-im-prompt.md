# ADR-0010: Harte Grenzen im Code (Werkzeugliste, Erlaubnisregeln, Wächter-Hook, Sandbox), nicht im Prompt

- Status: vorgeschlagen
- Datum: 2026-12-16

## Kontext
Bisher stehen Verbote wie "nie ohne Freigabe pushen" in Karten (g02, s04). Ein Modell, das fremde Inhalte liest, kann umgestimmt werden. Der Nx-Vorfall (Karte s04) hat gezeigt, dass Angreifer lokale KI-CLIs mit abgeschalteten Rückfragen gezielt missbrauchen.

## Optionen
1. **Verbote im Prompt.** Kostet nichts, ist aber laut Willison und Beurer-Kellner et al. nicht verlässlich.
2. **Nur Claude-Code-Erlaubnisregeln.** Gut, aber laut Doku keine vollständige Grenze: `deny` auf `git push` greift nicht bei `git -C . push` oder `sh -c '...'`.
3. **Schichten:** Werkzeugliste pro Rolle, Erlaubnisregeln, ein eigener Wächter-Hook, der Kommandos inhaltlich prüft und protokolliert, Sandbox für unbeaufsichtigte Läufe, Mensch bei Risiko hoch.

## Entscheidung
Option 3. Der Wächter ([`harness/hooks/waechter.py`](../../harness/hooks/waechter.py)) ist ein Python-Skript ohne Fremdpakete, läuft als `PreToolUse`-Hook, kennt die Rolle als Argument, blockiert mit Exit-Code 2 und schreibt jede Entscheidung als JSON-Zeile ins Audit-Log. Seine Regeln sind durch Tests abgedeckt.

## Gründe
- Was nie passieren darf, muss unabhängig vom Modell verhindert werden ("least agency", OWASP).
- Ein Skript lässt sich testen, ein Prompt nicht.
- Das Audit-Log macht sichtbar, was Agenten versucht haben, auch wenn es blockiert wurde.

## Folgen
- Der Wächter ist Musterabgleich und fängt nicht jede denkbare Umgehung. Er ergänzt die Sandbox, ersetzt sie nicht.
- Falsch-Positive (harmloses Kommando blockiert) sind möglich. Sie werden im Audit-Log sichtbar und die Regel wird angepasst, mit Test.
- Neue Gefahrenmuster brauchen eine neue Regel plus Test.
