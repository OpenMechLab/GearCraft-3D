#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Engineering Mathematics and Profile Generators for all Gear Types:
- Spur & Helical Gears
- Internal (Ring) Gears
- Rack Gears
- Bevel & Spiral Bevel Gears
- Worm Gears & Worm Wheels
- Planetary Gear Sets
- Cycloidal Gears

Adapted from Chris Bruner's FreeCAD GearWorkBench (LGPL-2.1).
"""

import math
from typing import List, Tuple, Dict, Any, Optional

DEG_TO_RAD = math.pi / 180.0
RAD_TO_DEG = 180.0 / math.pi

ADDENDUM_FACTOR = 1.0
DEDENDUM_FACTOR = 1.25


# ============================================================================
# 1. INVOLUTE SPUR & HELICAL MATH
# ============================================================================

def calc_pitch_diameter(module: float, num_teeth: int) -> float:
    """Calculate pitch diameter: d = m * z"""
    return module * num_teeth


def calc_base_diameter(pitch_diameter: float, pressure_angle_deg: float) -> float:
    """Calculate base circle diameter: db = d * cos(alpha)"""
    return pitch_diameter * math.cos(pressure_angle_deg * DEG_TO_RAD)


def calc_tip_diameter(pitch_diameter: float, module: float, profile_shift: float = 0.0) -> float:
    """Calculate outer/addendum diameter: da = d + 2 * m * (1.0 + x)"""
    return pitch_diameter + 2.0 * module * (ADDENDUM_FACTOR + profile_shift)


def calc_root_diameter(pitch_diameter: float, module: float, profile_shift: float = 0.0) -> float:
    """Calculate root/dedendum diameter: df = d - 2 * m * (1.25 - x)"""
    return pitch_diameter - 2.0 * module * (DEDENDUM_FACTOR - profile_shift)


def to_transverse_parameters(
    normal_module: float,
    normal_pressure_angle_deg: float,
    helix_angle_deg: float,
) -> Tuple[float, float]:
    """
    Convert normal manufacturing parameters to transverse (in-plane) values.
    mt = mn / cos(beta)
    tan(alpha_t) = tan(alpha_n) / cos(beta)
    """
    if abs(helix_angle_deg) < 1e-6:
        return normal_module, normal_pressure_angle_deg

    beta_rad = abs(helix_angle_deg) * DEG_TO_RAD
    cos_beta = math.cos(beta_rad)
    
    transverse_module = normal_module / cos_beta
    alpha_n_rad = normal_pressure_angle_deg * DEG_TO_RAD
    alpha_t_rad = math.atan(math.tan(alpha_n_rad) / cos_beta)
    transverse_pressure_angle_deg = alpha_t_rad * RAD_TO_DEG
    
    return transverse_module, transverse_pressure_angle_deg


def calc_helical_twist_deg(
    pitch_radius: float,
    gear_height: float,
    helix_angle_deg: float,
) -> float:
    """
    Calculate the total angular twist (in degrees) across the gear height.
    twist_rad = height * tan(beta) / pitch_radius
    """
    if abs(helix_angle_deg) < 1e-6 or pitch_radius <= 0:
        return 0.0

    beta_rad = helix_angle_deg * DEG_TO_RAD
    twist_rad = (gear_height * math.tan(beta_rad)) / pitch_radius
    return twist_rad * RAD_TO_DEG


def generate_tooth_profile_2d(
    module: float,
    num_teeth: int,
    pressure_angle_deg: float = 20.0,
    profile_shift: float = 0.0,
    backlash: float = 0.0,
    num_involute_points: int = 15,
    root_extension_factor: float = 0.98,
) -> Dict[str, Any]:
    """
    Compute 2D coordinates for a single symmetrical involute tooth profile centered on the +Y axis.
    """
    effective_shift = profile_shift - backlash

    dw = module * num_teeth
    rb = dw * math.cos(pressure_angle_deg * DEG_TO_RAD) / 2.0
    ra = dw / 2.0 + module * (ADDENDUM_FACTOR + effective_shift)
    rf = dw / 2.0 - module * (DEDENDUM_FACTOR - effective_shift)

    r_inner = rf * root_extension_factor

    # Angular thickness at base circle
    s_pitch = module * (math.pi / 2.0 + 2.0 * effective_shift * math.tan(pressure_angle_deg * DEG_TO_RAD))
    inv_alpha = math.tan(pressure_angle_deg * DEG_TO_RAD) - (pressure_angle_deg * DEG_TO_RAD)
    theta_base = s_pitch / dw + inv_alpha

    base_rotation = math.pi / 2.0 - theta_base

    start_radius = max(rb, rf)
    right_pts = []

    for i in range(num_involute_points):
        t = i / (num_involute_points - 1)
        r = start_radius + t * (ra - start_radius)
        if r <= rb:
            roll_angle = 0.0
        else:
            phi = math.acos(min(1.0, rb / r))
            roll_angle = math.tan(phi)

        x_inv = rb * (math.cos(roll_angle) + roll_angle * math.sin(roll_angle))
        y_inv = rb * (math.sin(roll_angle) - roll_angle * math.cos(roll_angle))

        x_rot = x_inv * math.cos(base_rotation) - y_inv * math.sin(base_rotation)
        y_rot = x_inv * math.sin(base_rotation) + y_inv * math.cos(base_rotation)

        if x_rot <= 0.001:
            right_pts.append((0.0, r))
            break
        right_pts.append((x_rot, y_rot))

    p_root_r = (r_inner * math.cos(base_rotation), r_inner * math.sin(base_rotation))
    left_pts = [(-x, y) for (x, y) in reversed(right_pts)]
    p_root_l = (-p_root_r[0], p_root_r[1])

    return {
        "module": module,
        "num_teeth": num_teeth,
        "pitch_diameter": dw,
        "pitch_radius": dw / 2.0,
        "base_radius": rb,
        "tip_radius": ra,
        "root_radius": rf,
        "r_inner": r_inner,
        "right_flank": right_pts,
        "left_flank": left_pts,
        "p_root_r": p_root_r,
        "p_root_l": p_root_l,
        "tip_r": right_pts[-1],
        "tip_l": left_pts[0],
    }


# ============================================================================
# 2. INTERNAL (RING) GEAR MATH
# ============================================================================

def calc_internal_tip_diameter(pitch_diameter: float, module: float, profile_shift: float = 0.0) -> float:
    """Internal gear tip (inner) diameter: da_int = d - 2 * m * (1.0 + x)"""
    return pitch_diameter - 2.0 * module * (ADDENDUM_FACTOR + profile_shift)


def calc_internal_root_diameter(pitch_diameter: float, module: float, profile_shift: float = 0.0) -> float:
    """Internal gear root diameter: df_int = d + 2 * m * (1.25 - x)"""
    return pitch_diameter + 2.0 * module * (DEDENDUM_FACTOR - profile_shift)


def calc_internal_outer_diameter(pitch_diameter: float, module: float, rim_thickness: float, profile_shift: float = 0.0) -> float:
    """Outside diameter of the ring casing: df_int + 2 * rim_thickness"""
    return calc_internal_root_diameter(pitch_diameter, module, profile_shift) + 2.0 * rim_thickness


# ============================================================================
# 3. RACK GEAR MATH
# ============================================================================

def generate_rack_tooth_2d(
    module: float,
    pressure_angle_deg: float = 20.0,
    backlash: float = 0.0,
) -> List[Tuple[float, float]]:
    """
    Generate 2D coordinates for a standard trapezoidal rack tooth profile.
    Returns [top_left, top_right, bottom_right, bottom_left] relative to tooth center.
    """
    addendum = module * ADDENDUM_FACTOR
    dedendum = module * DEDENDUM_FACTOR
    tan_alpha = math.tan(pressure_angle_deg * DEG_TO_RAD)
    half_pitch_width = (math.pi * module) / 4.0 - (backlash / 2.0)

    y_top = addendum
    x_top = half_pitch_width - (addendum * tan_alpha)
    y_bot = -dedendum
    x_bot = half_pitch_width + (dedendum * tan_alpha)

    return [
        (-x_top, y_top),
        (x_top, y_top),
        (x_bot, y_bot),
        (-x_bot, y_bot),
    ]


# ============================================================================
# 4. BEVEL GEAR MATH
# ============================================================================

def calc_bevel_parameters(
    module: float,
    num_teeth: int,
    face_width: float,
    pitch_angle_deg: float = 45.0,
) -> Dict[str, float]:
    """Calculate conical pitch cone distance and scale factors for bevel gear."""
    r_pitch = (module * num_teeth) / 2.0
    sin_delta = math.sin(pitch_angle_deg * DEG_TO_RAD)
    sin_delta = max(0.01, sin_delta)
    cone_dist = r_pitch / sin_delta

    # Face width should not exceed cone distance
    actual_face_width = min(face_width, cone_dist * 0.45)
    cone_dist_inner = cone_dist - actual_face_width
    scale_factor = cone_dist_inner / cone_dist

    # Axial height offset
    z_height = actual_face_width * math.cos(pitch_angle_deg * DEG_TO_RAD)

    return {
        "pitch_radius": r_pitch,
        "cone_distance": cone_dist,
        "face_width": actual_face_width,
        "scale_factor": scale_factor,
        "z_height": z_height,
        "inner_module": module * scale_factor,
    }


# ============================================================================
# 5. WORM GEAR MATH
# ============================================================================

def calc_worm_parameters(
    module: float,
    num_threads: int = 1,
    worm_pitch_diameter: float = 25.0,
    length: float = 40.0,
    pressure_angle_deg: float = 20.0,
) -> Dict[str, float]:
    """Calculate lead, pitch, and root/tip diameters for worm screw."""
    axial_pitch = math.pi * module
    lead = axial_pitch * num_threads
    lead_angle_rad = math.atan(lead / (math.pi * worm_pitch_diameter))

    addendum = module * ADDENDUM_FACTOR
    dedendum = module * DEDENDUM_FACTOR

    tip_diameter = worm_pitch_diameter + 2.0 * addendum
    root_diameter = worm_pitch_diameter - 2.0 * dedendum

    return {
        "axial_pitch": axial_pitch,
        "lead": lead,
        "lead_angle_deg": lead_angle_rad * RAD_TO_DEG,
        "tip_diameter": tip_diameter,
        "root_diameter": root_diameter,
        "addendum": addendum,
        "dedendum": dedendum,
    }


# ============================================================================
# 6. PLANETARY GEAR SET MATH
# ============================================================================

def calculate_planetary_teeth(
    sun_teeth: int,
    planet_teeth: int,
) -> int:
    """Ring teeth formula: Z_ring = Z_sun + 2 * Z_planet"""
    return sun_teeth + 2 * planet_teeth


def validate_planetary_assembly(
    sun_teeth: int,
    ring_teeth: int,
    num_planets: int = 3,
) -> bool:
    """Check assembly meshing constraint: (Z_sun + Z_ring) % N_planets == 0"""
    return (sun_teeth + ring_teeth) % num_planets == 0


def calculate_planet_positions(
    module: float,
    sun_teeth: int,
    planet_teeth: int,
    num_planets: int = 3,
) -> List[Dict[str, float]]:
    """Calculate orbit positions and rotation phase for each planet gear."""
    center_distance = module * (sun_teeth + planet_teeth) / 2.0
    planets = []

    for i in range(num_planets):
        orbit_angle = (2.0 * math.pi * i) / num_planets
        x = center_distance * math.cos(orbit_angle)
        y = center_distance * math.sin(orbit_angle)

        # Meshing phase rotation
        gear_ratio = sun_teeth / planet_teeth
        rotation_angle_deg = math.degrees(-orbit_angle * gear_ratio + math.pi)

        planets.append({
            "index": i + 1,
            "orbit_angle_deg": math.degrees(orbit_angle),
            "x": x,
            "y": y,
            "rotation_deg": rotation_angle_deg,
            "center_distance": center_distance,
        })

    return planets


# ============================================================================
# 7. CYCLOIDAL GEAR MATH
# ============================================================================

def generate_cycloid_profile_2d(
    module: float,
    num_teeth: int,
    addendum_factor: float = 1.0,
    dedendum_factor: float = 1.25,
    num_steps: int = 40,
) -> List[Tuple[float, float]]:
    """
    Generate 2D points for a cycloidal gear profile (clockwork standard).
    Combines epicycloid for tooth tip and hypocycloid for tooth flank.
    """
    R = (module * num_teeth) / 2.0
    Ra = R + module * addendum_factor
    Rf = R - module * dedendum_factor
    r_roll = 2.5 * module
    half_tooth_angle = math.pi / (2.0 * num_teeth)

    def get_epi(t):
        cx = (R + r_roll) * math.cos(t) - r_roll * math.cos((R + r_roll) / r_roll * t)
        cy = (R + r_roll) * math.sin(t) - r_roll * math.sin((R + r_roll) / r_roll * t)
        return cx, cy

    def get_hypo(t):
        cx = (R - r_roll) * math.cos(t) + r_roll * math.cos((R - r_roll) / r_roll * t)
        cy = -((R - r_roll) * math.sin(t) - r_roll * math.sin((R - r_roll) / r_roll * t))
        return cx, cy

    # Generate full tooth profile points
    pts = []
    # Hypocycloid from root to pitch
    for i in range(num_steps // 2):
        t = (i / (num_steps // 2)) * half_tooth_angle
        x, y = get_hypo(t)
        pts.append((x, y))

    # Epicycloid from pitch to tip
    for i in range(num_steps // 2):
        t = (i / (num_steps // 2)) * half_tooth_angle
        x, y = get_epi(t)
        pts.append((x, y))

    return pts
