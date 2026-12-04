#!/usr/bin/env python3
"""
obf — Lua / Luau obfuscator detect + deobfuscate toolkit

Interactive menu (default):
  python obf.py
  python menu.py

  [1] Deobfuscator  — attach file → detect → deobfuscate
  [2] Get Source    — URL / loadstring / file → save source

CLI commands:
  python obf.py detect script.lua
  python obf.py deobf script.lua -o cleaned.lua
  python obf.py list
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from detector.detect import (  # noqa: E402
    load_signatures,
    score_script,
    detect_file,
    collect_files,
    SIGNATURES_PATH,
)


def cmd_detect(args: argparse.Namespace) -> int:
    signatures = load_signatures(Path(args.signatures) if args.signatures else SIGNATURES_PATH)
    files = collect_files([Path(p) for p in args.paths], args.recursive)

    if not files:
        print("No files found.", file=sys.stderr)
        return 1

    reports = []
    for f in files:
        report = detect_file(f, signatures)
        report["matches"] = [
            m for m in report["matches"] if m["confidence"] >= args.min_confidence
        ]
        report["primary"] = report["matches"][0] if report["matches"] else None
        reports.append(report)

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


def load_plugin(family_id: str):
    try:
        mod = importlib.import_module(f"deobfuscators.{family_id}")
    except ImportError as e:
        return None, f"No plugin for family '{family_id}': {e}"

    fn = getattr(mod, "deobfuscate", None)
    if not callable(fn):
        return None, f"Plugin deobfuscators.{family_id} has no deobfuscate()"

    return fn, None


def cmd_deobf(args: argparse.Namespace) -> int:
    signatures = load_signatures(Path(args.signatures) if args.signatures else SIGNATURES_PATH)
    path = Path(args.path)

    if not path.is_file():
        print(f"Not a file: {path}", file=sys.stderr)
        return 1

    source = path.read_text(encoding="utf-8", errors="replace")

    family_id = args.family
    confidence = 1.0
    family_name = family_id or "unknown"

    if not family_id:
        matches = score_script(source, signatures)
        matches = [m for m in matches if m.confidence >= args.min_confidence]
        if not matches:
            print("Could not detect obfuscator. Use --family to force one.", file=sys.stderr)
            print("Known families: python obf.py list", file=sys.stderr)
            return 1
        primary = matches[0]
        family_id = primary.family_id
        family_name = primary.family_name
        confidence = primary.confidence
        print(f"Detected: {family_name} ({confidence:.0%})")
    else:
        print(f"Forced family: {family_id}")

    fn, err = load_plugin(family_id)
    if err:
        from deobfuscators.base import StubDeobfuscator

        print(f"Warning: {err}")
        print("Using generic stub deobfuscator.")
        stub = StubDeobfuscator(family_id, family_name, notes="No dedicated plugin yet")
        result = stub.deobfuscate(source)
    else:
        print(f"Running deobfuscators/{family_id}/ ...")
        result = fn(source)

    out_path = Path(args.output) if args.output else path.with_suffix(path.suffix + ".deobf.lua")
    out_path.write_text(result, encoding="utf-8")
    print(f"Wrote: {out_path}  ({len(result):,} chars)")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    signatures = load_signatures(Path(args.signatures) if args.signatures else SIGNATURES_PATH)
    families = sorted(
        signatures.get("families", []),
        key=lambda f: (-f.get("priority", 0), f.get("name", "")),
    )

    if args.json:
        print(json.dumps(families, indent=2))
        return 0

    print(f"{'ID':<16} {'Name':<22} {'VM':<5} {'Priority'}")
    print("-" * 55)
    for f in families:
        vm = "yes" if f.get("vm") else "no"
        print(f"{f['id']:<16} {f['name']:<22} {vm:<5} {f.get('priority', 0)}")

    print(f"\n{len(families)} families")
    return 0


def main() -> int:
    # No args → interactive menu
    if len(sys.argv) == 1:
        from menu import main as menu_main
        return menu_main()

    parser = argparse.ArgumentParser(
        prog="obf",
        description="Lua/Luau obfuscator detection and deobfuscation toolkit",
    )
    parser.add_argument(
        "--signatures",
        default=str(SIGNATURES_PATH),
        help="Path to signatures.json",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_detect = sub.add_parser("detect", help="Identify obfuscator family")
    p_detect.add_argument("paths", nargs="+", help="File(s) or directory")
    p_detect.add_argument("-r", "--recursive", action="store_true")
    p_detect.add_argument("--json", action="store_true")
    p_detect.add_argument("--min-confidence", type=float, default=0.5)
    p_detect.set_defaults(func=cmd_detect)

    p_deobf = sub.add_parser("deobf", help="Detect and deobfuscate")
    p_deobf.add_argument("path", help="Obfuscated script")
    p_deobf.add_argument("-o", "--output", help="Output path")
    p_deobf.add_argument("--family", help="Force family id (skip detection)")
    p_deobf.add_argument("--min-confidence", type=float, default=0.5)
    p_deobf.set_defaults(func=cmd_deobf)

    p_list = sub.add_parser("list", help="List known families")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
