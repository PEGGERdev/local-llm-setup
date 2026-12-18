# Startet llama-server mit den Werten aus .env, nur erreichbar von diesem PC (127.0.0.1).
#   -NurAnzeigen   zeigt die Argumente, startet nichts
#   -EnvDatei      andere .env (Standard: Repo-Wurzel)
# Beenden: Strg+C im selben Fenster.
param([switch]$NurAnzeigen, [string]$EnvDatei)
. "$PSScriptRoot\gemeinsam.ps1"
$cfg = Read-EnvDatei $EnvDatei
if (-not (Get-Wert $cfg 'LLAMA_API_KEY' '')) { throw 'LLAMA_API_KEY fehlt in .env. .env umbenennen und skripte\neue-env.ps1 neu ausfuehren.' }
$exe    = Resolve-RepoPfad (Get-Wert $cfg 'LLAMA_EXE' 'engine\b13403\llama-server.exe')
$modell = Resolve-RepoPfad (Get-Wert $cfg 'LLAMA_MODEL_FILE' 'modelle\Huihui-Qwen3.6-35B-A3B-abliterated-ggml-model-Q4_K.gguf')
$port   = [int](Get-Wert $cfg 'LLAMA_PORT' '8080')

$a = @('-m', "`"$modell`"",
    '--host', '127.0.0.1', '--port', "$port",
    '--alias', (Get-Wert $cfg 'LLAMA_ALIAS' 'local-agent'),
    '-c', (Get-Wert $cfg 'LLAMA_CTX' '32768'),
    '-np', '1', '-fa', 'on', '-ctk', 'q8_0', '-ctv', 'q8_0', '--jinja', '--no-webui',
    '--load-mode', (Get-Wert $cfg 'LLAMA_LOAD_MODE' 'none'))
$moe = Get-Wert $cfg 'LLAMA_N_CPU_MOE' 'auto'
if ($moe -ne 'auto') { $a += @('-ngl', '99', '--n-cpu-moe', $moe, '--fit', 'off') }
$thr = Get-Wert $cfg 'LLAMA_THREADS' 'auto'
if ($thr -ne 'auto') { $a += @('-t', $thr) }
if ((Get-Wert $cfg 'LLAMA_MTP' '1') -eq '1') { $a += @('--spec-type', 'draft-mtp', '--spec-draft-n-max', (Get-Wert $cfg 'LLAMA_MTP_DRAFT' '3')) }
$mm = Get-Wert $cfg 'LLAMA_MMPROJ' ''
if ($mm) { $a += @('--mmproj', "`"$(Resolve-RepoPfad $mm)`"") }
$extra = Get-Wert $cfg 'LLAMA_EXTRA' ''
if ($extra) { $a += ($extra -split '\s+' | Where-Object { $_ }) }

Write-Host "llama-server $($a -join ' ')"
Write-Host 'Schluessel: wird als Umgebungsvariable uebergeben, nicht als Argument.'
if ($NurAnzeigen) { exit 0 }

foreach ($f in $exe, $modell) { if (-not (Test-Path -LiteralPath $f)) { throw "Datei fehlt: $f" } }
if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) { throw "Port $port ist belegt. Laeuft der Server schon? Sonst LLAMA_PORT in .env aendern." }

$env:LLAMA_API_KEY = $cfg['LLAMA_API_KEY']
try { $p = Start-Process -FilePath $exe -ArgumentList $a -NoNewWindow -PassThru -Wait }
finally { Remove-Item Env:LLAMA_API_KEY -ErrorAction SilentlyContinue }
exit $p.ExitCode
