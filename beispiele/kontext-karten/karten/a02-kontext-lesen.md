# Kontext sparsam lesen
Kleinste Menge Kontext, die eine sichere Entscheidung trägt. Reihenfolge:
1. Projekt-`aidocs/README.md` → Spiegelordner-`README.md` → Eintrag in `DATEIEN.md` → Vertrag in `VERTRAEGE.md`.
2. Implementierung, 1 direkter Aufrufer, 1 passender Test.
3. Breiter nur bei geänderter Schnittstelle, Abhängigkeit oder Widerspruch.
Auf Capability-Interfaces vertrauen statt Implementierung neu herzuleiten.
Widerspruch Vertrag↔Code: Aufrufer+Tests prüfen, festhalten ob Altdatenregel, Projekt-Override oder Fehler.
