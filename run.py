#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone launcher for GearCraft.
Automatically detects and mounts virtual environment or local packages if needed.
"""

import sys
import os
import glob

# Auto-detect build123d if not in current environment
try:
    import build123d
except ModuleNotFoundError:
    # Check known fallback locations (local venv and user site-packages)
    candidates = [
        os.path.expanduser("~/.local/lib/python3.12/site-packages"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gear_env", "lib", "python3.12", "site-packages"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv", "lib", "python3.12", "site-packages"),
    ]
    # Also search any python3.* site-packages in ~/.local/lib
    candidates.extend(glob.glob(os.path.expanduser("~/.local/lib/python*/site-packages")))
    candidates.extend(glob.glob(os.path.expanduser("~/.local/lib/python*/dist-packages")))

    found = False
    for path in candidates:
        if os.path.isdir(path) and path not in sys.path:
            sys.path.insert(0, path)
            try:
                import build123d
                found = True
                break
            except ModuleNotFoundError:
                continue

    if not found:
        print("\n[!] 'build123d' is not installed in the active Python environment.", file=sys.stderr)
        print("Please install it with:\n    pip install build123d\n", file=sys.stderr)
        sys.exit(1)

# Ensure this package directory is in sys.path
pkg_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(pkg_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
if pkg_dir not in sys.path:
    sys.path.insert(0, pkg_dir)

# Top-level imports for packagers and runtime
try:
    import gear_math
    import gear_builder
    import cli
    import gui
except ImportError:
    from . import gear_math
    from . import gear_builder
    from . import cli
    from . import gui

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cli.main()
    else:
        has_display = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
        if sys.platform in ("win32", "darwin"):
            has_display = True

        if has_display:
            try:
                gui.main()
                sys.exit(0)
            except Exception as e:
                print(f"[Notice] GUI could not start ({e}), falling back to CLI help.\n")

        sys.argv.append("--help")
        cli.main()
