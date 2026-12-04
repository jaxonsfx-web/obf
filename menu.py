#!/usr/bin/env python3
"""
obf — clean interactive toolkit

  [1] Deobfuscator
  [2] Get Source

Run:  python3 obf.py
"""

from __future__ import annotations

import os
import re
import sys
import time
from importlib import import_module
from pathlib import Path
from typing import Optional
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from detector.detect import load_signatures, score_script  # noqa: E402

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)
TIMEOUT = 30
OUTPUT_DIR = Path.home() / "Desktop" / "obf_output"


def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def banner(subtitle: str = "") -> None:
    clear()
    print()
    print("  ╭──────────────────────────────────────╮")
    print("  │              o b f                   │")
    print("  │     lua / luau toolkit               │")
    print("  ╰──────────────────────────────────────╯")
    if subtitle:
        print(f"\n  {subtitle}")
    print()


def ask(prompt: str, default: str = "") -> str:
    hint = f"  ({default})" if default else ""
    try:
        if prompt:
            value = input(f"  {prompt}{hint}\n  › ").strip()
        else:
            value = input("  › ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return ""
    return value or default


def wait() -> None:
    try:
        input("\n  press enter…")
    except (EOFError, KeyboardInterrupt):
        print()


def say(msg: str) -> None:
    print(f"  {msg}")


def ok(msg: str) -> None:
    print(f"  ✓ {msg}")


def err(msg: str) -> None:
    print(f"  ✗ {msg}")


def browse_file(title: str = "Select a file") -> Optional[Path]:
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        try:
            root.attributes("-topmost", True)
        except Exception:
            pass
        path = filedialog.askopenfilename(
            title=title,
            filetypes=[
                ("Scripts", "*.lua *.luau *.txt *.obf"),
                ("All files", "*.*"),
            ],
        )
        root.destroy()
        if path:
            return Path(path)
    except Exception as e:
        err(f"file picker failed: {e}")
    return None


def fetch_url(url: str) -> bytes:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with urlopen(req, timeout=TIMEOUT) as res:
        if res.status != 200:
            raise RuntimeError(f"HTTP {res.status}")
        return res.read()


def extract_url(text: str) -> Optional[str]:
    patterns = [
        r"""loadstring\s*\(\s*(?:game:HttpGet|HttpGet|httpget)\s*\(\s*['\"]([^'\"]+)['\"]""",
        r"""(?:game:HttpGet|HttpGet)\s*\(\s*['\"]([^'\"]+)['\"]""",
        r"""https?://[^\s\"'<>\)]+""",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.I)
        if m:
            return m.group(1) if m.lastindex else m.group(0)
    return None


def looks_like_url(s: str) -> bool:
    s = s.strip()
    return s.startswith(("http://", "https://", "www.")) or (
        "." in s and " " not in s and "/" in s and not Path(s).expanduser().exists()
    )


def looks_like_path(s: str) -> bool:
    p = Path(s.strip().strip('"').strip("'")).expanduser()
    return p.is_file()


def resolve_source(raw: str) -> tuple[bytes, str, str]:
    raw = raw.strip().strip('"').strip("'")
    if not raw:
        raise ValueError("empty input")

    if looks_like_path(raw):
        path = Path(raw).expanduser()
        return path.read_bytes(), path.stem, str(path)

    if looks_like_url(raw) and "loadstring" not in raw.lower():
        data = fetch_url(raw)
        return data, "url_source", raw if raw.startswith("http") else "https://" + raw

    url = extract_url(raw)
    if url:
        say(f"found url → {url}")
        data = fetch_url(url)
        return data, "loadstring", url

    return raw.encode("utf-8"), "snippet", "pasted"


def ensure_out() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR


def guess_ext(data: bytes) -> str:
    head = data[:3000].decode("utf-8", errors="replace").lower()
    if any(x in head for x in ("local ", "function", "loadstring", "return ")):
        return ".lua"
    if data[:1] in (b"{", b"["):
        return ".json"
    return ".txt"


def load_plugin(family_id: str):
    try:
        mod = import_module(f"deobfuscators.{family_id}")
    except ImportError as e:
        return None, str(e)
    fn = getattr(mod, "deobfuscate", None)
    if not callable(fn):
        return None, "missing deobfuscate()"
    return fn, None


def run_deobf_on_text(source: str, preferred_path: Optional[Path] = None) -> Optional[Path]:
    sigs = load_signatures()
    matches = score_script(source, sigs)

    if not matches:
        err("could not detect obfuscator")
        family_id = ask("family id (blank to skip)")
        if not family_id:
            return None
        family_name = family_id
    else:
        primary = matches[0]
        family_id = primary.family_id
        family_name = primary.family_name
        ok(f"detected {family_name}  ({primary.confidence:.0%})")
        if primary.is_vm:
            say("vm: yes")
        if len(matches) > 1:
            others = ", ".join(f"{m.family_name} {m.confidence:.0%}" for m in matches[1:3])
            say(f"also: {others}")

    fn, plugin_err = load_plugin(family_id)
    if plugin_err:
        from deobfuscators.base import StubDeobfuscator
        say(f"plugin note: {plugin_err}")
        result = StubDeobfuscator(family_id, family_name).deobfuscate(source)
    else:
        say(f"running {family_id}…")
        result = fn(source)

    out_dir = ensure_out()
    stem = preferred_path.stem if preferred_path else family_id
    out = out_dir / f"{stem}.deobf.lua"
    out.write_text(result, encoding="utf-8")
    ok(f"saved {out}")
    return out


def screen_deobfuscator() -> None:
    banner("Deobfuscator")
    say("attach a script to detect + clean")
    print()
    say("opening file picker…")

    path = browse_file("Select obfuscated script")
    source = ""
    if path is None:
        print()
        say("cancelled — type a path or paste source instead")
        raw = ask("path or paste")
        if not raw:
            return
        try:
            if looks_like_path(raw):
                path = Path(raw).expanduser()
                source = path.read_text(encoding="utf-8", errors="replace")
            else:
                source = raw
        except Exception as e:
            err(str(e))
            wait()
            return
    else:
        ok(str(path))
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            err(str(e))
            wait()
            return

    print()
    say(f"{len(source):,} chars")
    print()
    try:
        run_deobf_on_text(source, path)
    except Exception as e:
        err(str(e))
    wait()


def screen_get_source() -> None:
    banner("Get Source")
    say("file  ·  link  ·  loadstring — all in one")
    print()
    say("opening file picker…")
    say("(cancel the picker to type a link or paste a loadstring)")
    print()

    path = browse_file("Select source file — or cancel to paste")
    raw = ""

    if path is not None:
        ok(str(path))
        raw = str(path)
    else:
        print()
        say("type a url, loadstring, or file path — then press enter")
        raw = ask("")
        if not raw:
            return

    print()
    try:
        say("resolving…")
        data, label, origin = resolve_source(raw)
        ok(f"{len(data):,} bytes  from  {origin}")
    except Exception as e:
        err(str(e))
        wait()
        return

    out_dir = ensure_out()
    stamp = int(time.time())
    ext = guess_ext(data)
    out = out_dir / f"{label}_{stamp}{ext}"
    out.write_bytes(data)
    ok(f"saved {out}")

    if ext == ".lua":
        print()
        go = ask("deobfuscate this?", "y").lower()
        if go.startswith("y"):
            try:
                text = data.decode("utf-8", errors="replace")
                run_deobf_on_text(text, out)
            except Exception as e:
                err(str(e))

    wait()


def screen_families() -> None:
    banner("Families")
    try:
        sigs = load_signatures()
        families = sorted(
            sigs.get("families", []),
            key=lambda f: (-f.get("priority", 0), f["name"]),
        )
        for f in families:
            vm = "vm" if f.get("vm") else "  "
            print(f"  {f['id']:<16} {f['name']:<22} {vm}")
        print()
        say(f"{len(families)} total")
    except Exception as e:
        err(str(e))
    wait()


def main() -> int:
    while True:
        banner()
        print("     [1]  Deobfuscator")
        print("     [2]  Get Source")
        print("     [3]  Families")
        print("     [0]  Exit")
        print()
        choice = ask("").strip().lower()

        if choice in ("1", "d", "deobf", "deobfuscator"):
            screen_deobfuscator()
        elif choice in ("2", "g", "get", "source"):
            screen_get_source()
        elif choice in ("3", "f", "list", "families"):
            screen_families()
        elif choice in ("0", "q", "quit", "exit"):
            clear()
            say("bye")
            print()
            break
        elif choice == "":
            continue
        else:
            err("unknown option")
            time.sleep(0.5)

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        clear()
        print("  bye\n")
        raise SystemExit(0)
