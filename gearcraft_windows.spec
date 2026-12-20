# -*- mode: python ; coding: utf-8 -*-
# PyInstaller specification for Windows 64-bit build
import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_all

datas = [('GearCraft3D.png', '.'), ('GearCraft3D.ico', '.')]
binaries = []
hiddenimports = [
    'cli',
    'gui',
    'gear_math',
    'gear_builder',
    'tkinter',
    'tkinter.ttk',
    'tkinter.filedialog',
    'tkinter.messagebox',
]

# Collect all dynamic libraries and data for build123d, OCP / nanocct, and lib3mf
for pkg in ['build123d', 'OCP', 'nanocct', 'lib3mf']:
    try:
        tmp = collect_all(pkg)
        datas += tmp[0]
        binaries += tmp[1]
        hiddenimports += tmp[2]
    except Exception:
        pass

current_dir = os.path.abspath(SPECPATH)

a = Analysis(
    ['run.py'],
    pathex=[current_dir],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='gearcraft',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # Set to True so CLI works; GUI works seamlessly as well
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='GearCraft3D.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='gearcraft',
)
