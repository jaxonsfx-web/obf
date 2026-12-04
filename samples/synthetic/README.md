# Synthetic detection fixtures

One minimal `.lua` file per family with a banner/marker that should match.

```bash
python obf.py detect samples/synthetic/ -r
```

Expected: primary family matches the filename stem for every fixture.
