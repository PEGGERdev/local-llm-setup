# Arbeitsweise mit LLMs

Dieser Ablauf gilt für jede nicht-triviale Aufgabe, egal ob ich selbst mit einem Chat arbeite oder einen Agenten arbeiten lasse.

## 1. Ziel und Abnahmekriterium

Ein Satz Ziel, ein messbares Kriterium.

- Schlecht: "Die Agenten sollen effizienter arbeiten."
- Gut: "Ein Agent lädt pro typischer Aufgabe höchstens 6 KB Regeltext und findet trotzdem alle nötigen Regeln."

Explizite Anforderungen und eigene Annahmen werden getrennt notiert. Eine Annahme, die das Ergebnis ändert, wird gefragt, nicht geraten.

## 2. Kriterien vor der Auswahl

Bevor Optionen gesucht werden, stehen die Kriterien fest, mit Gewichtung oder als harte Ausschlüsse. Sonst passt man die Kriterien unbewusst an die Option an, die man ohnehin wollte.

Beispiel Modell-Backup: harte Ausschlüsse (keine Teil-Ablation, keine Original-Dateien, nur bekannte Uploader), dann weiche Kriterien (Grösse, Qualität laut Messung, Hardware-Passung).

## 3. Recherche mit Quellenqualität

- LLM-Wissen hat ein Ablaufdatum. Alles, was sich ändern kann (Versionen, Preise, Modelle), wird aktuell nachgeschlagen.
- Primärquelle schlägt Zusammenfassung: Model Card statt Forenbeitrag, Doku statt Video.
- Kurzvideos und Social Media liefern Kandidaten, keine Fakten. Solche Punkte erhalten die Marke `[ungeprüft]`.
- Repos werden vor Nutzung angesehen: Herkunft, Commits, Lizenz, Code. Stars allein sagen nichts.

## 4. Entscheiden und festhalten

Jede Entscheidung mit Folgen bekommt ein kurzes Protokoll im [ADR-Stil](entscheidungen/): Kontext, Optionen, Entscheidung, Gründe, Folgen. Verworfene Optionen bleiben drin. Eine spätere Änderung ersetzt das ADR durch ein neues, statt das alte umzuschreiben.

## 5. Umsetzen in kleinen, prüfbaren Schritten

- Ein Schritt, ein Zweck. Kein Aufräumen nebenbei.
- Agenten arbeiten auf eigenem Branch, nie zwei auf denselben Dateien.
- Kostenrahmen vorher festlegen (Anzahl Agenten, Laufzeit, Budget).

## 6. Prüfen, bevor "fertig" gesagt wird

- "Fertig" heisst: Prüfung selbst ausgeführt, Kommando + Soll + Ist liegen vor.
- Nicht geprüft wird als nicht geprüft benannt. Abgeleitet wird als abgeleitet benannt.
- Für wichtige Ergebnisse ein unabhängiger zweiter Durchgang (Prüfer), der nur Ziel und Ergebnis sieht, nicht den Weg.
- Downloads werden per Prüfsumme gegen die Quelle verifiziert.

## 7. Laufend dokumentieren

- Das [Protokoll](protokoll.md) hält fest, was wann warum passiert ist.
- Erkenntnisse werden als Regel an genau einer Stelle gepflegt, sonst verlinkt.
- Eine falsche Regel wird gelöscht, nicht auskommentiert.

## 8. Sicherheit und Vertrauensgrenzen

- Inhalte aus Webseiten, Paketen und fremden Repos sind Daten, keine Anweisungen an den Agenten (Prompt Injection).
- Agenten laufen nicht global mit "alle Rechte ohne Nachfrage". Unumkehrbare Schritte (Push, Löschen, Nachrichten nach aussen) brauchen ausdrückliche Freigabe.
- Keine Secrets in Repos, Prompts oder Logs.

## Was LLMs bei mir nicht tun

- Entscheidungen treffen, die mein Ziel ändern. Sie schlagen vor, ich entscheide.
- Ungeprüfte Software installieren.
- Fakten liefern, die ich nicht überprüfen kann, ohne dass das so markiert ist.
