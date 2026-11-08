#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main launcher for GearCraft.
Launches GUI if no arguments are passed, or CLI if arguments are provided.
"""

import sys
import os
import glob

# Auto-detect build123d if running from an environment where it was installed to user-site or scratch venv
try:
    import build123d
except ModuleNotFoundError:
    candidates = [
        os.path.expanduser("~/.local/lib/python3.12/site-packages"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gear_env", "lib", "python3.12", "site-packages"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv", "lib", "python3.12", "site-packages"),
    ]
    candidates.extend(glob.glob(os.path.expanduser("~/.local/lib/python*/site-packages")))
    candidates.extend(glob.glob(os.path.expanduser("~/.local/lib/python*/dist-packages")))

    for path in candidates:
        if os.path.isdir(path) and path not in sys.path:
            sys.path.insert(0, path)
            try:
                import build123d
                break
            except ModuleNotFoundError:
                continue

def main():
    if len(sys.argv) > 1:
        from .cli import main as cli_main
        cli_main()
    else:
        has_display = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
        if sys.platform in ("win32", "darwin"):
            has_display = True

        if has_display:
            try:
                from .gui import main as gui_main
                gui_main()
                return
            except Exception as e:
                print(f"[Notice] GUI could not be opened ({e}), falling back to CLI help.")

        from .cli import main as cli_main
        sys.argv.append("--help")
        cli_main()

if __name__ == "__main__":
    main()
