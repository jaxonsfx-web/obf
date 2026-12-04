---
tags: [atlas, reference]
created: 2025-11-22
---
# Detection patterns (per family)

| family | best regex / test |
|---|---|
| Luraph ≤v13 | `-- This file was generated using Luraph Obfuscator v\d[\d.]* by memcorrupt` |
| Luraph v14+ | `-- This file was protected using Luraph Obfuscator v\d[\d.]* \[https://lura\.ph/\]` |
| Luraph VM | `function\([wB_][,)]` chains + `0X\d__?\d` |
| MoonSec V3 | `\(\[\[This file was protected with MoonSec V3\]\]\):gsub` |
| PSU | `obfuscated using PSU Obfuscator \d[\d.A]*` |
| Prometheus | (none plain) — inline decimal-escaped const array + literal `return\(function` |
| Asteria | `obfuscated by Asteria v[\d.]+` |
| IronBrew1 | `ironbrew1 free` |
| IronBrew3 | `ironbrew3:tm:` |
| SynapseXen | `local SynapseXen_\w+=select` |
| MoonVeil | `MoonVeil Obfuscator v\d` |
| 77fuscator | `\[\[77fuscator [\d.]+` |
| Boronide | `herrtt'?s obfuscator, v[\d.]+` |
| Hercules | `Obfuscated by Hercules v[\d.]+` |
| wYnFuscate | `Protected by wYnFuscate` |
| LuaObfuscator | `obfuscated @ discord\.gg/jZ9v5ME6eU` |
| LPS | `return\(function\(a,b,b,b,` |
| Catph | `Protected By Catph V[\d.]+` |
| Dexfuscator | `protected using Dexfuscator v\d` |
| Goofyscator | `protected by goofyscator V\d` |
| RealVuxObfuscate | `// Obfuscated Using RealVuxObfuscate V[\d.]+` |
| WeareDevs | `https://wearedevs\.net/obfuscator` |
| Centurion | `return select\(2, ?"Centurion v[\d.]+"` + centurion.best |
| Buluark | `BULUARK3` + dsc.gg/obfuscation |
| Galactic | `Galactic Protection v[\d.]+` |
| JayFuscator | `JayFuscator` in first comment block |
| LeakD | `LeakD V[\d.]+` |
| Ligtray | `Lightray v\d` |
| Obscura | `Obscura VM` |
| LOT | lotlua.up.railway.app |
| Luast | `luast v[\d.]+` / `LuaST V[\d.]+` |
| Lunr | `Lunr v[\d.]+` |

Markers can be stripped — also run structural/statistical checks.

Source: Lua Deobfuscation Vault research corpus.
