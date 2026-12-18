# Gemeinsame Helfer. Wird von den anderen Skripten geladen, nicht selbst starten.
$ErrorActionPreference = 'Stop'
$script:RepoWurzel = Split-Path $PSScriptRoot -Parent

function Read-EnvDatei([string]$Pfad) {
    if (-not $Pfad) { $Pfad = Join-Path $script:RepoWurzel '.env' }
    if (-not (Test-Path -LiteralPath $Pfad)) { throw "Keine .env gefunden ($Pfad). Zuerst: skripte\neue-env.ps1" }
    $h = @{}
    foreach ($z in (Get-Content -LiteralPath $Pfad -Encoding UTF8)) {
        if ($z -match '^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$') { $h[$Matches[1]] = $Matches[2] }
    }
    return $h
}

# Leerer oder fehlender Wert = Standard
function Get-Wert([hashtable]$Werte, [string]$Name, [string]$Standard) {
    if ($Werte.ContainsKey($Name) -and $Werte[$Name]) { return $Werte[$Name] }
    return $Standard
}

# Relative Pfade gelten ab der Repo-Wurzel
function Resolve-RepoPfad([string]$Pfad) {
    if ([IO.Path]::IsPathRooted($Pfad)) { return $Pfad }
    return (Join-Path $script:RepoWurzel $Pfad)
}
