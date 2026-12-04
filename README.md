# obf — Lua / Luau Obfuscator Detection & Deobfuscation

Detect which obfuscator was used on a Lua/Luau script, then route it to the matching deobfuscator plugin.

Fingerprints and research notes come from the **Lua Deobfuscation Vault** (40+ families).

---

## Install

```bash
git clone https://github.com/jaxonsfx-web/obf.git
cd obf
```

## Usage

```bash
# Detect
python obf.py detect path/to/script.lua
python obf.py detect samples/ -r
python obf.py detect script.lua --json

# Detect + deobfuscate
python obf.py deobf path/to/script.lua
python obf.py deobf path/to/script.lua -o cleaned.lua
python obf.py deobf path/to/script.lua --family luraph

# List known families
python obf.py list
```

## Structure

```
obf/
├── obf.py                  # Main CLI (detect / deobf / list)
├── detector/detect.py      # Fingerprint engine
├── fingerprints/signatures.json
├── deobfuscators/          # One plugin folder per family
├── docs/atlas/             # Research notes
└── samples/                # Test fixtures
```

## How detection works

1. Load fingerprints/signatures.json
2. Match regex / contains patterns
3. Rank by confidence → primary family
4. Report family, VM flag, plugin path, docs

## Deobfuscator plugins

Each family: `deobfuscators/<family_id>/__init__.py` must expose `deobfuscate(source: str) -> str`.
Most are stubs today so the pipeline runs end-to-end.

## Supported families

Luraph, MoonSec, Prometheus, PSU, IronBrew, SynapseXen, MoonVeil, AZT, AntiLua, XHider, Xring, Luaq, Asteria, Hercules, Boronide, Centurion, Obscura, Luast, WeareDevs, Galactic, Buluark, Catph, Dexfuscator, Goofyscator, RealVux, wYnFuscate, LeakD, Ligtray, Lunr, LOT, JayFuscator, LPS, LuaObfuscator, 77fuscator, and more.

## Adding a fingerprint

Edit `fingerprints/signatures.json`, then add `deobfuscators/<id>/__init__.py`.

## Docs

- `docs/atlas/` — per-family research notes
- `docs/Detector regex cheatsheet.md`
- `docs/Family comparison matrix.md`

Research / defensive reverse-engineering only.

**Repo:** https://github.com/jaxonsfx-web/obf
