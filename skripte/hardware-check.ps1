# Zeigt CPU, RAM und GPU, damit das schnellste Setup gewaehlt werden kann. Nur lesen, aendert nichts.
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB)
"CPU: $($cpu.Name) | Kerne: $($cpu.NumberOfCores) | Threads: $($cpu.NumberOfLogicalProcessors)"
"RAM: $ram GB"
Get-CimInstance Win32_VideoController | ForEach-Object { "GPU: $($_.Name)" }
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { nvidia-smi --query-gpu=name,memory.total --format=csv,noheader }
