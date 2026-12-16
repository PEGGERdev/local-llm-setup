# Laedt abliterated GGUF-Modelle als Backup von Hugging Face.
# Aufruf (PowerShell):  powershell -ExecutionPolicy Bypass -File .\download-modelle.ps1 [-Ziel D:\KI-Modelle] [-OhneCoder]
# Abgebrochene Downloads einfach neu starten: curl setzt fort (-C -).
param(
  [string]$Ziel = $PSScriptRoot,
  [switch]$OhneCoder
)
$ErrorActionPreference = 'Stop'
$base = 'https://huggingface.co'
$dateien = @(
  # Alle Dateien sind selbst abliterated (Dateiname/Repo geprueft). KEINE Original-Quants, keine Teil-Ablation.
  # 1) Qwen4 35B-A3B abliterated, SC117 (abliterierte Tensoren in Unsloth-Dynamic-Quants), UD-Q5_K_XL ~44.1 GB
  @('SC117/Qwen4-35B-A3B-abliterated-UD-GGUF','UD-Q5_K_XL/Qwen4-35B-A3B-abliterated-UD-Q5_K_XL-00001-of-00002.gguf','qwen4-35b-a3b'),
  @('SC117/Qwen4-35B-A3B-abliterated-UD-GGUF','UD-Q5_K_XL/Qwen4-35B-A3B-abliterated-UD-Q5_K_XL-00002-of-00002.gguf','qwen4-35b-a3b'),
  @('SC117/Qwen4-35B-A3B-abliterated-UD-GGUF','mmproj-BF16.gguf','qwen4-35b-a3b'),
  # 2) Qwen3.8 27B RVN Heretic (3 ARA-Durchgaenge, 0-1/100 Ablehnungen, KL ~0.0085), Q6_K ~22.7 GB
  @('0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF','RVN-Q6_K.gguf','qwen3.8-27b-rvn'),
  @('0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF','mmproj-Qwen3.8-27B-Q8_0.gguf','qwen3.8-27b-rvn'),
  # 3) Gemma 4 12B Heretic (norm-preserving, "fully decensored") Q5_K_M ~8.7 GB
  @('culturerevolt/gemma-4-12b-heretic-abliterated-GGUF','gemma-4-12b-heretic-Q5_K_M.gguf','gemma4-12b-heretic'),
  @('culturerevolt/gemma-4-12b-heretic-abliterated-GGUF','gemma-4-12b-heretic-mmproj-f16.gguf','gemma4-12b-heretic'),
  # 4) Qwen3.5 9B abliterated (huihui-ai, quantisiert von mradermacher) Q5_K_M ~7.1 GB
  @('mradermacher/Huihui-Qwen3.5-9B-abliterated-GGUF','Huihui-Qwen3.5-9B-abliterated.Q5_K_M.gguf','qwen3.5-9b'),
  @('mradermacher/Huihui-Qwen3.5-9B-abliterated-GGUF','Huihui-Qwen3.5-9B-abliterated.mmproj-Q8_0.gguf','qwen3.5-9b')
)
if (-not $OhneCoder) {
  # 5) Qwen3-Coder-Next (Coding-Spezialist, gross: braucht ~64 GB RAM) ~42.7 GB
  $dateien += ,@('bartowski/huihui-ai_Qwen3-Coder-Next-abliterated-GGUF','huihui-ai_Qwen3-Coder-Next-abliterated-IQ4_XS.gguf','qwen3-coder-next')
}
$sha = @{
  'Qwen4-35B-A3B-abliterated-UD-Q5_K_XL-00001-of-00002.gguf'='2b7f55d6115eb64d3fefa73ff98a590feb1f52ea37ca2d0fb2fd1c43028e91f5'
  'Qwen4-35B-A3B-abliterated-UD-Q5_K_XL-00002-of-00002.gguf'='936673997e4764f046df6db5b59875c26b2b7cd0dfeb4e369458b02bb9c2f25e'
  'mmproj-BF16.gguf'='db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e'
  'RVN-Q6_K.gguf'='484fa7013ebc636fa217d559c30bebdbdca8a1be5d1296c86290acfa2fe8a5f2'
  'mmproj-Qwen3.8-27B-Q8_0.gguf'='2e968a6af97ce35d8971890b257b9b7edabf20ad91450501fa53162a19ee33eb'
  'gemma-4-12b-heretic-Q5_K_M.gguf'='02635254d20e4732b9b2b2ae4504509195ff88e6bd9fb1fac445b20dc9416bea'
  'gemma-4-12b-heretic-mmproj-f16.gguf'='2e269f906eb15169ee9ce880ea649bd6d42d4964c21f8ede10d0d0efc738bcbb'
  'Huihui-Qwen3.5-9B-abliterated.Q5_K_M.gguf'='946072b16f5d672e60357410f900888f6522b3ae49f241b5bf2142cb89637fb6'
  'Huihui-Qwen3.5-9B-abliterated.mmproj-Q8_0.gguf'='cf54897b6bbfa89c809fdc2b8236e0977bed70760b39ee8f11d87296e1d0e046'
  'huihui-ai_Qwen3-Coder-Next-abliterated-IQ4_XS.gguf'='1b46e4f61a6147ee16ecf6753bb784da67dc07da5a9763017748cb845dc27cc9'
}
$fehler = 0
foreach ($d in $dateien) {
  $repo, $pfad, $ordner = $d
  $zielOrdner = Join-Path $Ziel $ordner
  New-Item -ItemType Directory -Force -Path $zielOrdner | Out-Null
  $datei = Join-Path $zielOrdner (Split-Path $pfad -Leaf)
  $url = "$base/$repo/resolve/main/$pfad`?download=true"
  Write-Host "==> $repo / $pfad"
  curl.exe -L --fail --retry 5 --retry-delay 10 -C - -o $datei $url
  if ($LASTEXITCODE -ne 0) { Write-Warning "Fehler bei $pfad (Exit $LASTEXITCODE). Skript einfach erneut starten."; $fehler++; continue }
  $name = Split-Path $pfad -Leaf
  Write-Host "    pruefe SHA256 ..."
  $ist = (Get-FileHash -Algorithm SHA256 $datei).Hash.ToLower()
  if ($ist -eq $sha[$name]) { Write-Host "    OK, identisch mit Hugging Face" -ForegroundColor Green }
  else { Write-Warning "    PRUEFSUMME FALSCH: $name. Datei loeschen und Skript neu starten."; $fehler++ }
}
if ($fehler -gt 0) { Write-Warning "$fehler Datei(en) fehlerhaft." }
Write-Host "Fertig. Modelle liegen in $Ziel"
