"""
GearCraft — Standalone Parametric Gear Generator & STEP/STL Exporter.
Adapted from FreeCAD GearWorkBench.
"""

__version__ = "5.4.0"

from .gear_math import (
    calc_pitch_diameter,
    calc_base_diameter,
    calc_tip_diameter,
    calc_root_diameter,
    to_transverse_parameters,
    calc_helical_twist_deg,
    generate_tooth_profile_2d,
    calc_internal_outer_diameter,
    calc_internal_root_diameter,
    calc_internal_tip_diameter,
    generate_rack_tooth_2d,
    calc_bevel_parameters,
    calculate_planetary_teeth,
    calculate_planet_positions,
    TIMING_PULLEY_SPECS,
    calc_timing_pulley_parameters,
    generate_timing_pulley_groove_2d,
)
from .gear_builder import (
    generate_gear,
    generate_internal_gear,
    generate_rack_gear,
    generate_bevel_gear,
    generate_worm_screw,
    generate_planetary_system,
    generate_cycloid_gear,
    generate_timing_pulley,
    export_gear_to_step,
    export_gear_to_stl,
)

__all__ = [
    "calc_pitch_diameter",
    "calc_base_diameter",
    "calc_tip_diameter",
    "calc_root_diameter",
    "to_transverse_parameters",
    "calc_helical_twist_deg",
    "generate_tooth_profile_2d",
    "calc_internal_outer_diameter",
    "calc_internal_root_diameter",
    "calc_internal_tip_diameter",
    "generate_rack_tooth_2d",
    "calc_bevel_parameters",
    "calculate_planetary_teeth",
    "calculate_planet_positions",
    "generate_gear",
    "generate_internal_gear",
    "generate_rack_gear",
    "generate_bevel_gear",
    "generate_worm_screw",
    "generate_planetary_system",
    "generate_cycloid_gear",
    "TIMING_PULLEY_SPECS",
    "calc_timing_pulley_parameters",
    "generate_timing_pulley_groove_2d",
    "generate_timing_pulley",
    "export_gear_to_step",
    "export_gear_to_stl",
]
