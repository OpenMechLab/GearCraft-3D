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


# ============================================================================
# 8. TIMING PULLEY MATH (GT2, HTD3M, HTD5M)
# ============================================================================

TIMING_PULLEY_SPECS: Dict[str, Dict[str, Any]] = {
    "GT2": {
        "name": "GT2 (2GT)",
        "pitch": 2.0,
        "pld": 0.254,
        "groove_depth": 0.75,
        "r_root": 0.555,
        "r_flank": 1.00,
        "flank_offset": 0.40,
        "r_shoulder": 0.15,
        "flange_thickness": 1.0,
        "flange_lip": 1.5,
        "default_belt_width": 6.0,
    },
    "HTD3M": {
        "name": "HTD 3M",
        "pitch": 3.0,
        "pld": 0.381,
        "groove_depth": 1.24,
        "r_root": 0.85,
        "r_flank": None,
        "flank_offset": 0.0,
        "r_shoulder": 0.30,
        "flange_thickness": 1.2,
        "flange_lip": 2.0,
        "default_belt_width": 9.0,
    },
    "HTD5M": {
        "name": "HTD 5M",
        "pitch": 5.0,
        "pld": 0.5715,
        "groove_depth": 2.16,
        "r_root": 1.44,
        "r_flank": None,
        "flank_offset": 0.0,
        "r_shoulder": 0.43,
        "flange_thickness": 1.5,
        "flange_lip": 2.5,
        "default_belt_width": 15.0,
    },
}


def calc_timing_pulley_parameters(pulley_type: str, num_teeth: int, belt_width: float = 6.0) -> Dict[str, float]:
    """Calculate standard pitch, outer, root, and flange dimensions for GT2, HTD3M, or HTD5M pulleys."""
    key = pulley_type.upper().strip()
    if key not in TIMING_PULLEY_SPECS:
        raise ValueError(f"Unsupported timing pulley type '{pulley_type}'. Choose from: GT2, HTD3M, HTD5M.")
    if num_teeth < 8:
        raise ValueError(f"Timing pulley tooth count must be >= 8, got {num_teeth}.")
    if belt_width <= 0.0:
        raise ValueError(f"Belt width must be > 0, got {belt_width}.")

    spec = TIMING_PULLEY_SPECS[key]
    pitch = spec["pitch"]
    pld = spec["pld"]
    h = spec["groove_depth"]

    pitch_dia = (num_teeth * pitch) / math.pi
    outer_dia = pitch_dia - 2.0 * pld
    root_dia = outer_dia - 2.0 * h
    flange_t = spec["flange_thickness"]
    flange_dia = outer_dia + 2.0 * spec["flange_lip"]
    total_pulley_width = belt_width + 2.0 * flange_t

    return {
        "pulley_type": key,
        "pitch": pitch,
        "pld": pld,
        "groove_depth": h,
        "pitch_diameter": pitch_dia,
        "outer_diameter": outer_dia,
        "root_diameter": root_dia,
        "pitch_radius": pitch_dia / 2.0,
        "outer_radius": outer_dia / 2.0,
        "root_radius": root_dia / 2.0,
        "flange_thickness": flange_t,
        "flange_lip": spec["flange_lip"],
        "flange_diameter": flange_dia,
        "flange_radius": flange_dia / 2.0,
        "belt_width": belt_width,
        "total_pulley_width": total_pulley_width,
    }


def _sample_arc(cx: float, cy: float, r: float, a_start: float, a_end: float, steps: int) -> List[Tuple[float, float]]:
    """Sample points along a circular arc from angle a_start to a_end (radians)."""
    return [
        (cx + r * math.cos(a_start + (a_end - a_start) * i / steps),
         cy + r * math.sin(a_start + (a_end - a_start) * i / steps))
        for i in range(steps + 1)
    ]


def generate_timing_pulley_groove_2d(
    pulley_type: str,
    outer_radius: float,
) -> List[Tuple[float, float]]:
    """
    Generate a single local timing pulley groove profile (centered at x=0, y=0 at outer radius line,
    extending downwards into y < 0). Returned points run strictly from left shoulder (x < 0, y = 0)
    to right shoulder (x > 0, y = 0), with smooth C1 tangency between all circular arcs.
    """
    key = pulley_type.upper().strip()
    spec = TIMING_PULLEY_SPECS[key]
    h = spec["groove_depth"]
    r_r = spec["r_root"]
    r_f = spec["r_flank"]
    b = spec["flank_offset"]
    r_s = spec["r_shoulder"]

    yc_r = -h + r_r
    yc_s = -r_s

    pts_right: List[Tuple[float, float]] = []

    if r_f is not None:
        # GT2 double-arc profile:
        # Center of root arc at (0, yc_r); center of right flank arc at (-b, yc_f)
        dy_fr = math.sqrt((r_f - r_r) ** 2 - b ** 2)
        yc_f = yc_r + dy_fr

        # Tangency point between root arc and right flank arc
        t_x = -b + (r_f / (r_f - r_r)) * b
        t_y = yc_f + (r_f / (r_f - r_r)) * (yc_r - yc_f)

        # Right shoulder arc center (externally tangent to right flank arc and line y=0)
        dx_sf = math.sqrt((r_f + r_s) ** 2 - (yc_f - yc_s) ** 2)
        xc_s = -b + dx_sf

        # Tangency point between right flank arc and right shoulder arc
        sf_x = -b + (r_f / (r_f + r_s)) * dx_sf
        sf_y = yc_f + (r_f / (r_f + r_s)) * (yc_s - yc_f)

        ang_r_bottom = -math.pi / 2.0
        ang_r_tan = math.atan2(t_y - yc_r, t_x - 0.0)
        pts_right.extend(_sample_arc(0.0, yc_r, r_r, ang_r_bottom, ang_r_tan, 8))

        ang_f_start = math.atan2(t_y - yc_f, t_x - (-b))
        ang_f_end = math.atan2(sf_y - yc_f, sf_x - (-b))
        pts_right.extend(_sample_arc(-b, yc_f, r_f, ang_f_start, ang_f_end, 8)[1:])

        ang_s_start = math.atan2(sf_y - yc_s, sf_x - xc_s)
        ang_s_end = math.pi / 2.0
        while ang_s_end > ang_s_start:
            ang_s_end -= 2.0 * math.pi
        pts_right.extend(_sample_arc(xc_s, yc_s, r_s, ang_s_start, ang_s_end, 6)[1:])
    else:
        # HTD3M / HTD5M curvilinear single-arc profile with tangent shoulder fillets
        dx_sr = math.sqrt((r_r + r_s) ** 2 - (yc_r - yc_s) ** 2)
        xc_s = dx_sr

        sr_x = (r_r / (r_r + r_s)) * dx_sr
        sr_y = yc_r + (r_r / (r_r + r_s)) * (yc_s - yc_r)

        ang_r_bottom = -math.pi / 2.0
        ang_r_tan = math.atan2(sr_y - yc_r, sr_x - 0.0)
        pts_right.extend(_sample_arc(0.0, yc_r, r_r, ang_r_bottom, ang_r_tan, 12))

        ang_s_start = math.atan2(sr_y - yc_s, sr_x - xc_s)
        ang_s_end = math.pi / 2.0
        # Always sweep clockwise over the top of the shoulder fillet to (xc_s, 0)
        while ang_s_end > ang_s_start:
            ang_s_end -= 2.0 * math.pi
        pts_right.extend(_sample_arc(xc_s, yc_s, r_s, ang_s_start, ang_s_end, 6)[1:])

    # Mirror left side (exclude bottom center duplicate)
    pts_left = [(-x, y) for (x, y) in reversed(pts_right[1:])]
    local_pts = pts_left + pts_right

    # Wrap smoothly onto the pulley cylinder of radius outer_radius using arc-length angle s / R
    # (for small grooves this maps exact curvilinear width along the outer circumference)
    wrapped: List[Tuple[float, float]] = []
    for x, y in local_pts:
        r = outer_radius + y
        ang = x / outer_radius
        wrapped.append((r * math.sin(ang), r * math.cos(ang)))

    return wrapped

