# obf — Lua / Luau Obfuscator Detection & Deobfuscation Toolkit

Auto-detect which obfuscator was used on a Lua/Luau script, then route it to the correct deobfuscator pipeline.

Built from the **Lua Deobfuscation Vault** research corpus (40+ families fingerprinted).

---

## Quick start

```bash
# Detect obfuscator on a single file
python detector/detect.py path/to/script.lua

# JSON output
python detector/detect.py path/to/script.lua --json

# Scan a folder
python detector/detect.py samples/ -r
```

Example output:

```
============================================================
File: samples/luraph_example.lua
Size: 48,291 bytes
Primary:  Luraph  (99%)
Family:   luraph
VM:       yes
Deobf:    deobfuscators/luraph
Docs:     docs/atlas/Luraph Overview.md
```

---

## Structure

```
obf/
├── detector/
│   └── detect.py              # CLI fingerprint engine
├── fingerprints/
│   └── signatures.json        # 30+ family signatures (regex + contains)
├── deobfuscators/             # Per-family plugins (stubs → full pipelines)
│   ├── base.py
│   ├── luraph/
│   ├── moonsec/
│   ├── prometheus/
│   └── ...
├── docs/
│   ├── atlas/                 # One note per obfuscator family
│   ├── guides/
│   └── techniques/
├── samples/                   # Small representative samples
└── tools/                     # Helpers (extractors, dumpers, etc.)
```

---

## Supported families (detection)

| Family | Banner / signal strength | VM |
|--------|--------------------------|----|
| Luraph | Strong banner (v13 / v14+) | Yes |
| MoonSec V3 | Strong banner | Yes |
| PSU | Strong banner | Yes |
| IronBrew 1/3 | Strong markers | Yes |
| Prometheus | Weaker (structural) | Yes |
| SynapseXen | Strong local marker | Yes |
| MoonVeil | Strong banner | No |
| AZT / AntiLua / XHider / Xring / Luaq | Medium–strong | Yes |
| Asteria, Hercules, Boronide, 77fuscator, wYnFuscate, Catph, Dexfuscator, Goofyscator, RealVux, WeareDevs, LPS, Centurion, Buluark, Galactic, JayFuscator, LeakD, Ligtray, Obscura, LOT, Luast, Lunr | Banner / structural | Mixed |

Full fingerprint table: `fingerprints/signatures.json`  
Deep notes: `docs/atlas/`

---

## How detection works

1. Load `fingerprints/signatures.json`
2. Run each family’s patterns (regex / contains) against the source
3. Keep the highest-confidence hit per family
4. Sort by confidence → primary match
5. Report family id, confidence, VM flag, and suggested deobfuscator path

You can add new families by editing `signatures.json` — no code changes required for pure detection.

---

## Deobfuscator plugins

Each family gets a folder under `deobfuscators/`:

```
deobfuscators/
  luraph/
    __init__.py
    deobf.py          # main entry: deobfuscate(source: str) -> str
    notes.md
  moonsec/
    ...
```

The detector prints the suggested plugin path. A future orchestrator will auto-dispatch.

Most plugins are **stubs** right now. The research vault contains the deep analysis needed to implement them (VM layouts, opcode maps, string decoding, etc.).

---

## Docs

- `docs/atlas/` — one research note per obfuscator (fingerprints, VM shape, known cracks)
- `docs/Detector regex cheatsheet.md` — raw regex table
- `docs/Family comparison matrix.md` — side-by-side comparison
- `docs/00 Home.md` / `00 Master Index.md` — original vault navigation

This repo is the **actionable** layer. The full Obsidian vault (380+ notes, large sample corpus, case studies) remains the research source of truth.

---

## Adding a new fingerprint

1. Open `fingerprints/signatures.json`
2. Add a family object with id, patterns, deobfuscator path, docs
3. (Optional) Add `docs/atlas/MyObf.md` and a stub under `deobfuscators/myobf/`

---

## Roadmap

- [x] Fingerprint database + detector CLI
- [x] Atlas docs imported from research vault
- [ ] Plugin interface + auto-dispatch
- [ ] Luraph / MoonSec / Prometheus reference deobfuscators
- [ ] String decoder + constant folding helpers
- [ ] Benchmark harness against sample corpus
- [ ] Optional Git LFS / release for large sample packs

---

## License / intent

Research and defensive reverse-engineering tooling.  
Does not bypass authentication, paid gates, or protected endpoints.

---

**Source research:** Lua Deobfuscation Vault (Obsidian knowledge base)  
**Repo:** https://github.com/jaxonsfx-web/obf
