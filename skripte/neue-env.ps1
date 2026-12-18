# Erzeugt .env aus vorlagen\.env.example mit einem zufaelligen lokalen Schluessel.
# Ueberschreibt eine vorhandene .env nie. Zeigt den Schluessel nicht an.
. "$PSScriptRoot\gemeinsam.ps1"
$ziel = Join-Path $script:RepoWurzel '.env'
if (Test-Path -LiteralPath $ziel) { Write-Host '.env existiert schon, nichts geaendert.'; exit 0 }
$b = New-Object byte[] 32
$rng = [Security.Cryptography.RandomNumberGenerator]::Create(); $rng.GetBytes($b); $rng.Dispose()
$schluessel = -join ($b | ForEach-Object { $_.ToString('x2') })
$text = [IO.File]::ReadAllText((Join-Path $script:RepoWurzel 'vorlagen\.env.example'))
$text = $text -replace '(?m)^LLAMA_API_KEY=[^\r\n]*', "LLAMA_API_KEY=$schluessel"
[IO.File]::WriteAllText($ziel, $text, (New-Object Text.UTF8Encoding($false)))
Write-Host '.env angelegt (Schluessel erzeugt, wird nicht angezeigt).'
