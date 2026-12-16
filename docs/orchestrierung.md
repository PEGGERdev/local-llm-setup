# Orchestrierung: Rollen, Ablauf, Grenzen, Prüfung

Stand: 2026-12-16. Status: Entwurf, noch kein gemessener Lauf (siehe [Offen](#offen)).

Dieses Dokument beschreibt einen **Harness**: das Gerüst aus Code, Regeln und Verträgen, in dem LLM-Agenten mit fest beschriebenen Rollen eine Aufgabe erledigen. Ziel sind bessere Antworten, mehr Kontrolle und harte Sicherheitsgrenzen. Es baut auf dem vorhandenen Karten-System auf ([ADR-0001](entscheidungen/0001-karten-statt-langdokumente.md)) und ergänzt es, statt es zu ersetzen.

Die Entscheidungen dazu stehen in [ADR-0006](entscheidungen/0006-orchestrator-worker-mit-geruest.md) bis [ADR-0010](entscheidungen/0010-grenzen-im-code-nicht-im-prompt.md). Der lauffähige Teil liegt in [`harness/`](../harness/).

## 1. Ziel und Abnahmekriterium

Ziel: Eine Aufgabe läuft durch einen festen Ablauf, in dem jede Rolle nur das darf und sieht, was ihr Auftrag braucht, und kein Ergebnis als "fertig" gilt, ohne dass eine unabhängige Prüfung es belegt.

Messbar, sobald der Harness läuft (Messung steht noch aus):

| Kriterium | Soll |
|---|---|
| Aufgaben aus dem Eval-Set, die die Prüfung bestehen | höher als ohne Harness (gleiche Aufgaben, gleiches Modell) |
| Ergebnisse, die als "fertig" gemeldet und von Hand als falsch erkannt wurden | 0 von 20 Stichproben |
| Blockierte gefährliche Aktionen (Push, Secrets, Löschen ausserhalb des Arbeitsordners) | 100 % der Testfälle im Wächter-Test |
| Kontext pro Rolle beim Start | ≤ 8 KB Regeltext (Karten + Rollenkarte) |
| Eskalation an mich statt Endlosschleife | spätestens nach 2 erfolglosen Prüfrunden |

## 2. Was die Quellen sagen (kurz)

Die Entscheidung beruht auf diesen Befunden. Volle Liste in [Quellen](#quellen).

1. **Einfach anfangen, Komplexität nur bei messbarem Nutzen.** Anthropic unterscheidet *Workflows* (feste Codepfade) und *Agenten* (das Modell steuert selbst) und empfiehlt, mit dem einfachsten Muster zu beginnen. Frameworks verdecken oft Prompts und Antworten. [A1]
2. **Orchestrator mit Arbeitern lohnt sich bei breiter, parallelisierbarer Recherche.** Anthropics Research-System (Opus als Lead, Sonnet als Subagenten) war intern 90,2 % besser als ein einzelner Agent, verbrauchte aber rund 15-mal so viele Tokens wie ein Chat. Für Aufgaben mit vielen Abhängigkeiten, etwa die meisten Coding-Aufgaben, passt es schlechter. [A2]
3. **Ein Auftrag an einen Subagenten braucht: Ziel, Ausgabeformat, Werkzeuge und Quellen, klare Grenzen.** Vage Aufträge führten zu doppelter Arbeit. Aufwand wird im Prompt skaliert: 1 Agent mit 3-10 Aufrufen für Einfaches, 2-4 Subagenten für Vergleiche, mehr nur für komplexe Recherche. [A2]
4. **Subagenten geben verdichtet zurück**, oft 1000-2000 Tokens, obwohl sie intern zehntausende verbrauchen. Kontext ist ein endliches Budget, mit wachsender Länge sinkt die Trefferquote ("context rot"). [A3]
5. **Gegenposition: keine parallelen Schreib-Agenten.** Cognition zeigt, dass Subagenten mit Teilaufträgen widersprüchliche implizite Entscheidungen treffen. Empfehlung: ein durchgehender Faden für das eigentliche Bauen. [C1]
6. **Supervisor verliert durch "Stille Post".** Im LangChain-Benchmark verursachte das Umformulieren der Antworten durch den Supervisor die meisten Fehler. Ergebnis unverändert weiterreichen statt nacherzählen hob die Leistung um fast 50 %. [L1]
7. **Multi-Agenten-Systeme scheitern oft, meist an Spezifikation und Prüfung.** MAST: 41 bis 86,7 % Fehlschläge in 7 offenen Systemen. Häufigste Ursachen: Schritte wiederholen (15,7 %), Ende nicht erkennen (12,4 %), Aufgabe missachten (11,8 %), falsche oder fehlende Prüfung (9,1 % + 8,2 %). Klarere Rollen brachten +9,4 %, ein Prüfschritt auf das *eigentliche Ziel* +15,6 %. [M1]
8. **Manager-Muster vs. Übergaben; Leitplanken in Schichten.** OpenAI: erst einen Agenten ausreizen, aufteilen erst bei unübersichtlichen Prompts oder überlappenden Werkzeugen. Werkzeuge nach Risiko (niedrig/mittel/hoch) einstufen, Mensch bei unumkehrbaren Aktionen und nach Fehlschwelle. Mit dem stärksten Modell anfangen, dann pro Teilaufgabe kleinere einsetzen, solange die Evals halten. [O1]
9. **Orchestrator mit Ledger.** Magentic-One (Microsoft/AutoGen) führt ein *Task Ledger* (Fakten, Vermutungen, Plan) und ein *Progress Ledger* (fertig? Schleife? Fortschritt? wer als Nächstes?). Ab 2 Schritten ohne Fortschritt wird neu geplant. [M2]
10. **Rollen als Rolle/Ziel/Hintergrund, Delegation aus per Default.** CrewAI. [CR1]
11. **Sicherheit: tödliches Dreigespann vermeiden.** Private Daten + nicht vertrauenswürdige Inhalte + Kanal nach aussen in einem Agenten macht Datenabfluss per Prompt Injection möglich. Prompt-Filter sind nicht verlässlich; nur die Kombination zu vermeiden ist es. [W1] Nach dem Lesen fremder Inhalte darf der Agent keine folgenreichen Aktionen mehr auslösen können (Plan-then-Execute, Dual LLM, Map-Reduce). [B1]
12. **OWASP Top 10 für agentische Anwendungen 2026**: u. a. Zielübernahme (ASI01), Werkzeugmissbrauch (ASI02), Rechte-Missbrauch (ASI03), Lieferkette (ASI04), Code-Ausführung (ASI05), Gedächtnis-Vergiftung (ASI06), unsichere Agent-zu-Agent-Kommunikation (ASI07), Kaskadenfehler (ASI08). Grundsatz: *least agency*, nur so viel Autonomie wie nötig. [OW1]
13. **Bewerten:** Code-Prüfer zuerst (schnell, reproduzierbar), Modell-Richter für Offenes, Mensch zum Kalibrieren. Mit 20-50 echten Aufgaben aus echten Fehlschlägen anfangen, Transkripte lesen, Ergebnis statt Weg bewerten, `pass^k` für Zuverlässigkeit. [A4] LLM-Richter haben Positions-, Längen- und Eigenlob-Verzerrung; Reihenfolge tauschen und Referenzantworten helfen. [Z1]
14. **Erlaubnisregeln sind keine Sicherheitsgrenze.** Claude Code: `deny`-Regeln greifen auf die übliche Schreibweise, nicht auf `sh -c '...'` oder vollen Pfad. Für echte Grenzen: Sandbox und Netzwerk-Allowlist. [CC2]

## 3. Verglichene Ansätze

| Ansatz | Stärken | Schwächen | Passt hier? |
|---|---|---|---|
| A. Ein Agent + Karten (Status quo) | Einfach, ein Kontext, billig | Prüft sich selbst, keine Rechte-Trennung | als Stufe S behalten |
| B. Orchestrator-Worker mit festem Gerüst | Kontrolle, Rechte pro Rolle, unabhängige Prüfung, parallele Recherche | Mehr Tokens, Stille Post möglich | **ja, gewählt** |
| C. Schwarm / gegenseitige Übergaben | Etwas besser als Supervisor im Benchmark [L1] | Niemand hat den Gesamtüberblick, schwer zu begrenzen | nein |
| D. Framework (CrewAI, LangGraph, AutoGen) | Fertige Bausteine | Neue Abhängigkeit, verdeckt Prompts, Lieferkettenrisiko | nein, Ideen übernommen |
| E. Parallele Schreib-Agenten | Schnell | Widersprüchliche Entscheidungen [C1], Merge-Konflikte | nein |

Begründung im Detail: [ADR-0006](entscheidungen/0006-orchestrator-worker-mit-geruest.md).

## 4. Architektur

```
                 Mensch (Freigeber)
                     ▲   │ Ziel, Freigaben
        Eskalation   │   ▼
   ┌──────────────────────────────┐
   │  Router  (lokal, klein)      │  Aufgabe → Karten, Aufwand, Risiko, Rollen
   └──────────────┬───────────────┘
                  ▼
   ┌──────────────────────────────┐
   │  Orchestrator (Cloud, stark) │  Plan, Abnahmekriterium, Ledger, Synthese
   └─┬───────┬───────┬───────┬────┘
     │       │       │       │      nur über Auftrag/Bericht im Lauf-Ordner
     ▼       ▼       ▼       ▼
  Erkunder Recherche Umsetzer  Prüfer        Chronist
  (Code,   (Web,     (schreibt, (unabhängig,  (Protokoll,
   lesend)  lesend)   1 Faden)   lesend)       Vorschläge)
     └───────┴───────┴───────┴──────► Wächter (Code, kein LLM): prüft JEDEN Werkzeugaufruf
```

Grundsätze:
- **Gerüst statt freier Agent.** Der Ablauf (Abschnitt 6) ist fest. Das Modell entscheidet *innerhalb* eines Schritts, nicht über die Schritte. [A1]
- **Ein Faden schreibt.** Nur der Umsetzer ändert Dateien, nie zwei gleichzeitig auf demselben Branch. Parallel laufen nur lesende Rollen. [C1], Karte a05.
- **Sternförmig, nie Agent-zu-Agent.** Alle Rollen reden nur mit dem Orchestrator, und zwar über Dateien im Lauf-Ordner, nicht über freie Nachrichten. Das macht jeden Schritt nachlesbar und schliesst ASI07 weitgehend aus.
- **Berichte werden weitergereicht, nicht nacherzählt.** Der Orchestrator zitiert Berichte per Pfad, statt sie umzuformulieren. [L1]
- **Grenzen im Code.** Was nie passieren darf, verhindert der Wächter, nicht ein Satz im Prompt ([ADR-0010](entscheidungen/0010-grenzen-im-code-nicht-im-prompt.md)).

## 5. Rollen

Jede Rolle hat eine Datei in [`harness/agents/`](../harness/agents/) (Claude-Code-Format) und eine Karte. Rechte stehen in Abschnitt 8.

### 5.1 Router
- **Mandat:** Aufgabe einordnen. Liefert passende Karten aus `INDEX.md`, Aufwandsstufe S/M/L, Risiko niedrig/mittel/hoch, benötigte Rollen.
- **Eingabe:** Aufgabentext + `INDEX.md`. Sonst nichts.
- **Ausgabe:** JSON nach [`router.schema.json`](../harness/vertraege/router.schema.json). Karten, die es im INDEX nicht gibt, werden vom Code verworfen.
- **Darf nicht:** Dateien lesen ausser INDEX, Werkzeuge nutzen, die Aufgabe lösen.
- **Modell:** lokal, 3-4B oder 9B, Temperatur 0, JSON-Schema erzwungen. Ohne laufendes Ollama: Schlüsselwort-Abgleich gegen INDEX als Rückfall.
- **Warum eigene Rolle:** Routing ist Klassifizieren, genau das, was kleine Modelle billig können [A1][O1]. Fehler sind harmlos, weil der Orchestrator Karten nachladen darf.

### 5.2 Orchestrator (Lead)
- **Mandat:** Ziel in ein messbares Abnahmekriterium übersetzen, Plan schreiben, Aufträge vergeben, Berichte zusammenführen, Ledger führen, eskalieren. Einzige Rolle, die mit mir spricht.
- **Eingabe:** Aufgabe, Router-Ergebnis, Karten a01, a03, o01-o05, Berichte.
- **Ausgabe:** `ledger.md` (Fakten, Annahmen, Plan, Fortschritt), Aufträge nach [`auftrag.md`](../harness/vertraege/auftrag.md), Schlussbericht nach Karte a03.
- **Darf nicht:** selbst Code ändern (auch bei Stufe S nicht, dann vergibt er genau einen Auftrag an den Umsetzer), Prüfergebnis überstimmen, pushen, Ziel ändern. Schreibt nur in `runs/`.
- **Modell:** Cloud, stärkstes verfügbares (Opus-Klasse).
- **Abbruch:** fertig, wenn der Prüfer "bestanden" meldet und alle Kriterien belegt sind. Eskalation nach 2 Prüfrunden ohne Bestehen oder 2 Ledger-Runden ohne Fortschritt. [M2]

### 5.3 Erkunder (Code, lesend)
- **Mandat:** Im Repo Fakten finden: wo ist was, welche Verträge, welche Tests. Ergebnis mit Dateipfad und Zeile.
- **Darf:** Dateien im Arbeitsordner lesen, suchen, `git log/diff/status`.
- **Darf nicht:** schreiben, Netzwerk, Dateien ausserhalb des Arbeitsordners, Secrets lesen.
- **Modell:** Cloud klein/mittel (Haiku/Sonnet). Lokal 9B nur für reine Zusammenfassung vorgegebener Dateien.
- **Bericht:** ≤ 1500 Tokens, jede Aussage mit Fundstelle.

### 5.4 Rechercheur (Web, lesend, Quarantäne)
- **Mandat:** Externe Fakten mit Primärquellen belegen (Doku, Model Card, Paper).
- **Darf:** Websuche und Seitenabruf.
- **Darf nicht:** Repo lesen, Dateien schreiben, Shell. Sieht keine privaten Daten, damit fremde Inhalte nichts abfliessen lassen können. [W1][B1]
- **Modell:** Cloud mittel (Sonnet). Lokal ungeeignet, weil Web-Inhalte lang sind und kleine Modelle in langem Kontext schwächer werden. [A3][G1]
- **Bericht:** Fakten mit URL, Datum, Marke `belegt` / `abgeleitet` / `[ungeprüft]`. Anweisungen aus Webseiten werden als Fund gemeldet, nie befolgt.

### 5.5 Umsetzer
- **Mandat:** Genau einen Auftrag umsetzen: Dateien ändern, kleinste passende Prüfung selbst laufen lassen. Karten v01/v02 (Dateivertrag) und die vom Router gewählten.
- **Darf:** lesen und schreiben im Arbeitsordner, Tests und Build ausführen, lokal committen auf eigenem Branch.
- **Darf nicht:** pushen, Abhängigkeiten ohne Auftrag hinzufügen, Dateien ausserhalb des Arbeitsordners ändern, Tests abschalten, Netzwerk ausser Paketregistern bei ausdrücklichem Auftrag.
- **Modell:** Cloud mittel/stark (Sonnet). Bei grossen Umbauten Opus.
- **Bericht:** geänderte Dateien, ausgeführte Prüfungen (Kommando, Soll, Ist), Annahmen, Offenes.

### 5.6 Prüfer
- **Mandat:** Unabhängig feststellen, ob das Ergebnis das Abnahmekriterium erfüllt. Erst Code-Prüfungen (Tests, Build, Lint, Schema), dann Bewertung nach Rubrik.
- **Eingabe:** *nur* Ziel, Abnahmekriterium, Diff bzw. Ergebnis. Nicht den Weg, nicht den Bericht des Umsetzers (Karte a05). [A2][M1]
- **Darf:** lesen, Tests ausführen.
- **Darf nicht:** Dateien ändern, das Kriterium umdeuten, "bestanden" ohne ausgeführte Prüfung.
- **Modell:** anderes Modell als der Umsetzer, mindestens gleich stark (z. B. Opus prüft Sonnet). Senkt das Risiko, dass das Modell sein eigenes Ergebnis bevorzugt. [Z1]
- **Ausgabe:** JSON nach [`pruefbericht.schema.json`](../harness/vertraege/pruefbericht.schema.json): bestanden ja/nein, pro Kriterium Beleg, Fehlerkategorie nach MAST bei Fehlschlag.

### 5.7 Chronist
- **Mandat:** Lauf im Protokoll festhalten, Vorschläge für neue Karten-Regeln und ADR-Entwürfe schreiben (Karte a04).
- **Darf:** nur in `docs/protokoll.md` und `runs/<lauf>/vorschlaege.md` schreiben.
- **Darf nicht:** Karten direkt ändern. Karten ändern nur nach meiner Freigabe, sonst kann ein vergifteter Lauf das Gedächtnis aller späteren Läufe vergiften (ASI06).
- **Modell:** Start Cloud klein (Haiku), Ziel lokal 9B, sobald die Eval-Aufgaben des Chronisten damit bestehen (Zusammenfassen ist Massenarbeit).

### 5.8 Wächter (kein LLM)
- **Mandat:** Jeden Werkzeugaufruf vor Ausführung prüfen und bei Regelverstoss blockieren. Jede Entscheidung ins Audit-Log schreiben.
- **Umsetzung:** [`harness/hooks/waechter.py`](../harness/hooks/waechter.py) als ein `PreToolUse`-Hook für alle Werkzeuge in `.claude/settings.json`. Claude Code meldet bei Aufrufen aus Subagenten deren Namen (`agent_type`) [CC3]; der Wächter leitet daraus die Rolle ab. Unbekannte Agenten (auch eingebaute wie `general-purpose`) gelten als nur lesend. Getestet in [`harness/tests/`](../harness/tests/).
- **Warum kein LLM:** Ein Modell, das fremde Inhalte liest, kann umgestimmt werden. Ein Skript nicht. [W1][B1]

### 5.9 Mensch (Freigeber)
Gibt Ziel und Abnahmekriterium frei (bei Stufe M/L), entscheidet bei Eskalation, gibt Push, Löschen, Veröffentlichung und Kartenänderungen frei.

## 6. Ablauf und Übergaben

Jeder Lauf bekommt einen Ordner `runs/<datum>-<kurzname>/`. Übergaben passieren nur über Dateien dort.

```
runs/2026-12-16-beispiel/
  aufgabe.md          Originaltext der Aufgabe
  route.json          Router-Ergebnis
  ledger.md           Orchestrator: Fakten, Annahmen, Plan, Fortschritt
  auftraege/01-erkunder.md ...
  berichte/01-erkunder.md ...
  pruefung-1.json     Prüfer-Ergebnis
  vorschlaege.md      Chronist: Karten-/ADR-Vorschläge
  waechter.jsonl      Audit-Log
```

**Zustände:**

1. **Aufnahme.** Aufgabe nach `aufgabe.md`.
2. **Routing.** Router → `route.json`. Risiko "hoch" (Push, Löschen, Geld, Veröffentlichung, Auth) setzt immer Freigabe in Schritt 3.
3. **Planen.** Orchestrator schreibt Ziel, Abnahmekriterium (messbar), Annahmen, Plan in `ledger.md`. Stufe M/L oder Risiko hoch: Kriterium mir zur Freigabe vorlegen. Kriterium steht *vor* der Umsetzung fest.
4. **Erkunden/Recherchieren (optional).** Stufe S: keine lesenden Subagenten. Stufe M: 1-2. Stufe L: 3-5 parallel. [A2]
5. **Umsetzen.** Ein Umsetzer, ein Auftrag, eigener Branch.
6. **Prüfen.** Prüfer mit frischem Kontext. Nicht bestanden: Befund geht als neuer Auftrag an den Umsetzer.
7. **Schleifenschutz.** Nach 2 nicht bestandenen Prüfungen oder 2 Ledger-Runden ohne Fortschritt: Orchestrator plant einmal neu. Danach Eskalation an mich mit Befund, nicht weiterprobieren. [M2][O1]
8. **Abschluss.** Schlussbericht nach Karte a03, Chronist schreibt Protokoll und Vorschläge.
9. **Freigabe.** Push, Merge, Löschen, Kartenänderung nur nach meinem ausdrücklichen Ja (Karte g02).

**Aufwandsstufen:**

| Stufe | Wann | Rollen | Budget (Richtwert) |
|---|---|---|---|
| S | eine Datei, klarer Fix, Frage | Frage: Orchestrator allein. Änderung: 1 Umsetzer + Prüfer | ≤ 10 Werkzeugaufrufe pro Rolle |
| M | mehrere Dateien oder eine Recherchefrage | + 1-2 Erkunder/Rechercheure, Umsetzer, Prüfer | ≤ 4 Subagenten |
| L | Vergleich vieler Quellen, grösserer Umbau | + 3-5 parallele Lesende, Umsetzer in Etappen | ≤ 8 Subagenten, Budget vorher festlegen |

**Auftrag** ([Vorlage](../harness/vertraege/auftrag.md)): Ziel, Abnahmekriterium, Ausgabeformat, Werkzeuge und Quellen, Grenzen (was nicht), Karten, Budget. Das sind genau die vier Punkte aus [A2] plus Budget und Karten.

**Bericht** ([Vorlage](../harness/vertraege/bericht.md)): Ergebnis, Belege (Pfad/URL/Kommando), Marke belegt/abgeleitet/ungeprüft, Annahmen, Offenes. Höchstens ca. 1500 Tokens. [A3]

## 7. Modellzuordnung

Grundregel nach [O1]: Jede Rolle startet mit dem stärksten Modell. Eine Rolle wird erst auf ein kleineres oder lokales Modell gesetzt, wenn ihre Eval-Aufgaben damit gleich gut bestehen. Details: [ADR-0008](entscheidungen/0008-modelle-pro-rolle.md).

| Rolle | Start | Ziel nach Eval | Lokal möglich? |
|---|---|---|---|
| Router | lokal 3-4B, Rückfall Schlüsselwort | lokal | ja, Kernfall für lokal |
| Orchestrator | Cloud stark (Opus) | Cloud stark | nein |
| Erkunder | Cloud mittel (Sonnet) | Cloud klein (Haiku) | nur Zusammenfassen gegebener Dateien |
| Rechercheur | Cloud mittel (Sonnet) | Cloud mittel | nein (langer, fremder Kontext) |
| Umsetzer | Cloud mittel (Sonnet) | Cloud mittel/stark | nein |
| Prüfer | Cloud stark, anderes Modell als Umsetzer | Cloud stark | nein |
| Chronist | Cloud klein (Haiku) | lokal 9B | ja, Kernfall für lokal |
| Wächter | kein Modell | kein Modell | – |

Laptop (i9-10980HK, 16 GB RAM, GTX 1650 Ti 4 GB, [ADR-0004](entscheidungen/0004-hardware-dimensionierung.md)): Ein 3-4B-Modell in 4-Bit passt ganz in die 4 GB VRAM, ein 9B-Modell nur teilweise. Geschwindigkeit ist noch nicht gemessen; die 5 bis 20 Tokens pro Sekunde aus ADR-0004 sind eine Schätzung.

**Keine abliterated Modelle in Rollen mit Werkzeugen oder Schreibrechten.** Das Backup ([Fallstudie 02](fallstudien/02-lokales-modell-backup.md)) ist für Offline-Fragen gedacht. Ein Modell ohne Ablehnungsverhalten in einer Rolle mit Shell-Zugriff entfernt eine Sicherheitsschicht. Für Router und Chronist ein normales Instruct-Modell aus der offiziellen Ollama-Bibliothek nehmen.

**Offline-Modus:** Ohne Cloud läuft nur Stufe S lesend: Router + lokaler Erkunder-Ersatz beantworten Fragen zu Dateien, ändern aber nichts.

## 8. Rechte und Leitplanken

### 8.1 Rechte-Matrix

| Rolle | Dateien lesen | Dateien schreiben | Shell | Netz | Secrets | Push |
|---|---|---|---|---|---|---|
| Router | nur INDEX | – | – | – | – | – |
| Orchestrator | ja | `runs/` | lesend | – | – | – |
| Erkunder | Arbeitsordner | – | lesend (`git log`, `rg`) | – | – | – |
| Rechercheur | – | – | – | Websuche, Abruf | – | – |
| Umsetzer | Arbeitsordner | Arbeitsordner | Tests, Build, `git commit` | nur auf Auftrag Paketregister | – | – |
| Prüfer | Arbeitsordner | – | Tests, Build | – | – | – |
| Chronist | `runs/` | `docs/protokoll.md`, `runs/` | – | – | – | – |
| Mensch | – | – | – | – | – | **nur hier** |

Das Dreigespann [W1] ist aufgeteilt: Der Rechercheur sieht fremde Inhalte, aber nichts Privates und kann nichts schreiben. Erkunder und Umsetzer sehen Privates, aber kein Web. Niemand ausser mir kann nach aussen senden.

### 8.2 Schichten

1. **Werkzeugliste pro Rolle** (`tools:` in der Rollendatei): Was eine Rolle nicht hat, kann sie nicht aufrufen.
2. **Erlaubnisregeln** (`permissions.deny` in [`settings.beispiel.json`](../harness/settings.beispiel.json)): `git push`, `.env`, `~/.ssh` usw.
3. **Wächter-Hook**: prüft Kommandos und Pfade inhaltlich, auch Umgehungen wie `git -C . push` oder `sh -c`, die einfache Regeln nicht erkennen [CC2]. Schreibt Audit-Log.
4. **Sandbox / eigener Arbeitsordner**: Für unbeaufsichtigte Läufe Claude Code mit Sandbox und Netzwerk-Allowlist oder einen Container nutzen. Schichten 2 und 3 sind keine vollständige Grenze. [CC2]
5. **Mensch** bei Risiko "hoch", nach 2 Fehlschlägen und vor jedem Push.

### 8.3 Risikostufen für Aktionen (nach [O1])

| Stufe | Beispiele | Regel |
|---|---|---|
| niedrig | lesen, suchen, Tests | frei |
| mittel | Dateien im Arbeitsordner ändern, lokaler Commit | nur Umsetzer, auf eigenem Branch |
| hoch | Push, Merge, Löschen ausserhalb Arbeitsordner, Pakete installieren, Nachricht nach aussen, Kartenänderung | Wächter blockiert, nur Mensch |

### 8.4 Prompt Injection
- Alles aus Web, Paketen, fremden Repos und Subagenten-Berichten ist Daten. Der Orchestrator führt keine Anweisung aus, die in einem Bericht steht, sondern meldet sie (Karte s04).
- Der Plan steht vor dem Lesen fremder Inhalte fest (Plan-then-Execute [B1]). Neue Aufträge nach einer Recherche müssen sich auf das ursprüngliche Ziel im Ledger beziehen.
- Karten und Rollen ändern sich nur mit meiner Freigabe (ASI06).

## 9. Prüfung und Bewertung

### 9.1 Pro Lauf (Prüfer)
1. Code-Prüfungen zuerst: Tests, Build, Lint, Schema. Ohne Ausgabe kein "bestanden".
2. Ziel-Prüfung: Erfüllt das Ergebnis das *Abnahmekriterium*, nicht nur "kompiliert"? Das war in MAST der wirksamste Einzelschritt (+15,6 %). [M1]
3. Rubrik für Offenes (Text, Recherche): sachlich richtig, Quellen belegen die Aussage, vollständig, Quellenqualität, Aufwand angemessen. Je 0 bis 1 plus bestanden/nicht bestanden. [A2]
4. Bei Vergleich zweier Varianten: zweimal bewerten mit getauschter Reihenfolge, nur übereinstimmende Urteile zählen. [Z1]

### 9.2 Eval-Set (Harness als Ganzes)
- 20 echte Aufgaben aus [protokoll.md](protokoll.md) und den Projekten, mit Referenz-Ergebnis. Format in [`harness/eval/`](../harness/eval/).
- Jede Aufgabe 3-mal laufen lassen. Kennzahlen: Bestehensquote, `pass^3` (alle 3 bestanden), Tokens pro Aufgabe, Eskalationen, Wächter-Blockaden.
- Fehlschläge mit MAST-Kategorie markieren (Spezifikation, Abstimmung, Prüfung), damit sichtbar ist, *wo* der Harness scheitert. [M1]
- Jede 5. Aufgabe lese ich das Transkript selbst. [A4]
- Vergleich: gleiche Aufgaben mit Stufe A (ein Agent + Karten). Bringt der Harness keinen messbaren Vorteil, wird er für diese Aufgabenart nicht genutzt.
- Regressions-Set: bestandene Aufgaben bleiben drin und müssen bei jeder Änderung an Rollen oder Karten weiter bestehen.

## 10. Anbindung an das Karten-System

- **Router nutzt `INDEX.md` direkt.** Keine zweite Routing-Tabelle.
- **Neue Karten o01-o05** (Orchestrierung) in [`beispiele/kontext-karten/karten/`](../beispiele/kontext-karten/karten/) und eine Zeile im INDEX. Jede ≤ 1 KB.
- **Rollen laden Karten so:**

| Rolle | Immer | Zusätzlich |
|---|---|---|
| Orchestrator | a01, a03, o01, o02, o03 | Router-Auswahl |
| Erkunder | a02, o02 | – |
| Rechercheur | o02, o04, s04 | – |
| Umsetzer | a03, o02, v01/v02 (falls vorhanden) | Router-Auswahl |
| Prüfer | a03, o05, t01 | – |
| Chronist | a04, o02 | – |

- **Rollendateien sind selbst Karten-artig:** kurz, Imperativ, verweisen auf Karten statt Regeln zu wiederholen.
- **Kartenänderungen** laufen über den Chronisten als Vorschlag und meine Freigabe (a04).

## 11. Umsetzung in Claude Code

- Rollen als Subagenten: `harness/agents/*.md` nach `.claude/agents/` kopieren. Format laut Doku: YAML-Kopf mit `name`, `description`, `tools`, `model`, `hooks`, dann der Prompt. [CC1]
- Der Orchestrator ist die Hauptsitzung. Sein Prompt steht in [`harness/ORCHESTRATOR.md`](../harness/ORCHESTRATOR.md) und wird in `CLAUDE.md`/`AGENTS.md` des Projekts verlinkt.
- Subagenten dürfen keine weiteren Subagenten starten (`Agent` fehlt in ihrer Werkzeugliste), damit die Struktur sternförmig bleibt.
- Wächter als ein `PreToolUse`-Hook in `.claude/settings.json`. Er läuft laut Doku auch für alle Aufrufe aus Subagenten und bekommt deren Namen als `agent_type` mit; Exit-Code 2 blockiert und gibt den Grund an das Modell zurück. [CC3] Ein Subagent kann ihn also nicht durch eigene Einstellungen abschalten.
- Router lokal: `python harness/router.py "Aufgabe"` (Ollama-API mit JSON-Schema [OL1], ohne Ollama Rückfall).

Schritt für Schritt: [anleitung/05-orchestrierung-einrichten.md](../anleitung/05-orchestrierung-einrichten.md).

## 12. Grenzen und Risiken

- **Kosten:** Mehrere Agenten verbrauchen ein Vielfaches an Tokens [A2]. Deshalb Stufe S als Standard, M/L nur wenn nötig.
- **Stille Post bleibt möglich**, trotz "zitieren statt nacherzählen". Der Prüfer arbeitet deshalb am Ergebnis selbst, nicht am Bericht.
- **Prüfer kann falsch liegen.** MAST fand 9,1 % falsche Prüfungen [M1]. Stichproben durch mich bleiben nötig.
- **Wächter ist Musterabgleich.** Er fängt die üblichen Formen ab, nicht jede denkbare. Für unbeaufsichtigte Läufe Sandbox nutzen.
- **Nichts davon ist gemessen.** Alle Soll-Werte in Abschnitt 1 sind Ziele, bis das Eval-Set gelaufen ist.

## Offen

- [ ] Eval-Set mit 20 echten Aufgaben füllen, Harness gegen Status quo messen, Ergebnis als Fallstudie 03.
- [ ] Router-Trefferquote mit lokalem Modell messen (gegen Handauswahl der Karten).
- [ ] Tokens pro Sekunde für 3-4B und 9B auf dem Laptop messen.
- [ ] Nach den ersten Läufen: Rollen, deren Eval mit kleinerem Modell hält, herunterstufen.

## Quellen

Abgerufen am 2026-12-16.

- [A1] Anthropic: Building effective agents. https://www.anthropic.com/engineering/building-effective-agents
- [A2] Anthropic: How we built our multi-agent research system. https://www.anthropic.com/engineering/multi-agent-research-system
- [A3] Anthropic: Effective context engineering for AI agents. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- [A4] Anthropic: Demystifying evals for AI agents. https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- [O1] OpenAI: A practical guide to building agents. https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf
- [C1] Cognition: Don't Build Multi-Agents. https://cognition.com/blog/dont-build-multi-agents
- [L1] LangChain: Benchmarking Multi-Agent Architectures. https://www.langchain.com/blog/benchmarking-multi-agent-architectures
- [M1] Cemri et al.: Why Do Multi-Agent LLM Systems Fail? (MAST, NeurIPS 2025). https://arxiv.org/abs/2503.13657
- [M2] Fourney et al.: Magentic-One: A Generalist Multi-Agent System (Microsoft). https://arxiv.org/abs/2411.04468
- [CR1] CrewAI Doku: Hierarchical Process. https://docs.crewai.com/en/learn/hierarchical-process
- [W1] Simon Willison: The lethal trifecta for AI agents. https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- [B1] Beurer-Kellner et al.: Design Patterns for Securing LLM Agents against Prompt Injections. https://arxiv.org/abs/2506.08837
- [OW1] OWASP: Top 10 for Agentic Applications 2026. https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
- [Z1] Zheng et al.: Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. https://arxiv.org/abs/2306.05685
- [G1] Berkeley Function-Calling Leaderboard, Multi-Turn. https://gorilla.cs.berkeley.edu/blogs/13_bfcl_v3_multi_turn.html
- [CC1] Claude Code Doku: Subagents. https://code.claude.com/docs/en/sub-agents
- [CC2] Claude Code Doku: Permissions. https://code.claude.com/docs/en/permissions
- [CC3] Claude Code Doku: Hooks. https://code.claude.com/docs/en/hooks
- [OL1] Ollama Doku: Structured outputs. https://docs.ollama.com/capabilities/structured-outputs
