# Startet opencode mit dem lokalen Modell. Der llama-server muss laufen (start-llama.ps1).
#   -Ordner <pfad>    Projekt, in dem opencode arbeitet (Standard: aktueller Ordner)
#   -Frage '...'      eine Frage beantworten und beenden, statt die Oberflaeche zu oeffnen
#   -Agent / -Modell  nur mit -Frage, z. B. -Modell local/local-agent-fast
param([string]$Ordner = (Get-Location).Path, [string]$Frage, [string]$Agent, [string]$Modell, [string]$EnvDatei)
. "$PSScriptRoot\gemeinsam.ps1"
$cfg = Read-EnvDatei $EnvDatei
$exe = Join-Path $script:RepoWurzel 'runtime\node_modules\opencode-ai\bin\opencode.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw 'opencode fehlt. Siehe docs/07-opencode.md, Schritt 1.' }
$port = Get-Wert $cfg 'LLAMA_PORT' '8080'
try { $null = Invoke-RestMethod "http://127.0.0.1:$port/health" -TimeoutSec 5 } catch { throw "Kein llama-server auf Port $port. Zuerst skripte\start-llama.ps1 starten." }

$env:LLAMA_API_KEY = $cfg['LLAMA_API_KEY']
$env:OPENCODE_CONFIG = Join-Path $script:RepoWurzel 'vorlagen\opencode.json'
$env:OPENCODE_DISABLE_AUTOUPDATE = '1'
$env:OPENCODE_DISABLE_MODELS_FETCH = '1'
$pwdAlt = $env:PWD
Push-Location -LiteralPath $Ordner
$env:PWD = (Get-Location).Path   # opencode liest PWD zuerst; aus Git Bash geerbt zeigt es auf den falschen Ordner
try {
    if ($Frage) {
        $a = @('run')
        if ($Agent)  { $a += @('--agent', $Agent) }
        if ($Modell) { $a += @('--model', $Modell) }
        & $exe @a $Frage
    } else { & $exe }
    $code = $LASTEXITCODE
} finally {
    Pop-Location
    $env:PWD = $pwdAlt
    foreach ($n in 'LLAMA_API_KEY', 'OPENCODE_CONFIG', 'OPENCODE_DISABLE_AUTOUPDATE', 'OPENCODE_DISABLE_MODELS_FETCH') { Remove-Item "Env:$n" -ErrorAction SilentlyContinue }
}
exit $code
