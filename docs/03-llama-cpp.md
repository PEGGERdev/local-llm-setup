# 03 llama.cpp und Modell laden

Ziel: die Engine in fester Version und ein geprüftes Modell im Repo-Ordner. Alle Befehle: PowerShell, im Ordner `local-llm-setup`. Die Ordner `engine`, `modelle` und `downloads` sind in `.gitignore` und landen nie im Repo.

| Baustein | Version (Stand 2026-12-18) |
|---|---|
| llama.cpp | b13403, Windows x64, CUDA 12.4 |
| NVIDIA-Treiber auf dem Testgerät | 616.92 |

**Warum feste Version:** llama.cpp erscheint fast täglich, Optionen ändern ihre Namen. Mit b13403 passen Befehle und Messwerte dieser Anleitung zusammen.

## Schritt 1: Engine herunterladen und prüfen
- **Ziel:** zwei ZIP-Dateien (zusammen 0,8 GB): die Engine und die CUDA-Bibliotheken.
- **Befehl:**
```powershell
New-Item -ItemType Directory -Force downloads, engine\b13403, modelle | Out-Null
$u = 'https://github.com/ggml-org/llama.cpp/releases/download/b13403'
curl.exe -L --fail -C - -o downloads\llama.zip "$u/llama-b13403-bin-win-cuda-12.4-x64.zip"
curl.exe -L --fail -C - -o downloads\cudart.zip "$u/cudart-llama-bin-win-cuda-12.4-x64.zip"
Get-FileHash downloads\llama.zip, downloads\cudart.zip | Format-List Hash, Path
```
- **Erwartet:** zwei Fortschrittsanzeigen bis 100, dann zwei Hashwerte.
- **Prüfen:** Die Werte müssen gleich sein (Gross-/Kleinschreibung egal):

| Datei | SHA256 |
|---|---|
| `llama.zip` | `c154255a508a35aee33ccea02d4eca9c0c6f81a04fe9378bef4aa691b5591585` |
| `cudart.zip` | `8c79a9b226de4b3cacfd1f83d24f962d0773be79f1e7b75c6af4ded7e32ae1d6` |

- **Zurück:** Ordner `downloads` löschen.

## Schritt 2: Engine entpacken
- **Ziel:** `llama-server.exe` samt CUDA-Dateien in einem Ordner.
- **Befehl:**
```powershell
Expand-Archive downloads\llama.zip -DestinationPath engine\b13403 -Force
Expand-Archive downloads\cudart.zip -DestinationPath engine\b13403 -Force
.\engine\b13403\llama-server.exe --version
.\engine\b13403\llama-server.exe --list-devices
```
- **Erwartet:** eine Zeile mit `build 13403`, danach eine Geräteliste mit `CUDA0` und dem Namen deiner Karte.
- **Prüfen:** `CUDA0` steht da. Fehlt es, liegen die `cublas64_12.dll`, `cublasLt64_12.dll` und `cudart64_12.dll` nicht im selben Ordner (zweite ZIP vergessen) oder der Treiber ist zu alt ([01, Schritt 2](01-hardware-check.md)).
- **Zurück:** Ordner `engine` löschen. Es wurde nichts in Windows installiert.

**Warum beide ZIPs:** Die erste enthält die Engine, die zweite die CUDA-Laufzeit. So braucht es kein CUDA-Toolkit.

## Schritt 3: Modell herunterladen und prüfen
- **Ziel:** die Modelldatei im Ordner `modelle`. Abgebrochen? Denselben Befehl noch einmal starten, `-C -` setzt fort.
- **Befehl für `qwen36`** (21,7 GB):
```powershell
$repo = 'huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated-MTP-GGUF'
$datei = 'Huihui-Qwen3.6-35B-A3B-abliterated-ggml-model-Q4_K.gguf'
curl.exe -L --fail --retry 5 -C - -o "modelle\$datei" "https://huggingface.co/$repo/resolve/main/$datei"
(Get-FileHash "modelle\$datei").Hash
```
- **Befehl für `qwen35-9b`** (6,5 GB), nur statt des ersten:
```powershell
$repo = 'mradermacher/Huihui-Qwen3.5-9B-abliterated-GGUF'
$datei = 'Huihui-Qwen3.5-9B-abliterated.Q5_K_M.gguf'
curl.exe -L --fail --retry 5 -C - -o "modelle\$datei" "https://huggingface.co/$repo/resolve/main/$datei"
(Get-FileHash "modelle\$datei").Hash
```
- **Erwartet:** Fortschritt bis 100, dann nach einer Weile ohne Ausgabe ein Hashwert.
- **Prüfen:**

| Modell | SHA256 |
|---|---|
| `qwen36` | `63b75afb4b68fc61059c78115b580037074de88146e0762f4a496081e410cf81` |
| `qwen35-9b` | `946072b16f5d672e60357410f900888f6522b3ae49f241b5bf2142cb89637fb6` |

Anderer Wert: Datei umbenennen oder löschen und neu laden. Das kommt vor: Bei einem von zwölf Downloads für dieses Setup war die Prüfsumme falsch, der zweite Versuch war in Ordnung.
- **Zurück:** Datei in `modelle` löschen.

## Auf eine neuere Version wechseln
Neue Version in einen **neuen** Ordner entpacken (`engine\b<NUMMER>`), `LLAMA_EXE` in `.env` darauf zeigen lassen, [messen](06-messen.md). Ist sie schlechter, `LLAMA_EXE` zurückstellen. Die alte Version bleibt liegen, bis die neue sich bewährt hat.

## Prüfen
```powershell
Test-Path engine\b13403\llama-server.exe
Get-ChildItem modelle | Select-Object Name, Length
```
Soll: `True` und die Modelldatei mit 21712409824 Bytes (`qwen36`) oder 6522004864 Bytes (`qwen35-9b`). Den Ordner `downloads` kannst du jetzt löschen.

Weiter mit: [04 Server starten](04-server-starten.md)
