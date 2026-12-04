---
tags: [atlas, luraph]
created: 2025-11-22
---
# Luraph (lura.ph) — the dominant Roblox obfuscator, v1 → v15.1+

by memcorrupt. STILL ACTIVELY BOTH WAYS (sample spread 2021→2025). The single
most-targeted obfuscator → dedicated vault section: [[10 Luraph Deep Dive/Luraph Deep Dive MOC]].

## Empirical tells (from corpus, 2025-11-22)
- Header comments (two eras):
  - v1–v10.2: `-- This file was generated using Luraph Obfuscator vX.Y by memcorrupt`
  - v14+: `-- This file was protected using Luraph Obfuscator vX.Y [https://lura.ph/]`
- VM handler style: `function(wB_)` / similar short param names
- Hex constants with underscores: `0X1__2`

See Detector regex cheatsheet and Luraph deep-dive notes for full pipeline.
