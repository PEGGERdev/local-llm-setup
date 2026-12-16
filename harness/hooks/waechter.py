"""Wächter: PreToolUse-Hook für Claude Code. Kein LLM, nur Regeln.

Liest den Werkzeugaufruf als JSON von stdin, prüft ihn gegen die Regeln
der Rolle und blockiert bei Verstoss mit Exit-Code 2 (Grund auf stderr,
Claude Code gibt ihn an das Modell zurück). Jede Entscheidung wird als
JSON-Zeile ins Audit-Log geschrieben.

Aufruf (ein Hook für alles, in .claude/settings.json):
  python harness/hooks/waechter.py

Rolle: Claude Code liefert bei Aufrufen aus einem Subagenten dessen Namen
im Feld agent_type. Der Name der Rollendatei IST die Rolle. Ohne agent_type
ist es die Hauptsitzung = orchestrator (überschreibbar mit --rolle X).
Rollen: orchestrator, erkunder, rechercheur, umsetzer, pruefer, chronist.
Unbekannte Rolle (z. B. eingebaute Agenten wie "Explore" oder
"general-purpose") -> wie erkunder (nur lesen). Kaputte Eingabe -> blockiert.

Grenze: Musterabgleich. Fängt die üblichen Formen ab, nicht jede denkbare
Umgehung. Für unbeaufsichtigte Läufe zusätzlich Sandbox nutzen.
"""
import datetime
import json
import os
import re
import sys

ROLLEN = {"orchestrator", "erkunder", "rechercheur", "umsetzer", "pruefer", "chronist"}
SCHREIB_WERKZEUGE = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
LESE_WERKZEUGE = {"Read", "Grep", "Glob", "LS"}
SHELL_WERKZEUGE = {"Bash", "PowerShell"}
WEB_WERKZEUGE = {"WebFetch", "WebSearch"}

# Welche Werkzeugarten eine Rolle überhaupt nutzen darf.
ERLAUBT = {
    "orchestrator": {"lesen", "schreiben", "shell"},
    "erkunder": {"lesen", "shell"},
    "rechercheur": {"web"},
    "umsetzer": {"lesen", "schreiben", "shell"},
    "pruefer": {"lesen", "shell"},
    "chronist": {"lesen", "schreiben"},
}

# Wohin eine Rolle schreiben darf (relativ zum Projektordner, Präfixe).
SCHREIB_ZIELE = {
    "orchestrator": ["runs/"],
    "chronist": ["runs/", "docs/protokoll.md"],
    "umsetzer": [""],  # ganzer Projektordner, ausser GESCHUETZT
}

# Kein Agent schreibt in seine eigenen Regeln, Hooks oder in Git-Interna.
GESCHUETZT = [".git/", ".claude/", "harness/", "aidocs/", "karten/", "AGENTS.md", "CLAUDE.md", "INDEX.md"]

GEHEIM = re.compile(
    r"(^|[\\/\s'\"=])("
    r"\.env(?!\.example|\.sample|\.template)(\.[\w-]+)?"
    r"|id_rsa|id_ed25519|id_ecdsa|\.ssh[\\/]|\.aws[\\/]credentials|\.git-credentials"
    r"|\.npmrc|\.pypirc|credentials\.json|secrets?\.(json|ya?ml|toml)"
    r"|\.kube[\\/]config|\.netrc"
    r")",
    re.IGNORECASE,
)

# (Muster, Grund). Gilt für alle Rollen.
SHELL_VERBOTE = [
    (r"\bgit\b[^;&|\n]*\bpush\b", "git push nur durch den Menschen (Karte g02)"),
    (r"\bgh\s+(pr\s+merge|repo\s+(delete|edit)|release\s+create|secret)\b", "GitHub-Schreibaktion nur durch den Menschen"),
    (r"\bgit\b[^;&|\n]*\breset\b[^;&|\n]*--hard", "git reset --hard verwirft Arbeit"),
    (r"\bgit\b[^;&|\n]*\bclean\b[^;&|\n]*-[a-z]*f", "git clean -f löscht ungetrackte Dateien"),
    (r"--no-verify\b", "Prüfungen umgehen (--no-verify) ist verboten"),
    (r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r|-r\s+-f|-f\s+-r|--recursive)", "rekursives Löschen nur durch den Menschen"),
    (r"\bremove-item\b[^;&|\n]*-recurse", "rekursives Löschen nur durch den Menschen"),
    (r"\b(rmdir|rd|del)\s+/s\b", "rekursives Löschen nur durch den Menschen"),
    (r"\b(curl|wget|invoke-webrequest|iwr|irm|invoke-restmethod)\b", "Netzwerk aus der Shell ist gesperrt (Rechercheur nutzt WebFetch)"),
    (r"\|\s*(sh|bash|zsh|iex|invoke-expression|python3?|node)\b", "Ausgabe in eine Shell leiten ist verboten"),
    (r"\b(npm|pnpm|yarn)\s+(install|i|add)\s+[^-\s]", "Paket hinzufügen braucht Freigabe (Karte s04)"),
    (r"\b(pip3?|uv\s+pip|pipx)\s+install\b", "Paket installieren braucht Freigabe (Karte s04)"),
    (r"\b(cargo\s+install|winget\s+install|choco\s+install|install-module|brew\s+install|apt(-get)?\s+install)\b", "Software installieren braucht Freigabe (Karte s04)"),
    (r"--dangerously-skip-permissions|bypasspermissions", "Rückfragen abschalten ist verboten (Nx-Vorfall, Karte s04)"),
    (r"\b(set-executionpolicy|chmod\s+[0-7]*7[0-7]*\s+/|sudo)\b", "Systemrechte ändern ist verboten"),
    (r"\b(printenv|env)\s*($|[|>;&])|\bget-childitem\s+env:|\$env:[a-z_]*(token|key|secret|pass)", "Umgebungsvariablen auslesen ist gesperrt (Secrets)"),
]

# Zusätzlich für Rollen, die nichts ändern dürfen.
NUR_LESEN_VERBOTE = [
    (r"\bgit\s+(commit|checkout|switch|reset|merge|rebase|stash|apply|am|cherry-pick|restore|add|rm|mv|tag|branch\s+-[dDmM])\b", "diese Rolle ändert kein Git"),
    (r"(^|[^2&])>{1,2}\s*[^&\s]", "Umleitung in Dateien: diese Rolle schreibt nicht"),
    (r"\bsed\b[^;&|\n]*\s-i", "diese Rolle schreibt nicht"),
    (r"\b(tee|mv|cp|touch|mkdir|set-content|add-content|out-file|new-item)\b", "diese Rolle schreibt nicht"),
]


def _art(werkzeug):
    if werkzeug in SCHREIB_WERKZEUGE:
        return "schreiben"
    if werkzeug in LESE_WERKZEUGE:
        return "lesen"
    if werkzeug in SHELL_WERKZEUGE:
        return "shell"
    if werkzeug in WEB_WERKZEUGE:
        return "web"
    if werkzeug == "Agent" or werkzeug == "Task":
        return "agent"
    return "sonstig"


def _relativ(pfad, projekt):
    """Pfad relativ zum Projekt mit '/'; None wenn ausserhalb."""
    if not pfad:
        return None
    voll = os.path.normcase(os.path.realpath(os.path.join(projekt, pfad)))
    basis = os.path.normcase(os.path.realpath(projekt))
    if voll != basis and not voll.startswith(basis.rstrip("\\/") + os.sep):
        return None
    rel = os.path.relpath(voll, basis).replace("\\", "/")
    return "" if rel == "." else rel


def _ist_geschuetzt(rel):
    teile = rel.split("/")
    for g in GESCHUETZT:
        if g.endswith("/"):
            if g[:-1] in teile[:-1] or rel.startswith(g):
                return True
        elif teile[-1] == g:
            return True
    return False


def entscheide(eingabe, rolle, projekt):
    """Gibt (erlaubt: bool, grund: str) zurück."""
    if rolle not in ROLLEN:
        rolle = "erkunder"
    werkzeug = eingabe.get("tool_name", "")
    daten = eingabe.get("tool_input") or {}
    art = _art(werkzeug)

    if art == "agent":
        if rolle == "orchestrator":
            return True, "ok"
        return False, f"{rolle} startet keine weiteren Agenten (sternförmige Struktur)"
    if art == "sonstig":
        return True, "ok"
    if art not in ERLAUBT[rolle]:
        return False, f"{rolle} darf keine Werkzeuge der Art '{art}' nutzen"

    if art in ("lesen", "schreiben"):
        pfad = daten.get("file_path") or daten.get("notebook_path") or daten.get("path") or ""
        muster = daten.get("pattern", "") if werkzeug == "Glob" else ""
        if GEHEIM.search(" " + pfad) or GEHEIM.search(" " + muster):
            return False, "Zugriff auf mögliche Secrets ist gesperrt"
        rel = _relativ(pfad or ".", projekt)
        if rel is None:
            return False, "Pfad liegt ausserhalb des Projektordners"
        if art == "schreiben":
            if _ist_geschuetzt(rel):
                return False, f"'{rel}' ist geschützt (Regeln, Hooks, Git). Änderung nur durch den Menschen"
            ziele = SCHREIB_ZIELE.get(rolle, [])
            if not any(rel == z or rel.startswith(z) for z in ziele):
                return False, f"{rolle} darf nicht nach '{rel}' schreiben"
        return True, "ok"

    if art == "shell":
        befehl = daten.get("command", "")
        klein = befehl.lower()
        if GEHEIM.search(" " + befehl):
            return False, "Zugriff auf mögliche Secrets ist gesperrt"
        for muster, grund in SHELL_VERBOTE:
            if re.search(muster, klein):
                return False, grund
        if rolle in ("erkunder", "pruefer", "orchestrator"):
            for muster, grund in NUR_LESEN_VERBOTE:
                if re.search(muster, klein):
                    return False, f"{grund} ({rolle})"
        return True, "ok"

    return True, "ok"  # web, nur für rechercheur erlaubt (oben geprüft)


def _log(eintrag, projekt):
    ordner = os.environ.get("HARNESS_LAUF_DIR") or os.path.join(projekt, ".harness")
    try:
        os.makedirs(ordner, exist_ok=True)
        with open(os.path.join(ordner, "waechter.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")
    except OSError:
        pass  # Log-Fehler dürfen die Entscheidung nicht ändern


def main(argv):
    rolle = "orchestrator"
    if "--rolle" in argv:
        i = argv.index("--rolle")
        rolle = argv[i + 1] if i + 1 < len(argv) else ""
    roh = sys.stdin.read()
    try:
        eingabe = json.loads(roh)
    except json.JSONDecodeError:
        print("Wächter: Eingabe nicht lesbar, Aufruf blockiert", file=sys.stderr)
        return 2
    if eingabe.get("agent_type"):
        rolle = eingabe["agent_type"]
    projekt = os.environ.get("CLAUDE_PROJECT_DIR") or eingabe.get("cwd") or os.getcwd()
    erlaubt, grund = entscheide(eingabe, rolle, projekt)
    _log({
        "zeit": datetime.datetime.now().isoformat(timespec="seconds"),
        "rolle": rolle,
        "werkzeug": eingabe.get("tool_name"),
        "eingabe": eingabe.get("tool_input"),
        "erlaubt": erlaubt,
        "grund": grund,
    }, projekt)
    if not erlaubt:
        print(f"Wächter blockiert ({rolle}): {grund}. Nicht umgehen; im Bericht als Blocker melden.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
