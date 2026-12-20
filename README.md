<div align="center">

# GearCraft 3D

<img src="GearCraft3D.png" width="128" alt="GearCraft 3D Icon" />

### High-Performance Parametric Gear CAD Generator & STEP Exporter

[![License: LGPL v2.1](https://img.shields.io/badge/License-LGPL_v2.1-blue.svg)](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.en.html)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Kernel: OpenCASCADE](https://img.shields.io/badge/Kernel-OpenCASCADE-green.svg)](https://dev.opencascade.org/)
[![Format: STEP AP214/242](https://img.shields.io/badge/Output-STEP%20%2F%20STL-orange.svg)](#features--supported-gear-types)
[![Platform: Linux | Windows](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows-purple.svg)](#quick-start)

A standalone engineering CAD application for generating precision gear geometries with native STEP (`.step` / `.stp`) and STL output. Powered by OpenCASCADE (via `build123d`), GearCraft generates watertight B-Rep solids in seconds without requiring FreeCAD or commercial CAD installations.

</div>

---

## Features & Supported Gear Types

| Tab / Gear Type | Description | Key Parameters |
|---|---|---|
| **Spur & Helical** *(Main)* | Cylindrical external gears: straight spur, single helical (left/right hand), and double-helical herringbone. | Module ($m$), Teeth ($z$), Pressure Angle ($\alpha$), Face Width ($H$), Helix Angle ($\beta$), Profile Shift ($x$), Backlash, Bores (Plain, DIN 6885 Keyway, Hex, Square), Mounting Hub (One Side / Both Sides, Radius, Height) |
| **Internal (Ring)** | Annular ring gears with continuous inward-pointing involute teeth. | Module ($m$), Teeth ($z$), Rim Thickness ($t$), Ring Height ($H$), Helix Angle ($\beta$), Backlash Clearance |
| **Linear Rack** | Linear gear strips with trapezoidal teeth and solid support base plate. | Module ($m$), Teeth Count ($z$), Face Width ($H$), Base Plate Thickness, Helix Angle ($\beta$) |
| **Bevel Gear** | Conical gears for intersecting 90° shafts, straight or spiral bevel. | Module ($m$), Teeth ($z$), Face Width ($w$), Pitch Cone Angle ($\delta$), Spiral Angle ($\beta_{spiral}$), Bore, Back Hub (Radius, Height) |
| **Worm Screw** | Power-transmission worm screws with standard trapezoidal thread. | Module ($m$), Starts / Threads ($z_1$), Pitch Diameter ($D$), Length ($L$), Pressure Angle ($\alpha$), Bore |
| **Planetary Set** | Complete meshed planetary assembly: Sun gear, $N$ orbiting Planet gears, and Ring casing. | Module ($m$), Sun Teeth ($Z_s$), Planet Teeth ($Z_p$), Planet Count ($N$), Face Width ($H$), Helix Angle ($\beta$) |
| **Timing Pulley** | Standard GT2 (2GT), HTD3M, and HTD5M timing belt pulleys with retaining flanges and exact tangent circular-arc tooth profiles. | Profile (`GT2`, `HTD3M`, `HTD5M`), Teeth ($z$), Belt Width ($W$), Bores (Plain, Keyway, Hex, Square), Mounting Hub (One Side / Both Sides, Radius, Height) |

---

## User Interface & Features (v5.4)

- **Smooth Curvilinear Helical & Herringbone Geometry**:
  - Multi-section smooth B-spline lofting (`ruled=False`) for single-helical, double-helical herringbone, and internal-helical gears—eliminating mid-face ruled splits on steep helix angles.
- **Timing Pulleys (`GT2`, `HTD3M`, `HTD5M`)**:
  - Mathematically exact C¹-tangent circular-arc groove profiles with proper pitch-line differential (PLD), retaining flanges, and watertight B-Rep extrusion.
  - Full bore options (`circular`, `keyway`, `square`, `hex`, `none`) and optional mounting hubs (`one side` / `both sides`, **Radius** & **Height**) matching spur/helical gear behavior.
  - Dedicated 2D axial cross-section preview showing flanges, belt groove width, `OD` / `PD` / `RD` lines, hub extensions, and through-bore/keyway channel.
- **Configurable Gear Hubs (Spur, Helical & Bevel)**:
  - Add precision cylindrical mounting hubs directly out of the box—no CAD software needed.
  - Selectable hub mode (`none`, `one side`, `both sides` on Spur/Helical; `back hub` on Bevel) with configurable **Radius** and **Height**.
  - Through-bores (circular, DIN 6885 keyway, square, hex) automatically cut cleanly through both the gear body and hub(s), with live 2D concentric hub preview and axial width specs.
- **Dual STEP & STL Multi-Format Export**:
  - Direct 1-click export to native **STEP AP214/242** (B-Rep CAD solid) or **STL** (triangulated 3D printing mesh), or **Both** simultaneously.
  - Automatic file extension synchronization with the file picker and CLI.
- **Clean Cold Engineering Interface**:
  - Uncluttered header with pure `GearCraft 3D` branding.
  - Minimal, distraction-free Settings dialog: Theme (`Dark Mode` / `Light Mode`) and Corners (`Rounded Corners` / `Classic Corners`) with zero floof.
  - Official high-resolution CAD gear icon (`GearCraft3D.png` / `GearCraft3D.ico`).
- **Clean Solid Planetary & Ring Gear Generation**:
  - Re-engineered internal ring gear tooth geometry using continuous 2D planar perimeter extrusion/loft.
  - Completely eliminates leftover wedge bodies (teeth cutouts) in tooth slots and guarantees 100% complete tooth cutting with zero CAD clean-up needed.
  - Planetary assembly exports exactly 5 clean manifold solids (Sun + Ring + 3 Planets) ready for instant downstream CAD, CAM, simulation, and 3D printing.
- **Eye-Friendly Color Themes**:
  - **Dark Mode**: Deep obsidian slate (`#0f1117`) with luminous indigo (`#6366f1`) accents.
  - **Discrete Light Mode**: Soft, low-glare neutral gray palette (`#d8dce2` / `#e5e8ed`) engineered specifically for eye comfort during prolonged engineering work—zero harsh pure white.
- **Integrated Live 2D Profile Preview**: Positioned directly below the parameter tabs for an immediate visual representation of pitch, base, tip, and root profiles.
- **High-Visibility Engineering Specs**: Real-time calculated pitch diameter ($d$), base diameter ($d_b$), tip diameter ($d_a$), root diameter ($d_f$), circular pitch ($p$), tooth thickness ($s$), and working center distance ($a$) presented in large, bold 12pt monospace text.
- **Direct STEP Export**: Exports clean, watertight OpenCASCADE AP214/AP242 STEP geometry ready for SolidWorks, Fusion 360, FreeCAD, Blender, CNC CAM, or 3D printing.

---

## Building Standalone Executables

### 1. Linux Standalone Binary (`.tar.gz`)
Run PyInstaller directly on Linux:
```bash
pyinstaller --noconfirm gearcraft.spec
cd dist && tar -czvf "GearCraft_V5.tar.gz" gearcraft
```

### 2. Windows Standalone Executable (`gearcraft.exe` / `.zip`)
Because PyInstaller compiles platform-native C++ DLLs (OpenCASCADE and Python C extensions), building a Windows executable requires a Windows environment. We've made this completely turnkey:

- **1-Click Local Build on Windows**:
  Simply double-click [`build_windows.bat`](build_windows.bat) (or run it in Command Prompt / PowerShell).
  It automatically sets up the environment, compiles `gearcraft.exe`, bundles all OpenCASCADE DLLs, embeds `GearCraft3D.ico`, and creates `gearcraft-windows-x64.zip`.

- **Automated Cloud Build (GitHub Actions)**:
  The repository includes [`.github/workflows/build_binaries.yml`](.github/workflows/build_binaries.yml). Pushing the repository to GitHub automatically triggers a build on native Microsoft Windows runners and produces downloadable Windows and Linux release packages.

---

## Quick Start

### Option 1: Standalone Portable Binary (No Python Required)
Download and extract `GearCraft_V5.tar.gz`:
```bash
tar -xzf "GearCraft_V5.tar.gz"
cd gearcraft
./gearcraft
```

### Option 2: Run with Python 3.10+
```bash
# Clone repository
git clone https://github.com/OpenMechLab/GearCraft-3D.git
cd GearCraft-3D

# Install dependencies
pip install -r requirements.txt

# Launch the Desktop GUI:
python3 run.py

# Or launch directly from the command line:
python3 run.py spur --module 2.5 --teeth 24 --height 20 --helix 15 -o helical_gear.step
python3 run.py rack --module 2.0 --teeth 30 --height 15 -o rack_strip.step
python3 run.py planetary --module 1.5 --sun-teeth 16 --planet-teeth 16 --num-planets 3 -o planetary.step
python3 run.py bevel --module 2.0 --teeth 20 --pitch-angle 45 -o bevel_gear.step
python3 run.py worm --module 2.0 --worm-diameter 24 --length 40 -o worm_screw.step
```

---

## Command Line Interface (CLI) Reference

Run `python3 run.py <type> --help` for specific options:

```bash
python3 run.py --help
python3 run.py spur --help
python3 run.py internal --help
python3 run.py rack --help
python3 run.py bevel --help
python3 run.py worm --help
python3 run.py planetary --help
```

---

## Python API Usage

You can also import and use GearCraft as a headless CAD library:

```python
from gear_builder import (
    generate_gear,
    generate_internal_gear,
    generate_planetary_system,
    export_gear_to_step,
)

# 1. Create a 24-tooth helical gear
gear = generate_gear(module=2.0, num_teeth=24, height=18.0, helix_angle=20.0, bore_diameter=10.0)
export_gear_to_step(gear, "helical_24t.step")

# 2. Create a planetary gear set assembly
assembly = generate_planetary_system(module=1.5, sun_teeth=16, planet_teeth=16, num_planets=3, height=12.0)
export_gear_to_step(assembly, "planetary_assembly.step")
```

---

## Source Material Attribution & Credits

GearCraft's involute mathematics, profile algorithms, and gear parameter transformations are adapted from:

1. **GearWorkBench**
   - **Author**: Chris Bruner
   - **Repository**: [https://github.com/iplayfast/GearWorkBench](https://github.com/iplayfast/GearWorkBench)
   - **License**: GNU Lesser General Public License v2.1 (LGPL-2.1)
   - Chris Bruner's original FreeCAD add-on provided the foundational formulas for involute profile shift, undercut limits, transverse helical conversions, and planetary tooth relationships.

2. **FreeCAD Project**
   - **Website**: [https://www.freecad.org](https://www.freecad.org)
   - **License**: LGPL-2.1+

3. **build123d**
   - **Authors**: Gumyr and contributors
   - **Repository**: [https://github.com/gumyr/build123d](https://github.com/gumyr/build123d)
   - **License**: Apache License 2.0

4. **Open CASCADE Technology (OCCT)**
   - **Website**: [https://dev.opencascade.org](https://dev.opencascade.org)
   - **License**: GNU LGPL-2.1 with Open CASCADE Exception

---

## License

This software is released under the **GNU Lesser General Public License v2.1 (LGPL-2.1)**.

### What This Means For You:
- **Maximum Freedom**: You are completely free to use, run, modify, share, and redistribute this software.
- **Commercial & Proprietary Friendly**: Because this is licensed under the *Lesser* GPL (LGPL-2.1), you may freely integrate, embed, or link GearCraft into proprietary, in-house, or commercial engineering pipelines without needing to open-source your surrounding software or the 3D models (STEP files) generated by it.
- **Copyleft for Core Library**: Modifications to the GearCraft library itself must remain open-source under LGPL-2.1 so the community continues to benefit.

See the [LICENSE](LICENSE) file for the complete legal text.
