#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Command-line interface for GearCraft — supporting all parametric gear types:
- Spur & Helical Gears
- Internal (Ring) Gears
- Rack Gears
- Bevel Gears
- Worm Drive Screws
- Planetary Gear Sets
"""

import argparse
import sys
import os
import time

try:
    from .gear_math import (
        calc_pitch_diameter,
        calc_base_diameter,
        calc_tip_diameter,
        calc_root_diameter,
        to_transverse_parameters,
        calc_helical_twist_deg,
        calculate_planetary_teeth,
    )
    from .gear_builder import (
        generate_gear,
        generate_internal_gear,
        generate_rack_gear,
        generate_bevel_gear,
        generate_worm_screw,
        generate_planetary_system,
        generate_timing_pulley,
        export_gear_to_step,
        export_gear_to_stl,
    )
except ImportError:
    from gear_math import (
        calc_pitch_diameter,
        calc_base_diameter,
        calc_tip_diameter,
        calc_root_diameter,
        to_transverse_parameters,
        calc_helical_twist_deg,
        calculate_planetary_teeth,
    )
    from gear_builder import (
        generate_gear,
        generate_internal_gear,
        generate_rack_gear,
        generate_bevel_gear,
        generate_worm_screw,
        generate_planetary_system,
        generate_timing_pulley,
        export_gear_to_step,
        export_gear_to_stl,
    )


def create_parser():
    parser = argparse.ArgumentParser(
        description="GearCraft — Multi-type Parametric Gear Generator with STEP output.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="gear_type", help="Gear type to generate")

    # 1. Spur / Helical (Default)
    p_spur = subparsers.add_parser("spur", help="Spur, Helical, or Herringbone gear")
    p_spur.add_argument("-m", "--module", type=float, default=2.0, help="Gear module")
    p_spur.add_argument("-z", "--teeth", type=int, default=20, help="Number of teeth")
    p_spur.add_argument("-a", "--pressure-angle", type=float, default=20.0, help="Pressure angle (deg)")
    p_spur.add_argument("-H", "--height", type=float, default=15.0, help="Face width / height (mm)")
    p_spur.add_argument("-b", "--helix", type=float, default=0.0, help="Helix angle (deg)")
    p_spur.add_argument("--herringbone", action="store_true", help="Double helical herringbone")
    p_spur.add_argument("-x", "--profile-shift", type=float, default=0.0, help="Profile shift x")
    p_spur.add_argument("--backlash", type=float, default=0.0, help="Backlash allowance (mm)")
    p_spur.add_argument("--bore-type", type=str, default="circular", choices=["none", "circular", "keyway", "square", "hex"])
    p_spur.add_argument("-d", "--bore-diameter", type=float, default=8.0)
    p_spur.add_argument("--keyway-width", type=float, default=2.0)
    p_spur.add_argument("--keyway-depth", type=float, default=1.0)
    p_spur.add_argument("--hub", type=str, default="none", choices=["none", "one_side", "both_sides"], help="Mounting hub type")
    p_spur.add_argument("--hub-radius", type=float, default=14.0, help="Hub radius (mm)")
    p_spur.add_argument("--hub-height", type=float, default=10.0, help="Hub height extending from gear face (mm)")
    p_spur.add_argument("-o", "--output", type=str, default="spur_gear.step")

    # 2. Internal (Ring) Gear
    p_int = subparsers.add_parser("internal", help="Internal ring gear")
    p_int.add_argument("-m", "--module", type=float, default=2.0, help="Gear module")
    p_int.add_argument("-z", "--teeth", type=int, default=40, help="Number of internal teeth")
    p_int.add_argument("-a", "--pressure-angle", type=float, default=20.0, help="Pressure angle (deg)")
    p_int.add_argument("-H", "--height", type=float, default=15.0, help="Ring height (mm)")
    p_int.add_argument("-t", "--rim-thickness", type=float, default=5.0, help="Outer rim thickness (mm)")
    p_int.add_argument("-b", "--helix", type=float, default=0.0, help="Helix angle (deg)")
    p_int.add_argument("--backlash", type=float, default=0.15, help="Backlash clearance (mm)")
    p_int.add_argument("-o", "--output", type=str, default="internal_gear.step")

    # 3. Rack Gear
    p_rack = subparsers.add_parser("rack", help="Linear gear rack")
    p_rack.add_argument("-m", "--module", type=float, default=2.0, help="Gear module")
    p_rack.add_argument("-z", "--teeth", type=int, default=20, help="Number of teeth")
    p_rack.add_argument("-a", "--pressure-angle", type=float, default=20.0, help="Pressure angle (deg)")
    p_rack.add_argument("-H", "--height", type=float, default=15.0, help="Rack face width (mm)")
    p_rack.add_argument("--base-thickness", type=float, default=5.0, help="Base thickness below roots (mm)")
    p_rack.add_argument("-b", "--helix", type=float, default=0.0, help="Helix angle (deg)")
    p_rack.add_argument("-o", "--output", type=str, default="rack_gear.step")

    # 4. Bevel Gear
    p_bev = subparsers.add_parser("bevel", help="Straight or spiral bevel gear")
    p_bev.add_argument("-m", "--module", type=float, default=2.0, help="Gear module")
    p_bev.add_argument("-z", "--teeth", type=int, default=20, help="Number of teeth")
    p_bev.add_argument("-w", "--face-width", type=float, default=12.0, help="Face width along cone (mm)")
    p_bev.add_argument("--pitch-angle", type=float, default=45.0, help="Pitch cone angle (deg)")
    p_bev.add_argument("-a", "--pressure-angle", type=float, default=20.0, help="Pressure angle (deg)")
    p_bev.add_argument("--spiral-angle", type=float, default=0.0, help="Spiral angle (deg)")
    p_bev.add_argument("-d", "--bore-diameter", type=float, default=8.0)
    p_bev.add_argument("--hub", type=str, default="none", choices=["none", "back_hub"], help="Back hub type")
    p_bev.add_argument("--hub-radius", type=float, default=12.0, help="Hub radius (mm)")
    p_bev.add_argument("--hub-height", type=float, default=10.0, help="Hub height extending from back face (mm)")
    p_bev.add_argument("-o", "--output", type=str, default="bevel_gear.step")

    # 5. Worm Gear
    p_worm = subparsers.add_parser("worm", help="Worm drive screw")
    p_worm.add_argument("-m", "--module", type=float, default=2.0, help="Axial module")
    p_worm.add_argument("-n", "--threads", type=int, default=1, help="Number of thread starts")
    p_worm.add_argument("-D", "--worm-diameter", type=float, default=24.0, help="Pitch diameter of worm (mm)")
    p_worm.add_argument("-L", "--length", type=float, default=40.0, help="Length of worm screw (mm)")
    p_worm.add_argument("-a", "--pressure-angle", type=float, default=20.0, help="Pressure angle (deg)")
    p_worm.add_argument("-d", "--bore-diameter", type=float, default=8.0)
    p_worm.add_argument("-o", "--output", type=str, default="worm_screw.step")

    # 6. Planetary Set
    p_plan = subparsers.add_parser("planetary", help="Planetary gear set assembly")
    p_plan.add_argument("-m", "--module", type=float, default=1.5, help="Gear module")
    p_plan.add_argument("--sun-teeth", type=int, default=16, help="Sun teeth count")
    p_plan.add_argument("--planet-teeth", type=int, default=16, help="Planet teeth count")
    p_plan.add_argument("-n", "--num-planets", type=int, default=3, help="Number of planet gears (e.g. 3 or 4)")
    p_plan.add_argument("-H", "--height", type=float, default=12.0, help="Gear thickness (mm)")
    p_plan.add_argument("-b", "--helix", type=float, default=0.0, help="Helix angle (deg)")
    p_plan.add_argument("-o", "--output", type=str, default="planetary_set.step")

    # 7. Timing Pulley (GT2, HTD3M, HTD5M)
    p_pul = subparsers.add_parser("pulley", help="Timing belt pulley (GT2, HTD3M, HTD5M)")
    p_pul.add_argument("-t", "--type", dest="pulley_type", type=str, default="GT2", choices=["GT2", "HTD3M", "HTD5M"], help="Timing belt tooth profile")
    p_pul.add_argument("-z", "--teeth", type=int, default=20, help="Number of teeth")
    p_pul.add_argument("-w", "--belt-width", type=float, default=6.0, help="Belt groove width (mm)")
    p_pul.add_argument("--bore-type", type=str, default="circular", choices=["none", "circular", "keyway", "square", "hex"])
    p_pul.add_argument("-d", "--bore-diameter", type=float, default=5.0)
    p_pul.add_argument("--keyway-width", type=float, default=2.0)
    p_pul.add_argument("--keyway-depth", type=float, default=1.0)
    p_pul.add_argument("--hub", type=str, default="none", choices=["none", "one_side", "both_sides"], help="Mounting hub type")
    p_pul.add_argument("--hub-radius", type=float, default=8.0, help="Hub radius (mm)")
    p_pul.add_argument("--hub-height", type=float, default=6.0, help="Hub height extending from flange (mm)")
    p_pul.add_argument("-o", "--output", type=str, default="timing_pulley.step")

    return parser


def main():
    parser = create_parser()

    # Backwards compatibility: if user ran with legacy top-level args (like -m, --teeth without subcommand)
    valid_subcmds = {"spur", "internal", "rack", "bevel", "worm", "planetary", "pulley", "-h", "--help"}
    if len(sys.argv) > 1 and sys.argv[1] not in valid_subcmds:
        sys.argv.insert(1, "spur")

    args = parser.parse_args()

    if not args.gear_type:
        args.gear_type = "spur"

    print("==================================================")
    print(f"  GearCraft Gear Generator: [{args.gear_type.upper()}]")
    print("==================================================")
    t0 = time.time()

    if args.gear_type == "spur":
        solid = generate_gear(
            module=args.module,
            num_teeth=args.teeth,
            pressure_angle=args.pressure_angle,
            height=args.height,
            helix_angle=args.helix,
            herringbone=args.herringbone,
            profile_shift=args.profile_shift,
            backlash=args.backlash,
            bore_type=args.bore_type,
            bore_diameter=args.bore_diameter,
            keyway_width=args.keyway_width,
            keyway_depth=args.keyway_depth,
            hub_type=args.hub,
            hub_radius=args.hub_radius,
            hub_height=args.hub_height,
        )
    elif args.gear_type == "internal":
        solid = generate_internal_gear(
            module=args.module,
            num_teeth=args.teeth,
            pressure_angle=args.pressure_angle,
            height=args.height,
            rim_thickness=args.rim_thickness,
            helix_angle=args.helix,
            backlash=args.backlash,
        )
    elif args.gear_type == "rack":
        solid = generate_rack_gear(
            module=args.module,
            num_teeth=args.teeth,
            pressure_angle=args.pressure_angle,
            height=args.height,
            base_thickness=args.base_thickness,
            helix_angle=args.helix,
        )
    elif args.gear_type == "bevel":
        solid = generate_bevel_gear(
            module=args.module,
            num_teeth=args.teeth,
            face_width=args.face_width,
            pitch_angle_deg=args.pitch_angle,
            pressure_angle=args.pressure_angle,
            spiral_angle=args.spiral_angle,
            bore_diameter=args.bore_diameter,
            hub_type=args.hub,
            hub_radius=args.hub_radius,
            hub_height=args.hub_height,
        )
    elif args.gear_type == "worm":
        solid = generate_worm_screw(
            module=args.module,
            num_threads=args.threads,
            worm_diameter=args.worm_diameter,
            length=args.length,
            pressure_angle=args.pressure_angle,
            bore_diameter=args.bore_diameter,
        )
    elif args.gear_type == "planetary":
        solid = generate_planetary_system(
            module=args.module,
            sun_teeth=args.sun_teeth,
            planet_teeth=args.planet_teeth,
            num_planets=args.num_planets,
            height=args.height,
            helix_angle=args.helix,
        )
    elif args.gear_type == "pulley":
        solid = generate_timing_pulley(
            pulley_type=args.pulley_type,
            num_teeth=args.teeth,
            belt_width=args.belt_width,
            bore_type=args.bore_type,
            bore_diameter=args.bore_diameter,
            keyway_width=args.keyway_width,
            keyway_depth=args.keyway_depth,
            hub_type=args.hub,
            hub_radius=args.hub_radius,
            hub_height=args.hub_height,
        )

    out_path = os.path.abspath(args.output)
    ext = os.path.splitext(out_path)[1].lower()
    if ext == ".stl":
        print(f"Exporting STL mesh file to: {out_path}")
        export_gear_to_stl(solid, out_path)
    else:
        print(f"Exporting STEP CAD file to: {out_path}")
        export_gear_to_step(solid, out_path)
    print(f"Done! Finished in {time.time() - t0:.2f}s.")
    print("==================================================")


if __name__ == "__main__":
    main()
