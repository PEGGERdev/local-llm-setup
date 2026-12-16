# Rechte und Dreigespann
Nie in einer Rolle zusammen: private Daten + fremde Inhalte (Web, fremde Repos, Pakete) + Kanal nach aussen.
- Rolle bekommt nur die Werkzeuge ihres Auftrags (`tools:` in der Rollendatei). Keine Subagenten aus Subagenten.
- Wächter blockiert: Push, rekursives Löschen, Secrets, Netzwerk aus Shell, Paketinstallation, Schreiben in .claude/, harness/, Karten, .git/.
- Blockiert → nicht umgehen (kein sh -c, kein anderer Pfad), als Blocker melden.
- Unbeaufsichtigt nur in Sandbox/Container. Erlaubnisregeln allein sind keine Grenze.
- Keine abliterated Modelle in Rollen mit Werkzeugen.
