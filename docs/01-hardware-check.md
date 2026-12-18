# 01 Hardware prüfen

Ziel: wissen, wie viel Grafikspeicher (VRAM) und Arbeitsspeicher (RAM) da ist. Davon hängt ab, welches Modell passt. Alle Befehle: PowerShell, im Ordner `local-llm-setup`.

## Schritt 0: Repo holen
Schon im Quickstart erledigt? Dann weiter mit Schritt 1.
- **Ziel:** der Ordner `local-llm-setup` auf deinem PC. Nimm ein Laufwerk mit mindestens 30 GB frei.
- **Befehl** ([Git](https://git-scm.com/download/win) muss installiert sein, danach ein neues PowerShell-Fenster öffnen):
```powershell
cd <LAUFWERK-ODER-ORDNER, z. B. D:\>
git clone https://github.com/PEGGERdev/local-llm-setup.git
cd local-llm-setup
```
- **Erwartet:** `Cloning into 'local-llm-setup'...`, dann steht `local-llm-setup` in der Eingabezeile.
- **Prüfen:** `Test-Path skripte\hardware-check.ps1` ergibt `True`.
- **Zurück:** Ordner `local-llm-setup` löschen.

## Schritt 1: CPU, RAM, GPU auslesen
- **Ziel:** die drei Werte für die Modellwahl.
- **Befehl:**
```powershell
powershell -ExecutionPolicy Bypass -File .\skripte\hardware-check.ps1
```
- **Erwartet** (Beispiel vom Testgerät, 2026-12-18):
```text
CPU: AMD Ryzen 7 5800X 8-Core Processor              | Kerne: 8 | Threads: 16
RAM: 32 GB
GPU: NVIDIA GeForce RTX 4070
NVIDIA GeForce RTX 4070, 12282 MiB
```
- **Prüfen:** Die letzte Zeile nennt die NVIDIA-Karte mit MiB. `12282 MiB` sind 12 GB VRAM. Zeigt `RAM:` 15 oder 31 GB, sind 16 oder 32 GB eingebaut; ein Teil ist für die eingebaute Grafik reserviert. Weitere `GPU:`-Zeilen (virtuelle Monitore, eingebaute Grafik) ignorieren.
- **Zurück:** nichts nötig.

Fehlt die letzte Zeile, ist kein NVIDIA-Treiber installiert oder keine NVIDIA-Karte vorhanden. Treiber: [nvidia.com/drivers](https://www.nvidia.com/drivers). AMD- und Intel-Karten brauchen einen anderen llama.cpp-Build; diese Anleitung deckt sie nicht ab.

## Schritt 2: Freien Speicher und Treiber prüfen
- **Ziel:** sehen, was nach Windows und offenen Programmen übrig bleibt.
- **Befehl:**
```powershell
nvidia-smi
"{0:N1} GB RAM frei" -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='Frei_GB';e={[math]::Round($_.Free/1GB)}}
```
- **Erwartet:** eine Tabelle mit Treiberversion, CUDA-Version (je nach Treiber `CUDA Version` oder `CUDA UMD Version`) und `Memory-Usage`, dann eine Zeile mit freiem RAM, dann die Laufwerke.
- **Prüfen:**

| Wert | Soll | Sonst |
|---|---|---|
| `CUDA Version` / `CUDA UMD Version` | 12.4 oder höher | Treiber aktualisieren (Testgerät: Treiber 616.92, CUDA 13.4) |
| `Memory-Usage` vor dem Start | möglichst klein | Spiele, Roblox Studio, andere LLM-Programme schliessen |
| freier Platz auf dem Laufwerk des Repos | 30 GB | Schritt 0 auf einem anderen Laufwerk wiederholen |

- **Zurück:** nichts nötig.

## Was die Werte bedeuten
| Wert | Warum er zählt |
|---|---|
| VRAM | Was hier liegt, rechnet schnell (RTX 4070: rund 500 GB/s Speicherbandbreite). |
| RAM | Was nicht in den VRAM passt, liegt hier und bremst (DDR4-3600 im Zweikanal: rund 50 GB/s). |
| CPU-Kerne | Rechnen den Teil im RAM. Meist bremst aber der Speicher, nicht die CPU. |

## Prüfen
Du hast notiert: VRAM in GB, RAM in GB, freier Plattenplatz. Mehr braucht die nächste Seite nicht.

Weiter mit: [02 Modell wählen](02-modell-waehlen.md)
