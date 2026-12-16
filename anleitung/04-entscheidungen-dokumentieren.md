# Entscheidungen dokumentieren (ADR)

## Wann
Wenn eine Entscheidung später Fragen aufwerfen wird: "Warum haben wir das so gemacht?" Faustregel: Es gab mindestens zwei ernsthafte Optionen, oder die Entscheidung ist schwer rückgängig zu machen.

## Wie
1. Kopiere die [Vorlage](../docs/entscheidungen/vorlage.md) als `NNNN-kurzer-titel.md`.
2. **Kontext:** Problem und messbares Ziel. Ohne Ziel kann niemand die Entscheidung später bewerten.
3. **Optionen:** mindestens zwei, jeweils mit ehrlichem Nachteil. Eine Option ohne Nachteil ist schlecht untersucht.
4. **Entscheidung + Gründe:** warum diese, und warum *nicht* die anderen.
5. **Folgen:** was jetzt gepflegt werden muss, welche Risiken offen bleiben.
6. Zeile in die Übersicht `docs/entscheidungen/README.md`.

## Mit LLM
Ein LLM kann Optionen sammeln und das ADR formulieren. Die Entscheidung und die Gründe kommen von dir. Lass dir zu jeder Option die stärksten Gegenargumente nennen.

## Ändern
Nie ein angenommenes ADR umschreiben. Neues ADR anlegen, altes auf "ersetzt durch ADR-XXXX" setzen. So bleibt nachvollziehbar, was wann galt.
