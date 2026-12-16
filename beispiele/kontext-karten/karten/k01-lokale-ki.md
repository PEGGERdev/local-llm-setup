# Lokale KI
- LM Studio (GUI) oder Ollama (CLI, API `localhost:11434`).
- 4-bit: 8-16 GB → ~9B; 24-32 GB → ~27B dicht oder MoE 35B-A3B (Stand Ende 2026 laut Reel: Qwen3.5 9B/27B).
- Faustregel: Modelldatei + ~20 % Kontext muss in (V)RAM passen. MoE schneller, verträgt RAM-Auslagerung besser.
- Zu wenig VRAM: kleinere Quant (Q4→Q3), weniger Kontext, Layer auf CPU.
- Dauerlast: Temperatur beobachten, Power-Limit senken kostet wenig.
- Lokal für Klassifizieren/Zusammenfassen/Masse; schweres Coding meist Cloud.
- [ungeprüft] extensa (gross auf 8-GB-GPU), Soup (Fine-Tuning auf 4-GB-GPU).
- [ungeprüft, Reel 12/2026] Qwen 4 (Apache-2.0), Unsloth-Desktop-App lagert auf SSD aus (3-bit ~18 GB RAM); `ollama launch claude --model qwen4` soll Claude Code lokal betreiben. Teilung: Claude für Schweres, lokal für lange/private Massenjobs.
- [ungeprüft] Homelab: alte AMD MI25 für viel VRAM.
