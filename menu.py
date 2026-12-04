#!/usr/bin/env python3
"""
Interactive menu for obf toolkit.

  [1] Deobfuscator  — pick a script/file, detect family, deobfuscate
  [2] Get Source    — URL, loadstring, or local file → save raw source

Run:
  python menu.py
  python obf.py          # opens menu when no subcommand given
"""

from __future__ import annotations

import importlib
from importlib import import_module
import re
import sys
import time
from pathlib import Path
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from detector.detect import load_signatures, score_script, SIGNATURES_PATH  # noqa: E402

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)
TIMEOUT = 30
OUTPUT_DIR = Path.home() / "Desktop" / "obf_output"


def clear() -> None:
    print("\n" * 1)


def line(char: str = "─", width: int = 56) -> None:
    print(char * width)


def title(text: str) -> None:
    print()
    line("═")
    print(f"  {text}")
    line("═")


def pause(msg: str = "Press Enter to continue...") -> None:
    try:
        input(f"\n{msg}")
    except (EOFError, KeyboardInterrupt):
        print()


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    try:
        value = input(f"{prompt}{suffix}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return ""
    return value or default


def pick_file_dialog(title_text: str = "Select a script file") -> Optional[Path]:
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.askopenfilename(
            title=title_text,
            filetypes=[
                ("Lua / text", "*.lua *.luau *.txt *.obf"),
                ("All files", "*.*"),
            ],
        )
        root.destroy()
        if path:
            return Path(path)
    except Exception:
        pass
    return None


def pick_file(prompt: str = "Select a script") -> Optional[Path]:
    title("Attach file")
    print("  [1] Browse files (file picker)")
    print("  [2] Type a path")
    print("  [0] Cancel")
    choice = ask("Choice")

    if choice == "1":
        path = pick_file_dialog(prompt)
        if path and path.is_file():
            print(f"Selected: {path}")
            return path
        if path is None:
            print("File picker unavailable or cancelled.")
            print("Falling back to path entry.")
        else:
            print("No file selected.")
            return None

    if choice in ("1", "2"):
        raw = ask("File path")
        if not raw:
            return None
        path = Path(raw).expanduser()
        if not path.is_file():
            print(f"File not found: {path}")
            return None
        return path

    return None


def load_plugin(family_id: str):
    try:
        mod = import_module(f"deobfuscators.{family_id}")
    except ImportError as e:
        return None, str(e)
    fn = getattr(mod, "deobfuscate", None)
    if not callable(fn):
        return None, "no deobfuscate()"
    return fn, None


def ensure_output_dir() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR


def action_deobfuscate() -> None:
    title("Deobfuscator")
    print("Attach a Lua/Luau script to detect + deobfuscate.")

    path = pick_file("Select obfuscated script")
    if path is None:
        print("Cancelled.")
        return

    try:
        source = path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        print(f"Could not read file: {e}")
        return

    print(f"\nFile: {path.name}  ({len(source):,} chars)")

    try:
        signatures = load_signatures()
    except Exception as e:
        print(f"Could not load signatures: {e}")
        return

    matches = score_script(source, signatures)
    if not matches:
        print("Could not detect obfuscator family.")
        force = ask("Force a family id? (leave empty to cancel)")
        if not force:
            return
        family_id = force.strip()
        family_name = family_id
    else:
        primary = matches[0]
        family_id = primary.family_id
        family_name = primary.family_name
        confidence = primary.confidence
        print(f"Detected: {family_name}  ({confidence:.0%})")
        print(f"VM: {'yes' if primary.is_vm else 'no'}")
        if len(matches) > 1:
            print("Other candidates:")
            for m in matches[1:4]:
                print(f"  - {m.family_name} ({m.confidence:.0%})")

        use = ask("Use this family? (Y/n)", "Y").lower()
        if use.startswith("n"):
            family_id = ask("Enter family id")
            if not family_id:
                print("Cancelled.")
                return
            family_name = family_id

    fn, err = load_plugin(family_id)
    if err:
        print(f"Plugin warning: {err}")
        from deobfuscators.base import StubDeobfuscator

        result = StubDeobfuscator(family_id, family_name).deobfuscate(source)
    else:
        print(f"Running deobfuscators/{family_id}/ ...")
        result = fn(source)

    out_dir = ensure_output_dir()
    out_path = out_dir / (path.stem + ".deobf.lua")
    out_path.write_text(result, encoding="utf-8")
    print(f"\nSaved: {out_path}")
    print(f"Size:  {len(result):,} chars")


def fetch_url(url: str) -> tuple[int, bytes, str]:
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    request = Request(url, headers=headers)
    with urlopen(request, timeout=TIMEOUT) as response:
        data = response.read()
        content_type = response.headers.get_content_type() or ""
        return response.status, data, content_type


def extract_loadstring_url(text: str) -> Optional[str]:
    patterns = [
        r"""loadstring\s*\(\s*(?:game:HttpGet|httpget|HttpGet)\s*\(\s*['\"]([^'\"]+)['\"]""",
        r"""(?:game:HttpGet|HttpGet)\s*\(\s*['\"]([^'\"]+)['\"]""",
        r"""https?://[^\s\"'<>]+""",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.I)
        if m:
            return m.group(1) if m.lastindex else m.group(0)
    return None


def action_get_source() -> None:
    title("Get Source")
    print("  [1] Attach file")
    print("  [2] Enter link (URL)")
    print("  [3] Enter loadstring / snippet")
    print("  [0] Cancel")
    choice = ask("Choice")

    source_bytes: Optional[bytes] = None
    label = "source"
    origin = ""

    if choice == "1":
        path = pick_file("Select source file")
        if path is None:
            print("Cancelled.")
            return
        source_bytes = path.read_bytes()
        label = path.stem
        origin = str(path)
        print(f"Loaded file: {path} ({len(source_bytes):,} bytes)")

    elif choice == "2":
        url = ask("URL")
        if not url:
            print("Cancelled.")
            return
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        print(f"Fetching: {url}")
        try:
            status, data, ctype = fetch_url(url)
            if status != 200:
                print(f"HTTP {status}")
                return
            source_bytes = data
            label = "url_source"
            origin = url
            print(f"OK — {len(data):,} bytes  ({ctype})")
        except (HTTPError, URLError, TimeoutError, OSError) as e:
            print(f"Fetch failed: {e}")
            return

    elif choice == "3":
        print("Paste loadstring / snippet (end with a blank line):")
        lines: list[str] = []
        try:
            while True:
                line_in = input()
                if line_in == "" and lines:
                    break
                lines.append(line_in)
        except (EOFError, KeyboardInterrupt):
            print()
        snippet = "\n".join(lines).strip()
        if not snippet:
            print("Cancelled.")
            return

        url = extract_loadstring_url(snippet)
        if url:
            print(f"Found URL in loadstring: {url}")
            go = ask("Fetch that URL? (Y/n)", "Y").lower()
            if not go.startswith("n"):
                try:
                    status, data, ctype = fetch_url(url)
                    if status != 200:
                        print(f"HTTP {status}")
                        return
                    source_bytes = data
                    label = "loadstring_fetch"
                    origin = url
                    print(f"OK — {len(data):,} bytes  ({ctype})")
                except (HTTPError, URLError, TimeoutError, OSError) as e:
                    print(f"Fetch failed: {e}")
                    return
            else:
                source_bytes = snippet.encode("utf-8")
                label = "loadstring_raw"
                origin = "pasted snippet"
        else:
            source_bytes = snippet.encode("utf-8")
            label = "snippet"
            origin = "pasted snippet"
            print(f"Saved pasted snippet ({len(source_bytes):,} bytes)")
    else:
        print("Cancelled.")
        return

    if source_bytes is None:
        return

    out_dir = ensure_output_dir()
    stamp = int(time.time())
    text_preview = source_bytes[:2000].decode("utf-8", errors="replace").lower()
    if "loadstring" in text_preview or "local " in text_preview or "function" in text_preview:
        ext = ".lua"
    elif source_bytes[:1] in (b"{", b"["):
        ext = ".json"
    else:
        ext = ".txt"

    out_path = out_dir / f"{label}_{stamp}{ext}"
    out_path.write_bytes(source_bytes)
    print(f"\nOrigin: {origin}")
    print(f"Saved:  {out_path}")
    print(f"Size:   {len(source_bytes):,} bytes")

    if ext == ".lua":
        run = ask("Run obfuscator detection on this source? (Y/n)", "Y").lower()
        if not run.startswith("n"):
            try:
                text = source_bytes.decode("utf-8", errors="replace")
                matches = score_script(text, load_signatures())
                if not matches:
                    print("No family detected.")
                else:
                    p = matches[0]
                    print(f"Detected: {p.family_name} ({p.confidence:.0%})  id={p.family_id}")
                    deobf = ask("Deobfuscate now? (y/N)", "N").lower()
                    if deobf.startswith("y"):
                        fn, err = load_plugin(p.family_id)
                        if err:
                            from deobfuscators.base import StubDeobfuscator
                            result = StubDeobfuscator(p.family_id, p.family_name).deobfuscate(text)
                        else:
                            result = fn(text)
                        deobf_path = out_dir / f"{label}_{stamp}.deobf.lua"
                        deobf_path.write_text(result, encoding="utf-8")
                        print(f"Deobfuscated: {deobf_path}")
            except Exception as e:
                print(f"Detect/deobf failed: {e}")


def main_menu() -> None:
    while True:
        title("obf toolkit")
        print("  [1] Deobfuscator")
        print("  [2] Get Source")
        print("  [3] List families")
        print("  [0] Exit")
        choice = ask("Choice")

        if choice == "1":
            action_deobfuscate()
            pause()
        elif choice == "2":
            action_get_source()
            pause()
        elif choice == "3":
            title("Known families")
            try:
                sigs = load_signatures()
                families = sorted(
                    sigs.get("families", []),
                    key=lambda f: (-f.get("priority", 0), f.get("name", "")),
                )
                print(f"{'ID':<16} {'Name':<22} {'VM'}")
                line()
                for f in families:
                    vm = "yes" if f.get("vm") else "no"
                    print(f"{f['id']:<16} {f['name']:<22} {vm}")
                print(f"\n{len(families)} families")
            except Exception as e:
                print(f"Error: {e}")
            pause()
        elif choice == "0" or choice.lower() in ("q", "quit", "exit"):
            print("Bye.")
            break
        else:
            print("Invalid choice.")


def main() -> int:
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nBye.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
