---
tags: [atlas, luraph]
created: 2025-11-22
---
# Luraph (lura.ph)

Dominant Roblox obfuscator, v1 → v15.1+ by memcorrupt.

## Detection
- v1–v13: `-- This file was generated using Luraph Obfuscator vX.Y by memcorrupt`
- v14+: `-- This file was protected using Luraph Obfuscator vX.Y [https://lura.ph/]`
- VM handler style: `function(wB_)` short params
- Hex constants with underscores: `0X1__2`

## Notes
VM-based. Highest priority fingerprint (100).
See deobfuscators/luraph/ for pipeline (stub until implemented).
