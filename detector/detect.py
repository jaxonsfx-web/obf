#!/usr/bin/env python3
"""
Lua / Luau obfuscator detector.

Reads a script, matches against fingerprint signatures, and reports
the most likely obfuscator family with confidence scores.

Usage:
    python detect.py path/to/script.lua
    python detect.py path/to/script.lua --json
    python detect.py path/to/dir --recursive
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
SIGNATURES_PATH = ROOT / "fingerprints" / "signatures.json"


@dataclass
class Match:
    family_id: str
    family_name: str
    confidence: float
    pattern_notes: str
    deobfuscator: str
    docs: str
    is_vm: bool
    is_luau: bool


def load_signatures(path: Path = SIGNATURES_PATH) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def score_script(source: str, signatures: dict[str, Any]) -> list[Match]:
    """Return all matches sorted by confidence (highest first)."""
    results: list[Match] = []

    families = sorted(
        signatures.get("families", []),
        key=lambda f: f.get("priority", 0),
        reverse=True,
    )

    for family in families:
        best_conf = 0.0
        best_notes = ""

        for pat in family.get("patterns", []):
            ptype = pat.get("type", "regex")
            pattern = pat.get("pattern", "")
            conf = float(pat.get("confidence", 0.5))
            notes = pat.get("notes", "")

            matched = False
            if ptype == "regex":
                try:
                    if re.search(pattern, source, re.IGNORECASE | re.MULTILINE):
                        matched = True
                except re.error:
                    continue
            elif ptype == "contains":
                if pattern.lower() in source.lower():
                    matched = True

            if matched and conf > best_conf:
                best_conf = conf
                best_notes = notes

        if best_conf > 0:
            results.append(
                Match(
                    family_id=family["id"],
                    family_name=family["name"],
                    confidence=best_conf,
                    pattern_notes=best_notes,
                    deobfuscator=family.get("deobfuscator", ""),
                    docs=family.get("docs", ""),
                    is_vm=bool(family.get("vm", False)),
                    is_luau=bool(family.get("luau", False)),
                )
            )

    results.sort(key=lambda m: m.confidence, reverse=True)
    return results


def detect_file(path: Path, signatures: dict[str, Any]) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return {"path": str(path), "error": str(e), "matches": []}

    matches = score_script(text, signatures)
    primary = matches[0] if matches else None

    return {
        "path": str(path),
        "size": path.stat().st_size,
        "primary": asdict(primary) if primary else None,
        "matches": [asdict(m) for m in matches],
    }


def collect_files(paths: list[Path], recursive: bool) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            if recursive:
                files.extend(
                    f
                    for f in p.rglob("*")
                    if f.is_file()
                    and f.suffix.lower() in {".lua", ".luau", ".txt", ".obf", ""}
                )
            else:
                files.extend(
                    f
                    for f in p.iterdir()
                    if f.is_file()
                    and f.suffix.lower() in {".lua", ".luau", ".txt", ".obf", ""}
                )
    return files


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Detect which Lua/Luau obfuscator was used on a script."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        help="File(s) or directory to scan",
    )
    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recurse into directories",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON instead of human-readable text",
    )
    parser.add_argument(
        "--min-confidence",
        type=float,
        default=0.5,
        help="Minimum confidence to report (default 0.5)",
    )
    parser.add_argument(
        "--signatures",
        type=Path,
        default=SIGNATURES_PATH,
        help="Path to signatures.json",
    )
    args = parser.parse_args()

    if not args.signatures.is_file():
        print(f"Signatures not found: {args.signatures}", file=sys.stderr)
        return 1

    signatures = load_signatures(args.signatures)
    files = collect_files(args.paths, args.recursive)

    if not files:
        print("No files found.", file=sys.stderr)
        return 1

    reports = [detect_file(f, signatures) for f in files]

    for report in reports:
        report["matches"] = [
            m for m in report["matches"] if m["confidence"] >= args.min_confidence
        ]
        report["primary"] = report["matches"][0] if report["matches"] else None

    if args.json:
        print(json.dumps(reports, indent=2))
        return 0

    for report in reports:
        print("=" * 60)
        print(f"File: {report['path']}")
        print(f"Size: {report['size']:,} bytes")

        if report.get("error"):
            print(f"Error: {report['error']}")
            continue

        primary = report.get("primary")
        if not primary:
            print("Result: UNKNOWN (no confident match)")
            continue

        print(f"Primary:  {primary['family_name']}  ({primary['confidence']:.0%})")
        print(f"Family:   {primary['family_id']}")
        print(f"VM:       {'yes' if primary['is_vm'] else 'no'}")
        if primary.get("is_luau"):
            print("Luau:     yes")
        if primary.get("deobfuscator"):
            print(f"Deobf:    {primary['deobfuscator']}")
        if primary.get("docs"):
            print(f"Docs:     {primary['docs']}")
        if primary.get("pattern_notes"):
            print(f"Notes:    {primary['pattern_notes']}")

        if len(report["matches"]) > 1:
            print("\nOther candidates:")
            for m in report["matches"][1:4]:
                print(f"  - {m['family_name']} ({m['confidence']:.0%})")

    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
