# Testen: Vorgehen
Jede neue/geänderte Funktion braucht einen automatisierten Nachweis, den die KI selbst ausführt.
1. Echten Einstieg + Soll je Fall (Ausgangszustand, Auslöser, Ergebnis) notieren; vorhandenen Test + Befehl finden.
2. Echte interne Module, nur äussere Grenze kontrollieren (Test-DB, Fake-HTTP, synthetische Antworten, Geräteadapter). Uhr/Zufall injizieren.
3. Jeder Test eigene Daten; Prozesse, Listener, Temp-Daten aufräumen. Auf Zustand warten statt sleep.
4. Kleinster Test, der den Vertrag belegt. Bugfix: erst Fehler reproduzieren, dann gleiche Prüfung grün.
5. Gezielter Test → betroffene Suite → Build/Lint/Typecheck/CI. Rot: Logs/Trace lesen, Ursache fixen, nicht skippen.
Unabhängig von Reihenfolge, Produktionsdaten, persönlichen Zugängen. Web: Playwright, über Rolle/Beschriftung, Netzwerk mocken.
Was pro Teil prüfen: t02-testmatrix.md
