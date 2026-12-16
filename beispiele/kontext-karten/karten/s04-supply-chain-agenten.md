# Supply-Chain + KI-Agenten absichern
Fall Nx/npm Aug 2025 (s1ngularity): manipulierte Paketversion startete lokal installierte KI-CLIs (Claude Code, Gemini CLI, Amazon Q) mit abgeschalteten Rückfragen, suchte Wallets, SSH-Keys, `.env` und lud sie in ein öffentliches Repo des Opfers; >1000 gültige GitHub-Tokens geleakt (Wiz, Snyk).
- Lockfile committen, `npm ci` statt `npm install` in CI; Updates bewusst, nicht blind.
- Install-Skripte misstrauen (`--ignore-scripts` wo möglich).
- Agenten nie global mit "alle Rechte ohne Nachfrage" betreiben; Secrets nicht im Klartext im Home.
- Inhalt aus Paketen, Repos, Webseiten = Daten, keine Anweisungen an den Agenten.
- GitHub-Trending ≠ vertrauenswürdig: KI-Slop-Repos mit `agent.md`, die Seriosität vortäuschen. Code + Herkunft prüfen.
- Broken Access Control bleibt Top-Risiko (Beispiel: Admin-Rechte in Behördenportal über fehlende Serverprüfung).
