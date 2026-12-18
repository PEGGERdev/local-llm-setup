# Misst tok/s des laufenden llama-server: fester Prompt, Denken aus, Median. Aendert nichts.
#   -Laeufe 3      Anzahl Messungen (davor ein Aufwaermlauf, der nicht zaehlt)
#   -Frage '...'   statt zu messen: eine Frage stellen und die Antwort zeigen
param([int]$Laeufe = 3, [string]$Frage, [string]$EnvDatei, [int]$TimeoutSek = 900)
. "$PSScriptRoot\gemeinsam.ps1"
$cfg = Read-EnvDatei $EnvDatei
$url = "http://127.0.0.1:$(Get-Wert $cfg 'LLAMA_PORT' '8080')/v1/chat/completions"
$kopf = @{ Authorization = "Bearer $($cfg['LLAMA_API_KEY'])" }

function Send-Prompt([string]$Text, [int]$Max) {
    $json = @{
        model = (Get-Wert $cfg 'LLAMA_ALIAS' 'local-agent'); stream = $false; max_tokens = $Max; temperature = 0
        chat_template_kwargs = @{ enable_thinking = $false }
        messages = @(@{ role = 'user'; content = $Text })
    } | ConvertTo-Json -Depth 5
    return Invoke-RestMethod $url -Method Post -Headers $kopf -Body ([Text.Encoding]::UTF8.GetBytes($json)) -ContentType 'application/json; charset=utf-8' -TimeoutSec $TimeoutSek
}

if ($Frage) {
    $r = Send-Prompt $Frage 1024
    Write-Host $r.choices[0].message.content
    Write-Host ("[{0} Tokens, {1:N1} tok/s]" -f $r.timings.predicted_n, $r.timings.predicted_per_second)
    exit 0
}

$prompt = 'Write a Lua function that returns the n-th Fibonacci number iteratively. Code only.'
$null = Send-Prompt $prompt 256
$werte = @()
for ($i = 1; $i -le $Laeufe; $i++) {
    $t = [double](Send-Prompt $prompt 256).timings.predicted_per_second
    $werte += $t
    Write-Host ("Lauf {0}: {1:N1} tok/s" -f $i, $t)
}
$s = @($werte | Sort-Object)
$m = [int][Math]::Floor($s.Count / 2)
if ($s.Count % 2) { $median = $s[$m] } else { $median = ($s[$m - 1] + $s[$m]) / 2 }

$vram = 'unbekannt'
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    $g = (@(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits)[0]) -split ',\s*'
    $vram = '{0:N1}/{1:N1} GB' -f ($g[0] / 1024), ($g[1] / 1024)
}
$ram = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
Write-Host ("Median: {0:N1} tok/s" -f $median)
Write-Host 'Zeile fuer das Messprotokoll (docs/06-messen.md):'
Write-Host ("| {0} | <Einstellung> | {1:N1} ({2}) | VRAM {3}, RAM frei {4:N1} GB, offen: <Apps> |" -f (Get-Date -Format 'yyyy-MM-dd'), $median, (($werte | ForEach-Object { '{0:N1}' -f $_ }) -join ' / '), $vram, $ram)
