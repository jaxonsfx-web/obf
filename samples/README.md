# Samples

Put small representative obfuscated scripts here for testing detection.

Keep large multi-MB dumps out of git — use GitHub Releases or Git LFS instead.

Example:

```bash
python obf.py detect samples/my_script.lua
python obf.py deobf samples/my_script.lua -o samples/my_script.clean.lua
```
