#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GearCraft 3D — Parametric Gear CAD Generator & STEP Exporter (V3)
Supports:
- Spur & Helical Gears (Primary Tab)
- Internal (Ring) Gears
- Linear Rack Gears
- Bevel Gears (Straight & Spiral)
- Worm Drive Screws
- Planetary Gear Set Assembly

Features:
- Antigravity-inspired aesthetic: Sleek Segmented Pill Tabs & Pill Buttons
- Discrete, comfortable Light Gray theme (low-glare, eye-friendly, no harsh white)
- Dark Mode with deep obsidian / indigo Antigravity palette
- Unclipped vertical list layout for Settings preferences
- Large high-visibility engineering specifications readout alongside 2D profile preview
- Live 2D geometry preview positioned below parameters
- Fast OpenCASCADE AP214/AP242 STEP Solid CAD export
"""

import os
import sys
import math
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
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
    from . import __version__ as APP_VERSION
except ImportError:
    from gear_math import (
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
    try:
        from __init__ import __version__ as APP_VERSION
    except ImportError:
        APP_VERSION = "5.4.0"

# Antigravity Palettes:
# - Dark: Deep obsidian slate with glowing indigo
# - Light: Discrete, comfortable soft neutral gray (no harsh pure white)
THEMES = {
    "dark": {
        "bg": "#0f1117",
        "frame_bg": "#161922",
        "surface_bg": "#1e2230",
        "input_bg": "#242838",
        "input_fg": "#f1f5f9",
        "text": "#f1f5f9",
        "text_muted": "#94a3b8",
        "accent": "#6366f1",
        "accent_hover": "#818cf8",
        "canvas_bg": "#0a0b10",
        "border": "#2b3145",
        "success": "#34d399",
        "pitch_circle": "#38bdf8",
        "base_circle": "#fb923c",
        "hub_circle": "#c084fc",
        "readout_bg": "#12141d",
        "readout_val": "#818cf8",
    },
    "light": {
        "bg": "#d8dce2",          # Soft discrete neutral gray
        "frame_bg": "#e5e8ed",    # Gentle card surface
        "surface_bg": "#ced3dc",  # Pill tab bar container
        "input_bg": "#edf0f4",    # Muted discrete input box
        "input_fg": "#1e2430",    # Charcoal text
        "text": "#1e2430",        # Charcoal text
        "text_muted": "#505869",  # Slate muted text
        "accent": "#4338ca",      # Antigravity Deep Indigo
        "accent_hover": "#3730a3",
        "canvas_bg": "#dee2e8",   # Soft, low-glare canvas background
        "border": "#b8bfc9",      # Crisp subtle border
        "success": "#047857",     # Emerald profile outline
        "pitch_circle": "#0284c7",# Cyan pitch circle
        "base_circle": "#c2410c", # Amber base circle
        "hub_circle": "#7e22ce",  # Deep violet hub circle
        "readout_bg": "#e2e6eb",  # Discrete readout background
        "readout_val": "#1d4ed8",
    },
}


class PillButton(tk.Canvas):
    """
    Antigravity-styled Pill / Capsule button widget.
    Renders pixel-smooth rounded capsules or classic sharp CAD rectangles
    with full hover, click, disabled states and dynamic theme adaptability.
    """

    def __init__(
        self,
        parent,
        text,
        command=None,
        width=120,
        height=32,
        bg_color="#6366f1",
        hover_color="#818cf8",
        text_color="#ffffff",
        parent_bg=None,
        font=("Inter", 9, "bold"),
        is_rounded=True,
        border_color=None,
        radius=14,
        cursor="hand2",
    ):
        p_bg = parent_bg if parent_bg else (parent.cget("bg") if hasattr(parent, "cget") else "#161922")
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
            bg=p_bg,
            cursor=cursor,
        )
        self.text = text
        self.command = command
        self.btn_width = width
        self.btn_height = height
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.parent_bg = p_bg
        self.font = font
        self.is_rounded = is_rounded
        self.border_color = border_color
        self.radius = radius
        self.is_hovered = False
        self.is_disabled = False

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<ButtonRelease-1>", self._on_release)

        self.redraw()

    def set_disabled(self, disabled: bool):
        self.is_disabled = disabled
        self.configure(cursor="arrow" if disabled else "hand2")
        self.redraw()

    def set_text(self, text: str):
        self.text = text
        self.redraw()

    def update_style(
        self,
        bg_color=None,
        hover_color=None,
        text_color=None,
        parent_bg=None,
        is_rounded=None,
        border_color=None,
        radius=None,
    ):
        if bg_color is not None:
            self.bg_color = bg_color
        if hover_color is not None:
            self.hover_color = hover_color
        if text_color is not None:
            self.text_color = text_color
        if parent_bg is not None:
            self.parent_bg = parent_bg
            self.configure(bg=parent_bg)
        if is_rounded is not None:
            self.is_rounded = is_rounded
        if border_color is not None:
            self.border_color = border_color
        if radius is not None:
            self.radius = radius
        self.redraw()

    def config(self, **kwargs):
        if "state" in kwargs:
            state = kwargs.pop("state")
            self.set_disabled(state == tk.DISABLED or state == "disabled")
        if kwargs:
            super().configure(**kwargs)

    configure = config

    def _on_enter(self, event):
        if not self.is_disabled:
            self.is_hovered = True
            self.redraw()

    def _on_leave(self, event):
        if not self.is_disabled:
            self.is_hovered = False
            self.redraw()

    def _on_click(self, event):
        pass

    def _on_release(self, event):
        if not self.is_disabled and self.command:
            if 0 <= event.x <= self.btn_width and 0 <= event.y <= self.btn_height:
                self.command()

    def redraw(self):
        self.delete("all")
        w = self.btn_width
        h = self.btn_height
        curr_bg = self.hover_color if (self.is_hovered and not self.is_disabled) else self.bg_color

        if self.is_disabled:
            curr_bg = self.border_color if self.border_color else "#444444"

        if self.is_rounded:
            r = min(self.radius, (h - 2) // 2)
            # Smooth capsule polygon
            points = [
                1 + r, 1,
                w - 1 - r, 1,
                w - 1, 1,
                w - 1, 1 + r,
                w - 1, h - 1 - r,
                w - 1, h - 1,
                w - 1 - r, h - 1,
                1 + r, h - 1,
                1, h - 1,
                1, h - 1 - r,
                1, 1 + r,
                1, 1,
            ]
            outline = self.border_color if self.border_color else curr_bg
            self.create_polygon(points, smooth=True, fill=curr_bg, outline=outline, width=1)
        else:
            outline = self.border_color if self.border_color else curr_bg
            self.create_rectangle(1, 1, w - 1, h - 1, fill=curr_bg, outline=outline, width=1)

        txt_col = self.text_color if not self.is_disabled else "#888888"
        self.create_text(w // 2, h // 2, text=self.text, fill=txt_col, font=self.font)


class ModernGearApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GearCraft 3D")
        self.geometry("1020x910")
        self.minsize(920, 800)

        # Set window icon
        self._set_app_icon()

        # Settings state
        self.current_theme = "dark"
        self.corner_style = "rounded"  # "rounded" (Antigravity Pill) or "square"
        self.export_format = tk.StringVar(value="STEP")  # "STEP", "STL", or "Both"

        self.c = THEMES[self.current_theme]
        self.configure(bg=self.c["bg"])

        self.active_tab = "spur"
        self._init_theme_styles()
        self._build_layout()
        self._on_params_changed()

    def _set_app_icon(self):
        candidates = [
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "GearCraft3D.png"),
            os.path.join(getattr(sys, "_MEIPASS", ""), "GearCraft3D.png"),
            os.path.join(os.getcwd(), "GearCraft3D.png"),
        ]
        for icon_path in candidates:
            if icon_path and os.path.isfile(icon_path):
                try:
                    self.app_icon = tk.PhotoImage(file=icon_path)
                    self.iconphoto(True, self.app_icon)
                    break
                except Exception:
                    pass

    def _init_theme_styles(self):
        self.c = THEMES[self.current_theme]
        self.configure(bg=self.c["bg"])

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(".", background=self.c["frame_bg"], foreground=self.c["text"], font=("Inter", 9))
        style.configure("TFrame", background=self.c["frame_bg"])

        # LabelFrame styling
        style.configure(
            "TLabelframe",
            background=self.c["frame_bg"],
            foreground=self.c["accent"],
            bordercolor=self.c["border"],
            relief="groove" if self.corner_style == "square" else "ridge",
            padding=10,
        )
        style.configure(
            "TLabelframe.Label",
            background=self.c["frame_bg"],
            foreground=self.c["accent"],
            font=("Inter", 9, "bold"),
        )

        # Standard inputs
        style.configure("TLabel", background=self.c["frame_bg"], foreground=self.c["text"], font=("Inter", 9))
        style.configure("TEntry", fieldbackground=self.c["input_bg"], foreground=self.c["input_fg"], insertcolor=self.c["text"])
        style.map(
            "TEntry",
            fieldbackground=[("disabled", self.c["surface_bg"])],
            foreground=[("disabled", self.c["text_muted"])],
        )
        style.configure("TSpinbox", fieldbackground=self.c["input_bg"], foreground=self.c["input_fg"], insertcolor=self.c["text"])
        style.configure("TCombobox", fieldbackground=self.c["input_bg"], foreground=self.c["input_fg"])
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", self.c["input_bg"])],
            foreground=[("readonly", self.c["input_fg"])],
        )
        style.configure("TCheckbutton", background=self.c["frame_bg"], foreground=self.c["text"])

    def _build_layout(self):
        # Header banner with Title & Settings Button
        self.header = tk.Frame(self, bg=self.c["bg"], pady=12, padx=16)
        self.header.pack(fill=tk.X)

        self.lbl_app_title = tk.Label(
            self.header,
            text="GearCraft 3D",
            font=("Inter", 16, "bold"),
            fg=self.c["accent"],
            bg=self.c["bg"],
        )
        self.lbl_app_title.pack(side=tk.LEFT)

        # Pill Settings Button all the way to the right
        self.btn_settings = PillButton(
            self.header,
            text="⚙ Settings",
            command=self._open_settings_dialog,
            width=100,
            height=32,
            bg_color=self.c["surface_bg"],
            hover_color=self.c["input_bg"],
            text_color=self.c["text"],
            parent_bg=self.c["bg"],
            font=("Inter", 9, "bold"),
            is_rounded=(self.corner_style == "rounded"),
            border_color=self.c["border"],
            radius=14,
        )
        self.btn_settings.pack(side=tk.RIGHT)

        # Version indicator immediately to the left of Settings
        self.lbl_version = tk.Label(
            self.header,
            text=f"v{APP_VERSION}",
            font=("Inter", 9, "bold"),
            fg=self.c["text_muted"],
            bg=self.c["bg"],
        )
        self.lbl_version.pack(side=tk.RIGHT, padx=(0, 12))

        # Main Vertical Container
        self.main_container = tk.Frame(self, bg=self.c["bg"])
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 6))

        # Upper Area: Tabbed Parameter Inputs Card
        self.param_card = tk.Frame(
            self.main_container,
            bg=self.c["frame_bg"],
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.param_card.pack(fill=tk.X, expand=False, pady=(0, 8))

        # Antigravity Segmented Pill Tab Bar Container
        self.tab_bar_frame = tk.Frame(
            self.param_card,
            bg=self.c["surface_bg"],
            padx=6,
            pady=6,
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.tab_bar_frame.pack(fill=tk.X, padx=10, pady=(10, 0))

        tab_specs = [
            ("spur", "Spur & Helical", 125),
            ("internal", "Internal Ring", 115),
            ("rack", "Rack Gear", 95),
            ("bevel", "Bevel Gear", 100),
            ("worm", "Worm Screw", 105),
            ("planetary", "Planetary Set", 115),
            ("pulley", "Timing Pulley", 120),
        ]

        self.tab_buttons = {}
        for tab_id, label, width in tab_specs:
            btn = PillButton(
                self.tab_bar_frame,
                text=label,
                command=lambda tid=tab_id: self._select_tab(tid),
                width=width,
                height=32,
                bg_color=self.c["accent"] if tab_id == self.active_tab else self.c["surface_bg"],
                hover_color=self.c["accent_hover"] if tab_id == self.active_tab else self.c["input_bg"],
                text_color="#ffffff" if tab_id == self.active_tab else self.c["text_muted"],
                parent_bg=self.c["surface_bg"],
                font=("Inter", 9, "bold"),
                is_rounded=(self.corner_style == "rounded"),
                radius=14,
            )
            btn.pack(side=tk.LEFT, padx=3)
            self.tab_buttons[tab_id] = btn

        # Tab Content Area
        self.tab_content = tk.Frame(self.param_card, bg=self.c["frame_bg"], padx=10, pady=8)
        self.tab_content.pack(fill=tk.BOTH, expand=True)

        self.tab_frames = {}

        # Tab 1: Spur & Helical (Main Tab)
        self.tab_spur = tk.Frame(self.tab_content, bg=self.c["frame_bg"])
        self.tab_frames["spur"] = self.tab_spur
        self._build_tab_spur()

        # Tab 2: Internal Ring
        self.tab_internal = tk.Frame(self.tab_content, bg=self.c["frame_bg"])
        self.tab_frames["internal"] = self.tab_internal
        self._build_tab_internal()

        # Tab 3: Rack Gear
        self.tab_rack = tk.Frame(self.tab_content, bg=self.c["frame_bg"])
        self.tab_frames["rack"] = self.tab_rack
        self._build_tab_rack()

        # Tab 4: Bevel Gear
        self.tab_bevel = tk.Frame(self.tab_content, bg=self.c["frame_bg"])
        self.tab_frames["bevel"] = self.tab_bevel
        self._build_tab_bevel()

        # Tab 5: Worm Screw
        self.tab_worm = tk.Frame(self.tab_content, bg=self.c["frame_bg"])
        self.tab_frames["worm"] = self.tab_worm
        self._build_tab_worm()

        # Tab 6: Planetary Set
        self.tab_plan = tk.Frame(self.tab_content, bg=self.c["frame_bg"])
        self.tab_frames["planetary"] = self.tab_plan
        self._build_tab_planetary()

        # Tab 7: Timing Pulley
        self.tab_pulley = tk.Frame(self.tab_content, bg=self.c["frame_bg"])
        self.tab_frames["pulley"] = self.tab_pulley
        self._build_tab_pulley()

        # Display initial tab
        self._select_tab("spur")

        # Lower Area: Live 2D Preview & Engineering Specifications Box (BELOW parameters)
        self.preview_box = ttk.LabelFrame(
            self.main_container,
            text=" Live 2D Profile Preview & Engineering Specifications ",
            padding=10,
        )
        self.preview_box.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        # Two-column layout inside lower box: Left = Canvas, Right = Large Specs Readout
        self.lower_inner = tk.Frame(self.preview_box, bg=self.c["frame_bg"])
        self.lower_inner.pack(fill=tk.BOTH, expand=True)

        # Left side: Live 2D Canvas Preview
        self.canvas_frame = tk.Frame(self.lower_inner, bg=self.c["frame_bg"], width=300)
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 14))

        self.canvas = tk.Canvas(
            self.canvas_frame,
            bg=self.c["canvas_bg"],
            width=280,
            height=280,
            highlightthickness=1,
            highlightbackground=self.c["border"],
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Canvas Legend
        self.legend_frame = tk.Frame(self.canvas_frame, bg=self.c["frame_bg"], pady=4)
        self.legend_frame.pack(fill=tk.X)
        self._update_legend()

        # Right side: Large Engineering Specifications Card
        self.specs_card = tk.Frame(
            self.lower_inner,
            bg=self.c["readout_bg"],
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
            padx=14,
            pady=10,
        )
        self.specs_card.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.lbl_specs_title = tk.Label(
            self.specs_card,
            text="ENGINEERING SPECIFICATIONS",
            font=("Inter", 11, "bold"),
            fg=self.c["accent"],
            bg=self.c["readout_bg"],
            anchor="w",
        )
        self.lbl_specs_title.pack(fill=tk.X, pady=(0, 8))

        self.lbl_specs = tk.Label(
            self.specs_card,
            text="",
            font=("Courier", 12, "bold"),
            justify=tk.LEFT,
            bg=self.c["readout_bg"],
            fg=self.c["text"],
            anchor="nw",
        )
        self.lbl_specs.pack(fill=tk.BOTH, expand=True)

        # Footer Bar: Export Path & Generate Button
        self.footer = tk.Frame(
            self,
            bg=self.c["frame_bg"],
            padx=14,
            pady=10,
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.footer.pack(fill=tk.X, padx=14, pady=(0, 6))

        self.lbl_dest = tk.Label(
            self.footer,
            text="Export Destination:",
            font=("Inter", 9, "bold"),
            bg=self.c["frame_bg"],
            fg=self.c["text"],
        )
        self.lbl_dest.pack(side=tk.LEFT, padx=(0, 8))

        # Action controls packed from right-to-left
        self.btn_export = PillButton(
            self.footer,
            text="⚡ Generate & Export STEP",
            command=self._on_generate_clicked,
            width=230,
            height=36,
            bg_color=self.c["accent"],
            hover_color=self.c["accent_hover"],
            text_color="#ffffff",
            parent_bg=self.c["frame_bg"],
            font=("Inter", 10, "bold"),
            is_rounded=(self.corner_style == "rounded"),
            radius=16,
        )
        self.btn_export.pack(side=tk.RIGHT, padx=(8, 0))

        # Format selector: Segmented pill container (STEP | STL | Both)
        self.format_frame = tk.Frame(
            self.footer,
            bg=self.c["surface_bg"],
            padx=3,
            pady=3,
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.format_frame.pack(side=tk.RIGHT, padx=(0, 8))

        self.btn_fmt_step = PillButton(
            self.format_frame,
            text="STEP",
            command=lambda: self._set_export_format("STEP"),
            width=50,
            height=28,
            bg_color=self.c["accent"],
            hover_color=self.c["accent_hover"],
            text_color="#ffffff",
            parent_bg=self.c["surface_bg"],
            font=("Inter", 8, "bold"),
            is_rounded=(self.corner_style == "rounded"),
            radius=12,
        )
        self.btn_fmt_step.pack(side=tk.LEFT, padx=(0, 2))

        self.btn_fmt_stl = PillButton(
            self.format_frame,
            text="STL",
            command=lambda: self._set_export_format("STL"),
            width=50,
            height=28,
            bg_color=self.c["surface_bg"],
            hover_color=self.c["input_bg"],
            text_color=self.c["text"],
            parent_bg=self.c["surface_bg"],
            font=("Inter", 8, "bold"),
            is_rounded=(self.corner_style == "rounded"),
            radius=12,
        )
        self.btn_fmt_stl.pack(side=tk.LEFT, padx=(0, 2))

        self.btn_fmt_both = PillButton(
            self.format_frame,
            text="Both",
            command=lambda: self._set_export_format("Both"),
            width=50,
            height=28,
            bg_color=self.c["surface_bg"],
            hover_color=self.c["input_bg"],
            text_color=self.c["text"],
            parent_bg=self.c["surface_bg"],
            font=("Inter", 8, "bold"),
            is_rounded=(self.corner_style == "rounded"),
            radius=12,
        )
        self.btn_fmt_both.pack(side=tk.LEFT)

        self.btn_browse = PillButton(
            self.footer,
            text="Browse...",
            command=self._browse_file,
            width=85,
            height=34,
            bg_color=self.c["surface_bg"],
            hover_color=self.c["input_bg"],
            text_color=self.c["text"],
            parent_bg=self.c["frame_bg"],
            font=("Inter", 9),
            is_rounded=(self.corner_style == "rounded"),
            border_color=self.c["border"],
            radius=14,
        )
        self.btn_browse.pack(side=tk.RIGHT, padx=(0, 8))

        self.var_outpath = tk.StringVar(value=os.path.abspath("my_gear.step"))
        self.ent_path = tk.Entry(
            self.footer,
            textvariable=self.var_outpath,
            bg=self.c["input_bg"],
            fg=self.c["input_fg"],
            insertbackground=self.c["text"],
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
            bd=1 if self.corner_style == "square" else 0,
        )
        self.ent_path.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8), ipady=5)

        # Status Bar
        self.lbl_status = tk.Label(
            self,
            text="Ready",
            bg=self.c["bg"],
            fg=self.c["text_muted"],
            font=("Inter", 8),
            anchor="w",
            padx=14,
            pady=3,
        )
        self.lbl_status.pack(side=tk.BOTTOM, fill=tk.X)

    def _select_tab(self, tab_id):
        self.active_tab = tab_id
        for tid, frame in self.tab_frames.items():
            if tid == tab_id:
                frame.pack(fill=tk.BOTH, expand=True)
            else:
                frame.pack_forget()

        is_rnd = (self.corner_style == "rounded")
        for tid, btn in self.tab_buttons.items():
            if tid == tab_id:
                btn.update_style(
                    bg_color=self.c["accent"],
                    hover_color=self.c["accent_hover"],
                    text_color="#ffffff",
                    parent_bg=self.c["surface_bg"],
                    is_rounded=is_rnd,
                    radius=14,
                )
            else:
                btn.update_style(
                    bg_color=self.c["surface_bg"],
                    hover_color=self.c["input_bg"],
                    text_color=self.c["text_muted"],
                    parent_bg=self.c["surface_bg"],
                    is_rounded=is_rnd,
                    radius=14,
                )
        self._on_params_changed()

    def _update_legend(self):
        for child in self.legend_frame.winfo_children():
            child.destroy()
        self._add_legend_item(self.legend_frame, "Pitch (d)", self.c["pitch_circle"])
        self._add_legend_item(self.legend_frame, "Base (db)", self.c["base_circle"])
        self._add_legend_item(self.legend_frame, "Profile", self.c["success"])
        self._add_legend_item(self.legend_frame, "Hub", self.c["hub_circle"])

    def _add_legend_item(self, parent, text, color):
        f = tk.Frame(parent, bg=self.c["frame_bg"])
        f.pack(side=tk.LEFT, expand=True)
        tk.Label(f, text="■", fg=color, bg=self.c["frame_bg"], font=("Inter", 8, "bold")).pack(side=tk.LEFT, padx=(0, 3))
        tk.Label(f, text=text, fg=self.c["text_muted"], bg=self.c["frame_bg"], font=("Inter", 8)).pack(side=tk.LEFT)

    # ------------------------------------------------------------------------
    # SETTINGS MODAL DIALOG — SPACIOUS, ACCESSIBLE ENGINEERING LAYOUT
    # ------------------------------------------------------------------------
    def _open_settings_dialog(self):
        dlg = tk.Toplevel(self)
        dlg.title("Settings")
        dlg.geometry("480x420")
        dlg.minsize(440, 380)
        dlg.resizable(False, False)
        dlg.configure(bg=self.c["bg"])
        dlg.transient(self)
        dlg.grab_set()

        # Center on parent window
        x = self.winfo_x() + (self.winfo_width() // 2) - 240
        y = self.winfo_y() + (self.winfo_height() // 2) - 210
        dlg.geometry(f"+{max(40, x)}+{max(40, y)}")

        # Dialog Header
        header_f = tk.Frame(dlg, bg=self.c["bg"], padx=20, pady=14)
        header_f.pack(fill=tk.X)

        tk.Label(
            header_f,
            text="Settings",
            font=("Inter", 14, "bold"),
            bg=self.c["bg"],
            fg=self.c["accent"],
        ).pack(anchor="w")

        # Bottom Button Bar — Packed FIRST to BOTTOM so it can never be clipped
        btn_bar = tk.Frame(dlg, bg=self.c["bg"], padx=20, pady=16)
        btn_bar.pack(side=tk.BOTTOM, fill=tk.X)

        var_th = tk.StringVar(value=self.current_theme)
        var_cs = tk.StringVar(value=self.corner_style)

        def apply_settings():
            self.current_theme = var_th.get()
            self.corner_style = var_cs.get()
            self._apply_full_theme()
            dlg.destroy()

        btn_apply = PillButton(
            btn_bar,
            text="Apply",
            command=apply_settings,
            width=120,
            height=36,
            bg_color=self.c["accent"],
            hover_color=self.c["accent_hover"],
            text_color="#ffffff",
            parent_bg=self.c["bg"],
            font=("Inter", 10, "bold"),
            is_rounded=(self.corner_style == "rounded"),
            radius=14,
        )
        btn_apply.pack(side=tk.RIGHT, padx=(10, 0))

        btn_cancel = PillButton(
            btn_bar,
            text="Cancel",
            command=dlg.destroy,
            width=100,
            height=36,
            bg_color=self.c["surface_bg"],
            hover_color=self.c["input_bg"],
            text_color=self.c["text"],
            parent_bg=self.c["bg"],
            font=("Inter", 10),
            is_rounded=(self.corner_style == "rounded"),
            border_color=self.c["border"],
            radius=14,
        )
        btn_cancel.pack(side=tk.RIGHT)

        # Content Card (in the middle)
        content = tk.Frame(
            dlg,
            bg=self.c["frame_bg"],
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
            padx=20,
            pady=16,
        )
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 6))

        # SECTION 1: THEME
        tk.Label(
            content,
            text="Theme:",
            font=("Inter", 11, "bold"),
            bg=self.c["frame_bg"],
            fg=self.c["accent"],
        ).pack(anchor="w", pady=(0, 6))

        rb_dark = tk.Radiobutton(
            content,
            text="Dark Mode",
            variable=var_th,
            value="dark",
            font=("Inter", 10),
            bg=self.c["frame_bg"],
            fg=self.c["text"],
            selectcolor=self.c["input_bg"],
            activebackground=self.c["frame_bg"],
            activeforeground=self.c["text"],
        )
        rb_dark.pack(anchor="w", padx=14, pady=4)

        rb_light = tk.Radiobutton(
            content,
            text="Light Mode",
            variable=var_th,
            value="light",
            font=("Inter", 10),
            bg=self.c["frame_bg"],
            fg=self.c["text"],
            selectcolor=self.c["input_bg"],
            activebackground=self.c["frame_bg"],
            activeforeground=self.c["text"],
        )
        rb_light.pack(anchor="w", padx=14, pady=4)

        # Separator line
        sep = tk.Frame(content, bg=self.c["border"], height=1)
        sep.pack(fill=tk.X, pady=12)

        # SECTION 2: CORNERS
        tk.Label(
            content,
            text="Corners:",
            font=("Inter", 11, "bold"),
            bg=self.c["frame_bg"],
            fg=self.c["accent"],
        ).pack(anchor="w", pady=(0, 6))

        rb_round = tk.Radiobutton(
            content,
            text="Rounded Corners",
            variable=var_cs,
            value="rounded",
            font=("Inter", 10),
            bg=self.c["frame_bg"],
            fg=self.c["text"],
            selectcolor=self.c["input_bg"],
            activebackground=self.c["frame_bg"],
            activeforeground=self.c["text"],
        )
        rb_round.pack(anchor="w", padx=14, pady=4)

        rb_sq = tk.Radiobutton(
            content,
            text="Classic Corners",
            variable=var_cs,
            value="square",
            font=("Inter", 10),
            bg=self.c["frame_bg"],
            fg=self.c["text"],
            selectcolor=self.c["input_bg"],
            activebackground=self.c["frame_bg"],
            activeforeground=self.c["text"],
        )
        rb_sq.pack(anchor="w", padx=14, pady=4)

    def _recursive_update_colors(self, widget, bg, fg=None):
        try:
            if isinstance(widget, tk.Frame) and not isinstance(widget, tk.Canvas):
                widget.configure(bg=bg)
            elif isinstance(widget, tk.Label):
                cfg = {"bg": bg}
                if fg:
                    cfg["fg"] = fg
                widget.configure(**cfg)
            elif isinstance(widget, tk.Checkbutton):
                widget.configure(bg=bg, selectcolor=self.c["input_bg"])
                if fg:
                    widget.configure(fg=fg)
        except Exception:
            pass
        for child in widget.winfo_children():
            self._recursive_update_colors(child, bg, fg)

    def _apply_full_theme(self):
        """Dynamically re-apply color palette and styling to all widgets."""
        self._init_theme_styles()
        self.configure(bg=self.c["bg"])

        # Update root header
        self.header.configure(bg=self.c["bg"])
        self.lbl_app_title.configure(bg=self.c["bg"], fg=self.c["accent"])
        self.lbl_version.configure(bg=self.c["bg"], fg=self.c["text_muted"])
        self.btn_settings.update_style(
            bg_color=self.c["surface_bg"],
            hover_color=self.c["input_bg"],
            text_color=self.c["text"],
            parent_bg=self.c["bg"],
            is_rounded=(self.corner_style == "rounded"),
            border_color=self.c["border"],
        )

        # Update container & cards
        self.main_container.configure(bg=self.c["bg"])
        self.param_card.configure(
            bg=self.c["frame_bg"],
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.tab_bar_frame.configure(
            bg=self.c["surface_bg"],
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.tab_content.configure(bg=self.c["frame_bg"])

        for frame in self.tab_frames.values():
            frame.configure(bg=self.c["frame_bg"])
            self._recursive_update_colors(frame, self.c["frame_bg"], self.c["text"])

        # Refresh tab buttons
        self._select_tab(self.active_tab)

        # Update lower preview & specs
        self.lower_inner.configure(bg=self.c["frame_bg"])
        self.canvas_frame.configure(bg=self.c["frame_bg"])
        self.legend_frame.configure(bg=self.c["frame_bg"])
        self.canvas.configure(bg=self.c["canvas_bg"], highlightbackground=self.c["border"])

        self.specs_card.configure(
            bg=self.c["readout_bg"],
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.lbl_specs_title.configure(bg=self.c["readout_bg"], fg=self.c["accent"])
        self.lbl_specs.configure(bg=self.c["readout_bg"], fg=self.c["text"])

        # Update footer
        self.footer.configure(
            bg=self.c["frame_bg"],
            bd=1,
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        self.lbl_dest.configure(bg=self.c["frame_bg"], fg=self.c["text"])
        self.ent_path.configure(
            bg=self.c["input_bg"],
            fg=self.c["input_fg"],
            insertbackground=self.c["text"],
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
            bd=1 if self.corner_style == "square" else 0,
        )
        self.btn_browse.update_style(
            bg_color=self.c["surface_bg"],
            hover_color=self.c["input_bg"],
            text_color=self.c["text"],
            parent_bg=self.c["frame_bg"],
            is_rounded=(self.corner_style == "rounded"),
            border_color=self.c["border"],
        )
        self.format_frame.configure(
            bg=self.c["surface_bg"],
            relief=tk.FLAT if self.corner_style == "rounded" else tk.SOLID,
        )
        for name, btn in [("STEP", self.btn_fmt_step), ("STL", self.btn_fmt_stl), ("Both", self.btn_fmt_both)]:
            is_active = (self.export_format.get() == name)
            btn.update_style(
                bg_color=self.c["accent"] if is_active else self.c["surface_bg"],
                hover_color=self.c["accent_hover"] if is_active else self.c["input_bg"],
                text_color="#ffffff" if is_active else self.c["text"],
                parent_bg=self.c["surface_bg"],
                is_rounded=(self.corner_style == "rounded"),
                border_color=None if is_active else self.c["border"],
            )
        self.btn_export.update_style(
            bg_color=self.c["accent"],
            hover_color=self.c["accent_hover"],
            text_color="#ffffff",
            parent_bg=self.c["frame_bg"],
            is_rounded=(self.corner_style == "rounded"),
        )
        self.lbl_status.configure(bg=self.c["bg"], fg=self.c["text_muted"])

        self._update_legend()
        self._render_preview()

    # ------------------------------------------------------------------------
    # TAB 1: SPUR & HELICAL
    # ------------------------------------------------------------------------
    def _build_tab_spur(self):
        f = self.tab_spur
        self.spur_m = tk.DoubleVar(value=2.0)
        self.spur_z = tk.IntVar(value=24)
        self.spur_pa = tk.DoubleVar(value=20.0)
        self.spur_h = tk.DoubleVar(value=15.0)
        self.spur_beta = tk.DoubleVar(value=0.0)
        self.spur_hb = tk.BooleanVar(value=False)
        self.spur_x = tk.DoubleVar(value=0.0)
        self.spur_bl = tk.DoubleVar(value=0.0)

        # Bore vars
        self.spur_btype = tk.StringVar(value="circular")
        self.spur_bd = tk.DoubleVar(value=8.0)
        self.spur_kw_w = tk.DoubleVar(value=2.0)
        self.spur_kw_d = tk.DoubleVar(value=1.0)

        # Hub vars
        self.spur_hub_type = tk.StringVar(value="none")
        self.spur_hub_r = tk.DoubleVar(value=14.0)
        self.spur_hub_h = tk.DoubleVar(value=10.0)

        geom = ttk.LabelFrame(f, text=" Tooth Geometry ")
        geom.pack(fill=tk.X, pady=(0, 6))
        self._add_row(geom, 0, "Module (m):", self.spur_m, "Teeth (z):", self.spur_z)
        self._add_row(geom, 1, "Pressure Angle (°):", self.spur_pa, "Face Width (mm):", self.spur_h)
        self._add_row(geom, 2, "Helix Angle (β °):", self.spur_beta, "Profile Shift (x):", self.spur_x)
        self._add_row(geom, 3, "Backlash (mm):", self.spur_bl)

        cb_hb = ttk.Checkbutton(geom, text="Herringbone (Double-Helical)", variable=self.spur_hb, command=self._on_params_changed)
        cb_hb.grid(row=3, column=2, columnspan=2, padx=6, pady=4, sticky="w")

        # Side-by-side Center Shaft & Bore + Gear Hub
        self.spur_bore_hub_row = tk.Frame(f, bg=self.c["frame_bg"])
        self.spur_bore_hub_row.pack(fill=tk.X)

        bore = ttk.LabelFrame(self.spur_bore_hub_row, text=" Center Shaft & Bore ")
        bore.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
        self._add_bore_controls(bore, self.spur_btype, self.spur_bd, self.spur_kw_w, self.spur_kw_d)

        hub_lf = ttk.LabelFrame(self.spur_bore_hub_row, text=" Gear Hub ")
        hub_lf.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Label(hub_lf, text="Hub:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        cb_hub = ttk.Combobox(
            hub_lf,
            textvariable=self.spur_hub_type,
            values=["none", "one side", "both sides"],
            state="readonly",
            width=10,
        )
        cb_hub.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        cb_hub.bind("<<ComboboxSelected>>", lambda e: self._on_hub_mode_changed())

        ttk.Label(hub_lf, text="Radius (mm):").grid(row=0, column=2, sticky="w", padx=10, pady=4)
        self.ent_spur_hub_r = ttk.Entry(hub_lf, textvariable=self.spur_hub_r, width=10)
        self.ent_spur_hub_r.grid(row=0, column=3, sticky="w", padx=6, pady=4)

        ttk.Label(hub_lf, text="Height (mm):").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.ent_spur_hub_h = ttk.Entry(hub_lf, textvariable=self.spur_hub_h, width=10)
        self.ent_spur_hub_h.grid(row=1, column=1, sticky="w", padx=6, pady=4)

        self._update_hub_entry_states()

        for v in (
            self.spur_m, self.spur_z, self.spur_pa, self.spur_h, self.spur_beta,
            self.spur_x, self.spur_bl, self.spur_bd, self.spur_kw_w, self.spur_kw_d,
            self.spur_hub_r, self.spur_hub_h,
        ):
            v.trace_add("write", lambda *args: self._on_params_changed())

    # ------------------------------------------------------------------------
    # TAB 2: INTERNAL RING GEAR
    # ------------------------------------------------------------------------
    def _build_tab_internal(self):
        f = self.tab_internal
        self.int_m = tk.DoubleVar(value=2.0)
        self.int_z = tk.IntVar(value=40)
        self.int_pa = tk.DoubleVar(value=20.0)
        self.int_h = tk.DoubleVar(value=15.0)
        self.int_rim = tk.DoubleVar(value=5.0)
        self.int_beta = tk.DoubleVar(value=0.0)
        self.int_bl = tk.DoubleVar(value=0.15)

        geom = ttk.LabelFrame(f, text=" Ring Gear Geometry ")
        geom.pack(fill=tk.X, pady=(0, 6))
        self._add_row(geom, 0, "Module (m):", self.int_m, "Internal Teeth (z):", self.int_z)
        self._add_row(geom, 1, "Pressure Angle (°):", self.int_pa, "Ring Height (mm):", self.int_h)
        self._add_row(geom, 2, "Rim Thickness (mm):", self.int_rim, "Helix Angle (β °):", self.int_beta)
        self._add_row(geom, 3, "Backlash Clearance:", self.int_bl)

        for v in (self.int_m, self.int_z, self.int_pa, self.int_h, self.int_rim, self.int_beta, self.int_bl):
            v.trace_add("write", lambda *args: self._on_params_changed())

    # ------------------------------------------------------------------------
    # TAB 3: LINEAR RACK
    # ------------------------------------------------------------------------
    def _build_tab_rack(self):
        f = self.tab_rack
        self.rack_m = tk.DoubleVar(value=2.0)
        self.rack_z = tk.IntVar(value=20)
        self.rack_pa = tk.DoubleVar(value=20.0)
        self.rack_h = tk.DoubleVar(value=15.0)
        self.rack_base = tk.DoubleVar(value=5.0)
        self.rack_beta = tk.DoubleVar(value=0.0)

        geom = ttk.LabelFrame(f, text=" Rack Parameters ")
        geom.pack(fill=tk.X, pady=(0, 6))
        self._add_row(geom, 0, "Module (m):", self.rack_m, "Number of Teeth:", self.rack_z)
        self._add_row(geom, 1, "Pressure Angle (°):", self.rack_pa, "Rack Face Width (mm):", self.rack_h)
        self._add_row(geom, 2, "Base Thickness (mm):", self.rack_base, "Helix Angle (β °):", self.rack_beta)

        for v in (self.rack_m, self.rack_z, self.rack_pa, self.rack_h, self.rack_base, self.rack_beta):
            v.trace_add("write", lambda *args: self._on_params_changed())

    # ------------------------------------------------------------------------
    # TAB 4: BEVEL GEAR
    # ------------------------------------------------------------------------
    def _build_tab_bevel(self):
        f = self.tab_bevel
        self.bev_m = tk.DoubleVar(value=2.0)
        self.bev_z = tk.IntVar(value=20)
        self.bev_fw = tk.DoubleVar(value=12.0)
        self.bev_pitch_ang = tk.DoubleVar(value=45.0)
        self.bev_pa = tk.DoubleVar(value=20.0)
        self.bev_spiral = tk.DoubleVar(value=0.0)
        self.bev_bd = tk.DoubleVar(value=8.0)

        # Back hub vars
        self.bev_hub_type = tk.StringVar(value="none")
        self.bev_hub_r = tk.DoubleVar(value=12.0)
        self.bev_hub_h = tk.DoubleVar(value=10.0)

        geom = ttk.LabelFrame(f, text=" Conical Gear Parameters ")
        geom.pack(fill=tk.X, pady=(0, 6))
        self._add_row(geom, 0, "Module (m):", self.bev_m, "Number of Teeth:", self.bev_z)
        self._add_row(geom, 1, "Face Width (mm):", self.bev_fw, "Pitch Cone Angle (°):", self.bev_pitch_ang)
        self._add_row(geom, 2, "Pressure Angle (°):", self.bev_pa, "Spiral Angle (°):", self.bev_spiral)
        self._add_row(geom, 3, "Bore Diameter (mm):", self.bev_bd)

        hub_lf = ttk.LabelFrame(f, text=" Gear Hub ")
        hub_lf.pack(fill=tk.X)
        ttk.Label(hub_lf, text="Hub:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        cb_bhub = ttk.Combobox(
            hub_lf,
            textvariable=self.bev_hub_type,
            values=["none", "back hub"],
            state="readonly",
            width=10,
        )
        cb_bhub.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        cb_bhub.bind("<<ComboboxSelected>>", lambda e: self._on_hub_mode_changed())

        ttk.Label(hub_lf, text="Radius (mm):").grid(row=0, column=2, sticky="w", padx=12, pady=4)
        self.ent_bev_hub_r = ttk.Entry(hub_lf, textvariable=self.bev_hub_r, width=10)
        self.ent_bev_hub_r.grid(row=0, column=3, sticky="w", padx=6, pady=4)

        ttk.Label(hub_lf, text="Height (mm):").grid(row=0, column=4, sticky="w", padx=12, pady=4)
        self.ent_bev_hub_h = ttk.Entry(hub_lf, textvariable=self.bev_hub_h, width=10)
        self.ent_bev_hub_h.grid(row=0, column=5, sticky="w", padx=6, pady=4)

        self._update_hub_entry_states()

        for v in (
            self.bev_m, self.bev_z, self.bev_fw, self.bev_pitch_ang,
            self.bev_pa, self.bev_spiral, self.bev_bd, self.bev_hub_r, self.bev_hub_h,
        ):
            v.trace_add("write", lambda *args: self._on_params_changed())

    # ------------------------------------------------------------------------
    # TAB 5: WORM SCREW
    # ------------------------------------------------------------------------
    def _build_tab_worm(self):
        f = self.tab_worm
        self.worm_m = tk.DoubleVar(value=2.0)
        self.worm_threads = tk.IntVar(value=1)
        self.worm_dia = tk.DoubleVar(value=24.0)
        self.worm_len = tk.DoubleVar(value=40.0)
        self.worm_pa = tk.DoubleVar(value=20.0)
        self.worm_bd = tk.DoubleVar(value=8.0)

        geom = ttk.LabelFrame(f, text=" Worm Screw Parameters ")
        geom.pack(fill=tk.X, pady=(0, 6))
        self._add_row(geom, 0, "Axial Module (m):", self.worm_m, "Thread Starts (z1):", self.worm_threads)
        self._add_row(geom, 1, "Pitch Diameter (D mm):", self.worm_dia, "Screw Length (L mm):", self.worm_len)
        self._add_row(geom, 2, "Pressure Angle (°):", self.worm_pa, "Center Bore (mm):", self.worm_bd)

        for v in (self.worm_m, self.worm_threads, self.worm_dia, self.worm_len, self.worm_pa, self.worm_bd):
            v.trace_add("write", lambda *args: self._on_params_changed())

    # ------------------------------------------------------------------------
    # TAB 6: PLANETARY GEAR SET
    # ------------------------------------------------------------------------
    def _build_tab_planetary(self):
        f = self.tab_plan
        self.plan_m = tk.DoubleVar(value=1.5)
        self.plan_sun = tk.IntVar(value=16)
        self.plan_planet = tk.IntVar(value=16)
        self.plan_num = tk.IntVar(value=3)
        self.plan_h = tk.DoubleVar(value=12.0)
        self.plan_beta = tk.DoubleVar(value=0.0)

        geom = ttk.LabelFrame(f, text=" Planetary Set Assembly ")
        geom.pack(fill=tk.X, pady=(0, 6))
        self._add_row(geom, 0, "Module (m):", self.plan_m, "Sun Teeth (Zs):", self.plan_sun)
        self._add_row(geom, 1, "Planet Teeth (Zp):", self.plan_planet, "Planet Count (N):", self.plan_num)
        self._add_row(geom, 2, "Gear Width (H mm):", self.plan_h, "Helix Angle (β °):", self.plan_beta)

        for v in (self.plan_m, self.plan_sun, self.plan_planet, self.plan_num, self.plan_h, self.plan_beta):
            v.trace_add("write", lambda *args: self._on_params_changed())

    # ------------------------------------------------------------------------
    # TAB 7: TIMING PULLEY (GT2, HTD3M, HTD5M)
    # ------------------------------------------------------------------------
    def _build_tab_pulley(self):
        f = self.tab_pulley
        self.pul_type = tk.StringVar(value="GT2")
        self.pul_z = tk.IntVar(value=20)
        self.pul_width = tk.DoubleVar(value=6.0)

        # Bore vars (default circular, same options and behavior as gears)
        self.pul_btype = tk.StringVar(value="circular")
        self.pul_bd = tk.DoubleVar(value=5.0)
        self.pul_kw_w = tk.DoubleVar(value=2.0)
        self.pul_kw_d = tk.DoubleVar(value=1.0)

        # Hub vars (same options and behavior as gears)
        self.pul_hub_type = tk.StringVar(value="none")
        self.pul_hub_r = tk.DoubleVar(value=8.0)
        self.pul_hub_h = tk.DoubleVar(value=6.0)

        geom = ttk.LabelFrame(f, text=" Timing Pulley Parameters ")
        geom.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(geom, text="Pulley Type:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        cb_ptype = ttk.Combobox(
            geom,
            textvariable=self.pul_type,
            values=["GT2", "HTD3M", "HTD5M"],
            state="readonly",
            width=10,
        )
        cb_ptype.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        cb_ptype.bind("<<ComboboxSelected>>", lambda e: self._on_pulley_type_changed())

        ttk.Label(geom, text="Teeth (z):").grid(row=0, column=2, sticky="w", padx=12, pady=4)
        ttk.Entry(geom, textvariable=self.pul_z, width=12).grid(row=0, column=3, sticky="w", padx=6, pady=4)

        ttk.Label(geom, text="Belt Width (mm):").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        ttk.Entry(geom, textvariable=self.pul_width, width=12).grid(row=1, column=1, sticky="w", padx=6, pady=4)

        # Side-by-side Center Shaft & Bore + Pulley Hub
        self.pul_bore_hub_row = tk.Frame(f, bg=self.c["frame_bg"])
        self.pul_bore_hub_row.pack(fill=tk.X)

        bore = ttk.LabelFrame(self.pul_bore_hub_row, text=" Center Shaft & Bore ")
        bore.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        ttk.Label(bore, text="Bore Type:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        cb_pb = ttk.Combobox(
            bore,
            textvariable=self.pul_btype,
            values=["none", "circular", "keyway", "square", "hex"],
            state="readonly",
            width=10,
        )
        cb_pb.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        cb_pb.bind("<<ComboboxSelected>>", lambda e: self._on_bore_type_changed())

        ttk.Label(bore, text="Bore Diameter (mm):").grid(row=0, column=2, sticky="w", padx=12, pady=4)
        self.ent_pul_bd = ttk.Entry(bore, textvariable=self.pul_bd, width=12)
        self.ent_pul_bd.grid(row=0, column=3, sticky="w", padx=6, pady=4)

        ttk.Label(bore, text="Keyway Width (mm):").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.ent_pul_kw_w = ttk.Entry(bore, textvariable=self.pul_kw_w, width=12)
        self.ent_pul_kw_w.grid(row=1, column=1, sticky="w", padx=6, pady=4)

        ttk.Label(bore, text="Keyway Depth (mm):").grid(row=1, column=2, sticky="w", padx=12, pady=4)
        self.ent_pul_kw_d = ttk.Entry(bore, textvariable=self.pul_kw_d, width=12)
        self.ent_pul_kw_d.grid(row=1, column=3, sticky="w", padx=6, pady=4)

        hub_lf = ttk.LabelFrame(self.pul_bore_hub_row, text=" Pulley Hub ")
        hub_lf.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Label(hub_lf, text="Hub:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        cb_phub = ttk.Combobox(
            hub_lf,
            textvariable=self.pul_hub_type,
            values=["none", "one side", "both sides"],
            state="readonly",
            width=10,
        )
        cb_phub.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        cb_phub.bind("<<ComboboxSelected>>", lambda e: self._on_hub_mode_changed())

        ttk.Label(hub_lf, text="Radius (mm):").grid(row=0, column=2, sticky="w", padx=10, pady=4)
        self.ent_pul_hub_r = ttk.Entry(hub_lf, textvariable=self.pul_hub_r, width=10)
        self.ent_pul_hub_r.grid(row=0, column=3, sticky="w", padx=6, pady=4)

        ttk.Label(hub_lf, text="Height (mm):").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.ent_pul_hub_h = ttk.Entry(hub_lf, textvariable=self.pul_hub_h, width=10)
        self.ent_pul_hub_h.grid(row=1, column=1, sticky="w", padx=6, pady=4)

        self._update_bore_entry_states()
        self._update_hub_entry_states()

        for v in (self.pul_z, self.pul_width, self.pul_bd, self.pul_kw_w, self.pul_kw_d, self.pul_hub_r, self.pul_hub_h):
            v.trace_add("write", lambda *args: self._on_params_changed())

    def _on_pulley_type_changed(self):
        ptype = self.pul_type.get()
        if ptype in TIMING_PULLEY_SPECS:
            self.pul_width.set(TIMING_PULLEY_SPECS[ptype]["default_belt_width"])
        self._on_params_changed()

    # ------------------------------------------------------------------------
    # FORM ROW & BORE BUILDERS
    # ------------------------------------------------------------------------
    def _add_row(self, parent, row_idx, l1, v1, l2=None, v2=None):
        ttk.Label(parent, text=l1).grid(row=row_idx, column=0, sticky="w", padx=6, pady=4)
        e1 = ttk.Entry(parent, textvariable=v1, width=12)
        e1.grid(row=row_idx, column=1, sticky="w", padx=6, pady=4)

        if l2 and v2:
            ttk.Label(parent, text=l2).grid(row=row_idx, column=2, sticky="w", padx=12, pady=4)
            e2 = ttk.Entry(parent, textvariable=v2, width=12)
            e2.grid(row=row_idx, column=3, sticky="w", padx=6, pady=4)

    def _add_bore_controls(self, parent, btype_var, bd_var, kw_w_var, kw_d_var):
        ttk.Label(parent, text="Bore Type:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        cb = ttk.Combobox(parent, textvariable=btype_var, values=["none", "circular", "keyway", "square", "hex"], state="readonly", width=10)
        cb.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self._on_bore_type_changed())

        ttk.Label(parent, text="Bore Diameter (mm):").grid(row=0, column=2, sticky="w", padx=12, pady=4)
        self.ent_spur_bd = ttk.Entry(parent, textvariable=bd_var, width=12)
        self.ent_spur_bd.grid(row=0, column=3, sticky="w", padx=6, pady=4)

        ttk.Label(parent, text="Keyway Width (mm):").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.ent_spur_kw_w = ttk.Entry(parent, textvariable=kw_w_var, width=12)
        self.ent_spur_kw_w.grid(row=1, column=1, sticky="w", padx=6, pady=4)

        ttk.Label(parent, text="Keyway Depth (mm):").grid(row=1, column=2, sticky="w", padx=12, pady=4)
        self.ent_spur_kw_d = ttk.Entry(parent, textvariable=kw_d_var, width=12)
        self.ent_spur_kw_d.grid(row=1, column=3, sticky="w", padx=6, pady=4)

        self._update_bore_entry_states()

    def _on_bore_type_changed(self):
        self._update_bore_entry_states()
        self._on_params_changed()

    def _update_bore_entry_states(self):
        if hasattr(self, "ent_spur_bd"):
            btype = self.spur_btype.get()
            self.ent_spur_bd.config(state="normal" if btype != "none" else "disabled")
            kw_state = "normal" if btype == "keyway" else "disabled"
            self.ent_spur_kw_w.config(state=kw_state)
            self.ent_spur_kw_d.config(state=kw_state)
        if hasattr(self, "ent_pul_bd"):
            pbtype = self.pul_btype.get()
            self.ent_pul_bd.config(state="normal" if pbtype != "none" else "disabled")
            pkw_state = "normal" if pbtype == "keyway" else "disabled"
            self.ent_pul_kw_w.config(state=pkw_state)
            self.ent_pul_kw_d.config(state=pkw_state)

    def _on_hub_mode_changed(self):
        self._update_hub_entry_states()
        self._on_params_changed()

    def _update_hub_entry_states(self):
        if hasattr(self, "ent_spur_hub_r") and hasattr(self, "ent_spur_hub_h"):
            state = "normal" if self.spur_hub_type.get() != "none" else "disabled"
            self.ent_spur_hub_r.config(state=state)
            self.ent_spur_hub_h.config(state=state)
        if hasattr(self, "ent_bev_hub_r") and hasattr(self, "ent_bev_hub_h"):
            state = "normal" if self.bev_hub_type.get() != "none" else "disabled"
            self.ent_bev_hub_r.config(state=state)
            self.ent_bev_hub_h.config(state=state)
        if hasattr(self, "ent_pul_hub_r") and hasattr(self, "ent_pul_hub_h"):
            state = "normal" if self.pul_hub_type.get() != "none" else "disabled"
            self.ent_pul_hub_r.config(state=state)
            self.ent_pul_hub_h.config(state=state)

    # ------------------------------------------------------------------------
    # REAL-TIME 2D PROFILE PREVIEW & HIGH-VISIBILITY ENGINEERING SPECS
    # ------------------------------------------------------------------------
    def _on_params_changed(self):
        try:
            self._render_preview()
        except Exception:
            pass

    def _render_preview(self):
        c = self.canvas
        c.delete("all")
        w = c.winfo_width() or 280
        h = c.winfo_height() or 280
        cx, cy = w / 2.0, h / 2.0

        if self.active_tab in ("spur", "internal", "bevel"):
            m = self.spur_m.get() if self.active_tab == "spur" else (
                self.int_m.get() if self.active_tab == "internal" else self.bev_m.get()
            )
            z = self.spur_z.get() if self.active_tab == "spur" else (
                self.int_z.get() if self.active_tab == "internal" else self.bev_z.get()
            )
            pa = self.spur_pa.get() if self.active_tab == "spur" else (
                self.int_pa.get() if self.active_tab == "internal" else self.bev_pa.get()
            )
            beta = self.spur_beta.get() if self.active_tab == "spur" else (
                self.int_beta.get() if self.active_tab == "internal" else 0.0
            )

            # Hub parameters (for spur and bevel)
            hub_mode = "none"
            hub_r = 0.0
            hub_h = 0.0
            if self.active_tab == "spur":
                hub_mode = self.spur_hub_type.get()
                if hub_mode != "none":
                    hub_r = self.spur_hub_r.get()
                    hub_h = self.spur_hub_h.get()
            elif self.active_tab == "bevel":
                hub_mode = self.bev_hub_type.get()
                if hub_mode != "none":
                    hub_r = self.bev_hub_r.get()
                    hub_h = self.bev_hub_h.get()

            # Transverse values
            mt, alpha_t = to_transverse_parameters(m, pa, beta)
            d = calc_pitch_diameter(mt, z)
            ra = (d / 2.0) + mt * 1.0
            rf = (d / 2.0) - mt * 1.25
            db = d * math.cos(math.radians(alpha_t))
            twist = calc_helical_twist_deg(d / 2.0, self.spur_h.get() if self.active_tab == "spur" else self.int_h.get(), beta)

            # Scale to fit canvas
            max_r = ra * 1.15 if self.active_tab != "internal" else (ra + self.int_rim.get() * 2) * 1.15
            if hub_mode != "none" and hub_r > 0:
                max_r = max(max_r, hub_r * 1.15)
            if max_r <= 0:
                return
            scale = (min(w, h) / 2.0 - 15) / max_r

            def draw_circ(r, col, dash=None, width=1):
                px = r * scale
                c.create_oval(cx - px, cy - px, cx + px, cy + px, outline=col, dash=dash, width=width)

            # Background circle guides
            draw_circ(ra, self.c["border"])
            draw_circ(d / 2.0, self.c["pitch_circle"], dash=(4, 4))
            draw_circ(db / 2.0, self.c["base_circle"], dash=(2, 4))
            draw_circ(rf, self.c["border"])

            if self.active_tab != "internal":
                # Draw gear teeth star outline
                step_ang = 2.0 * math.pi / z
                pts = []
                for i in range(z):
                    a0 = i * step_ang
                    a1 = a0 + step_ang * 0.25
                    a2 = a0 + step_ang * 0.5
                    a3 = a0 + step_ang * 0.75

                    pts.extend([cx + rf * scale * math.cos(a0), cy + rf * scale * math.sin(a0)])
                    pts.extend([cx + ra * scale * math.cos(a1), cy + ra * scale * math.sin(a1)])
                    pts.extend([cx + ra * scale * math.cos(a2), cy + ra * scale * math.sin(a2)])
                    pts.extend([cx + rf * scale * math.cos(a3), cy + rf * scale * math.sin(a3)])

                if len(pts) >= 6:
                    c.create_polygon(pts, fill=self.c["surface_bg"], outline=self.c["success"], width=1.5)

                # Gear hub circle (rendered concentrically over gear face, behind center bore)
                if hub_mode != "none" and hub_r > 0:
                    hr_px = hub_r * scale
                    c.create_oval(
                        cx - hr_px, cy - hr_px, cx + hr_px, cy + hr_px,
                        fill=self.c["input_bg"],
                        outline=self.c["hub_circle"],
                        width=2,
                    )

                # Center bore (circular, keyway, square, or hex)
                btype = self.spur_btype.get() if self.active_tab == "spur" else "circular"
                bd = (self.spur_bd.get() if self.active_tab == "spur" else self.bev_bd.get()) if btype != "none" else 0.0
                if btype != "none" and bd > 0:
                    b_r = bd / 2.0
                    b_px = b_r * scale
                    if btype == "keyway" and self.active_tab == "spur":
                        kw_w = self.spur_kw_w.get()
                        kw_d = self.spur_kw_d.get()
                        if 0 < kw_w < bd and kw_d > 0:
                            half_w = kw_w / 2.0
                            y_int = math.sqrt(max(0.0, b_r * b_r - half_w * half_w))
                            ang_r = math.atan2(y_int, half_w)
                            ang_l = math.pi - ang_r
                            kw_pts = [
                                cx + half_w * scale, cy - (b_r + kw_d) * scale,
                                cx - half_w * scale, cy - (b_r + kw_d) * scale,
                            ]
                            arc_steps = 40
                            end_ang = 2.0 * math.pi + ang_r
                            for k in range(arc_steps + 1):
                                a = ang_l + (end_ang - ang_l) * (k / arc_steps)
                                kw_pts.extend([cx + b_px * math.cos(a), cy - b_px * math.sin(a)])
                            c.create_polygon(kw_pts, fill=self.c["canvas_bg"], outline=self.c["accent"], width=1.5)
                        else:
                            c.create_oval(cx - b_px, cy - b_px, cx + b_px, cy + b_px, fill=self.c["canvas_bg"], outline=self.c["accent"], width=1.5)
                    elif btype == "square":
                        c.create_rectangle(cx - b_px, cy - b_px, cx + b_px, cy + b_px, fill=self.c["canvas_bg"], outline=self.c["accent"], width=1.5)
                    elif btype == "hex":
                        hex_pts = []
                        for k in range(6):
                            a = k * math.pi / 3.0
                            hex_pts.extend([cx + b_px * math.cos(a), cy - b_px * math.sin(a)])
                        c.create_polygon(hex_pts, fill=self.c["canvas_bg"], outline=self.c["accent"], width=1.5)
                    else:
                        c.create_oval(cx - b_px, cy - b_px, cx + b_px, cy + b_px, fill=self.c["canvas_bg"], outline=self.c["accent"], width=1.5)
            else:
                # Internal ring
                r_rim = (d / 2.0 + mt * 1.25 + self.int_rim.get()) * scale
                c.create_oval(cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim, fill=self.c["surface_bg"], outline=self.c["accent"], width=2)
                draw_circ(d / 2.0, self.c["pitch_circle"], dash=(4, 4))
                draw_circ(ra, self.c["success"])

            # Formatted Specifications in LARGER, highly visible font
            specs_lines = [
                f"Pitch Diameter (d):        {d:8.2f} mm",
                f"Outer / Tip Diameter (da): {ra * 2:8.2f} mm",
                f"Root Diameter (df):        {rf * 2:8.2f} mm",
                f"Base Circle Diameter (db): {db:8.2f} mm",
                f"Tooth Height (h):          {ra - rf:8.2f} mm",
                f"Normal Module (mn):        {m:8.2f} mm",
                f"Transverse Module (mt):    {mt:8.2f} mm",
                f"Number of Teeth (z):       {z:8d}",
                f"Pressure Angle:            {pa:8.2f}°",
                f"Helix Angle (β):           {beta:8.2f}°",
                f"Total Twist Angle (θ):     {twist:8.2f}°",
            ]
            if self.active_tab == "spur" and self.spur_btype.get() == "keyway":
                kw_w = self.spur_kw_w.get()
                kw_d = self.spur_kw_d.get()
                bd_val = self.spur_bd.get()
                specs_lines.append(f"Keyway (W x D):        {kw_w:5.2f} x {kw_d:.2f} mm")
                if kw_w >= bd_val or kw_w <= 0 or kw_d <= 0:
                    specs_lines.append("[!] Invalid keyway dimensions")
            if hub_mode != "none":
                base_w = self.spur_h.get() if self.active_tab == "spur" else calc_bevel_parameters(m, z, self.bev_fw.get(), self.bev_pitch_ang.get())["z_height"]
                total_w = base_w + (2.0 * hub_h if hub_mode == "both sides" else hub_h)
                specs_lines.append(f"Hub ({hub_mode}):      R={hub_r:.2f} / H={hub_h:.2f} mm")
                specs_lines.append(f"Total Axial Width:         {total_w:8.2f} mm")
                btype = self.spur_btype.get() if self.active_tab == "spur" else "circular"
                bd = (self.spur_bd.get() if self.active_tab == "spur" else self.bev_bd.get()) if btype != "none" else 0.0
                if btype != "none" and hub_r <= (bd / 2.0):
                    specs_lines.append("[!] Hub radius must exceed bore radius")
                elif self.active_tab == "spur" and btype == "keyway" and hub_r <= (bd / 2.0 + self.spur_kw_d.get()):
                    specs_lines.append("[!] Keyway cuts through hub wall")
                elif hub_r > rf:
                    specs_lines.append("[!] Hub radius exceeds root radius")

            self.lbl_specs.config(text="\n".join(specs_lines))

        elif self.active_tab == "rack":
            m = self.rack_m.get()
            z = min(12, self.rack_z.get())
            pitch = math.pi * m
            scale = (w - 30) / (z * pitch)
            y_base = cy + 15

            rack_pts = [0, y_base + self.rack_base.get() * scale]
            for i in range(z):
                x0 = 15 + i * pitch * scale
                x1 = x0 + pitch * 0.25 * scale
                x2 = x0 + pitch * 0.5 * scale
                x3 = x0 + pitch * 0.75 * scale
                rack_pts.extend([x0, y_base + 1.25 * m * scale])
                rack_pts.extend([x1, y_base - 1.0 * m * scale])
                rack_pts.extend([x2, y_base - 1.0 * m * scale])
                rack_pts.extend([x3, y_base + 1.25 * m * scale])

            rack_pts.extend([w - 15, y_base + self.rack_base.get() * scale])
            c.create_polygon(rack_pts, fill=self.c["surface_bg"], outline=self.c["success"], width=2)

            total_len = self.rack_z.get() * pitch
            specs_text = (
                f"Circular Pitch (p):        {pitch:8.2f} mm\n"
                f"Tooth Whole Depth:         {2.25 * m:8.2f} mm\n"
                f"Total Length (L):          {total_len:8.2f} mm\n"
                f"Number of Teeth:           {self.rack_z.get():8d}\n"
                f"Face Width (Height):       {self.rack_h.get():8.2f} mm\n"
                f"Base Thickness:            {self.rack_base.get():8.2f} mm\n"
                f"Helix Angle (β):           {self.rack_beta.get():8.2f}°"
            )
            self.lbl_specs.config(text=specs_text)

        elif self.active_tab == "worm":
            m = self.worm_m.get()
            D = self.worm_dia.get()
            L = self.worm_len.get()
            z1 = self.worm_threads.get()
            lead = math.pi * m * z1
            lead_ang = math.degrees(math.atan(lead / (math.pi * D)))

            scale = min((w - 40) / D, (h - 40) / L)
            c.create_rectangle(cx - (D / 2.0) * scale, cy - (L / 2.0) * scale, cx + (D / 2.0) * scale, cy + (L / 2.0) * scale, fill=self.c["surface_bg"], outline=self.c["accent"], width=2)

            bd = self.worm_bd.get()
            c.create_rectangle(cx - (bd / 2.0) * scale, cy - (L / 2.0) * scale, cx + (bd / 2.0) * scale, cy + (L / 2.0) * scale, fill=self.c["canvas_bg"], outline=self.c["border"])

            specs_text = (
                f"Axial Module (m):          {m:8.2f} mm\n"
                f"Thread Starts (z1):        {z1:8d}\n"
                f"Pitch Diameter (D):        {D:8.2f} mm\n"
                f"Screw Length (L):          {L:8.2f} mm\n"
                f"Thread Lead (pz):          {lead:8.2f} mm\n"
                f"Lead Angle (γ):            {lead_ang:8.2f}°\n"
                f"Normal Pressure Angle:     {self.worm_pa.get():8.2f}°\n"
                f"Bore Diameter:             {bd:8.2f} mm"
            )
            self.lbl_specs.config(text=specs_text)

        elif self.active_tab == "planetary":
            m = self.plan_m.get()
            zs = self.plan_sun.get()
            zp = self.plan_planet.get()
            num_p = self.plan_num.get()

            zr, a = calculate_planetary_teeth(zs, zp)
            d_sun = m * zs
            d_planet = m * zp
            d_ring = m * zr

            scale = (min(w, h) / 2.0 - 15) / (d_ring / 2.0 * 1.2)
            c.create_oval(cx - (d_ring / 2.0) * scale, cy - (d_ring / 2.0) * scale, cx + (d_ring / 2.0) * scale, cy + (d_ring / 2.0) * scale, outline=self.c["accent"], width=2)
            c.create_oval(cx - (d_sun / 2.0) * scale, cy - (d_sun / 2.0) * scale, cx + (d_sun / 2.0) * scale, cy + (d_sun / 2.0) * scale, fill=self.c["surface_bg"], outline=self.c["pitch_circle"], width=1.5)

            pos = calculate_planet_positions(num_p, a)
            for px, py in pos:
                x_p = cx + px * scale
                y_p = cy + py * scale
                r_p = (d_planet / 2.0) * scale
                c.create_oval(x_p - r_p, y_p - r_p, x_p + r_p, y_p + r_p, fill=self.c["surface_bg"], outline=self.c["success"], width=1.5)

            ratio = 1.0 + (zr / zs)
            specs_text = (
                f"Sun Gear Teeth (Zs):       {zs:8d} (d={d_sun:.1f}mm)\n"
                f"Planet Teeth (Zp):         {zp:8d} (d={d_planet:.1f}mm)\n"
                f"Ring Teeth (Zr):           {zr:8d} (d={d_ring:.1f}mm)\n"
                f"Center Distance (a):       {a:8.2f} mm\n"
                f"Planet Count (N):          {num_p:8d}\n"
                f"Module (m):                {m:8.2f} mm\n"
                f"Gear Ratio (Carrier Out):  {ratio:8.2f} : 1\n"
                f"Assembly Condition:        {'OK' if (zs + zr) % num_p == 0 else 'WARNING: Teeth not divisible by N'}"
            )
            self.lbl_specs.config(text=specs_text)

        elif self.active_tab == "pulley":
            ptype = self.pul_type.get()
            z = self.pul_z.get()
            belt_w = self.pul_width.get()
            params = calc_timing_pulley_parameters(ptype, z, belt_w)

            r_flange = params["flange_radius"]
            r_od = params["outer_radius"]
            r_root = params["root_radius"]
            flange_t = params["flange_thickness"]
            pul_w = params["total_pulley_width"]

            hub_mode = self.pul_hub_type.get()
            hub_r = self.pul_hub_r.get() if hub_mode != "none" else 0.0
            hub_h = self.pul_hub_h.get() if hub_mode != "none" else 0.0

            btype = self.pul_btype.get()
            bd = self.pul_bd.get() if btype != "none" else 0.0
            kw_w = self.pul_kw_w.get() if btype == "keyway" else 0.0
            kw_d = self.pul_kw_d.get() if btype == "keyway" else 0.0

            total_axial = pul_w + (2.0 * hub_h if hub_mode == "both sides" else hub_h)
            max_r = max(r_flange, hub_r)
            scale = min((w - 50) / max(total_axial, 1.0), (h - 50) / max(2.0 * max_r, 1.0))

            z_left = -hub_h if hub_mode == "both sides" else 0.0
            x_center_offset = cx - (z_left + total_axial / 2.0) * scale

            def zx(z_val):
                return x_center_offset + z_val * scale

            # Optional hub(s)
            if hub_mode != "none" and hub_r > 0 and hub_h > 0:
                c.create_rectangle(
                    zx(pul_w), cy - hub_r * scale, zx(pul_w + hub_h), cy + hub_r * scale,
                    fill=self.c["input_bg"], outline=self.c["hub_circle"], width=2,
                )
                if hub_mode == "both sides":
                    c.create_rectangle(
                        zx(-hub_h), cy - hub_r * scale, zx(0.0), cy + hub_r * scale,
                        fill=self.c["input_bg"], outline=self.c["hub_circle"], width=2,
                    )

            # Bottom & top retaining flanges
            c.create_rectangle(
                zx(0.0), cy - r_flange * scale, zx(flange_t), cy + r_flange * scale,
                fill=self.c["surface_bg"], outline=self.c["accent"], width=1.5,
            )
            c.create_rectangle(
                zx(flange_t + belt_w), cy - r_flange * scale, zx(pul_w), cy + r_flange * scale,
                fill=self.c["surface_bg"], outline=self.c["accent"], width=1.5,
            )

            # Toothed belt section (OD body + root dashed guide)
            c.create_rectangle(
                zx(flange_t), cy - r_od * scale, zx(flange_t + belt_w), cy + r_od * scale,
                fill=self.c["surface_bg"], outline=self.c["success"], width=1.5,
            )
            c.create_line(
                zx(flange_t), cy - r_root * scale, zx(flange_t + belt_w), cy - r_root * scale,
                fill=self.c["base_circle"], dash=(3, 3), width=1,
            )
            c.create_line(
                zx(flange_t), cy + r_root * scale, zx(flange_t + belt_w), cy + r_root * scale,
                fill=self.c["base_circle"], dash=(3, 3), width=1,
            )
            # Pitch diameter dashed guide
            r_p = params["pitch_radius"]
            c.create_line(
                zx(flange_t), cy - r_p * scale, zx(flange_t + belt_w), cy - r_p * scale,
                fill=self.c["pitch_circle"], dash=(4, 4), width=1,
            )
            c.create_line(
                zx(flange_t), cy + r_p * scale, zx(flange_t + belt_w), cy + r_p * scale,
                fill=self.c["pitch_circle"], dash=(4, 4), width=1,
            )

            # Center bore channel (cross-section view)
            if btype != "none" and bd > 0:
                b_r = bd / 2.0
                c.create_rectangle(
                    zx(z_left), cy - b_r * scale, zx(z_left + total_axial), cy + b_r * scale,
                    fill=self.c["canvas_bg"], outline=self.c["accent"], width=1.5,
                )
                if btype == "keyway" and kw_d > 0:
                    c.create_rectangle(
                        zx(z_left), cy - (b_r + kw_d) * scale, zx(z_left + total_axial), cy - b_r * scale,
                        fill=self.c["canvas_bg"], outline=self.c["accent"], width=1, dash=(2, 2),
                    )

            # Subtle centerline
            c.create_line(
                zx(z_left) - 10, cy, zx(z_left + total_axial) + 10, cy,
                fill=self.c["text_muted"], dash=(6, 4), width=1,
            )

            specs_lines = [
                f"Pulley Profile:            {TIMING_PULLEY_SPECS[ptype]['name']:>11s}",
                f"Tooth Pitch (p):           {params['pitch']:8.2f} mm",
                f"Number of Teeth (z):       {z:8d}",
                f"Pitch Diameter (PD):       {params['pitch_diameter']:8.3f} mm",
                f"Outer Diameter (OD):       {params['outer_diameter']:8.3f} mm",
                f"Root Diameter (RD):        {params['root_diameter']:8.3f} mm",
                f"Flange Diameter:           {params['flange_diameter']:8.3f} mm",
                f"Belt Width (W):            {belt_w:8.2f} mm",
                f"Pulley Body Width:         {pul_w:8.2f} mm",
                f"Bore ({btype}):            {bd:8.2f} mm" if btype != "none" else "Bore:                          none",
            ]
            if btype == "keyway":
                specs_lines.append(f"Keyway (W x D):        {kw_w:5.2f} x {kw_d:.2f} mm")
                if kw_w >= bd or kw_w <= 0 or kw_d <= 0:
                    specs_lines.append("[!] Invalid keyway dimensions")
            if hub_mode != "none":
                specs_lines.append(f"Hub ({hub_mode}):      R={hub_r:.2f} / H={hub_h:.2f} mm")
                specs_lines.append(f"Total Axial Width:         {total_axial:8.2f} mm")
                if btype != "none" and hub_r <= (bd / 2.0):
                    specs_lines.append("[!] Hub radius must exceed bore radius")
                elif btype == "keyway" and hub_r <= (bd / 2.0 + kw_d):
                    specs_lines.append("[!] Keyway cuts through hub wall")
            if btype != "none" and (bd / 2.0) >= r_root:
                specs_lines.append("[!] Bore radius exceeds root radius")

            self.lbl_specs.config(text="\n".join(specs_lines))

    # ------------------------------------------------------------------------
    # FILE EXPORT ACTIONS
    # ------------------------------------------------------------------------
    def _set_export_format(self, fmt):
        self.export_format.set(fmt)
        curr = self.var_outpath.get().strip()
        if curr:
            base, ext = os.path.splitext(curr)
            if fmt == "STL":
                if ext.lower() in (".step", ".stp", ""):
                    self.var_outpath.set(base + ".stl")
            elif fmt in ("STEP", "Both"):
                if ext.lower() in (".stl", ""):
                    self.var_outpath.set(base + ".step")

        for name, btn in [("STEP", self.btn_fmt_step), ("STL", self.btn_fmt_stl), ("Both", self.btn_fmt_both)]:
            is_active = (name == fmt)
            btn.update_style(
                bg_color=self.c["accent"] if is_active else self.c["surface_bg"],
                hover_color=self.c["accent_hover"] if is_active else self.c["input_bg"],
                text_color="#ffffff" if is_active else self.c["text"],
                parent_bg=self.c["surface_bg"],
                is_rounded=(self.corner_style == "rounded"),
                border_color=None if is_active else self.c["border"],
            )

        self._update_export_button_text()

    def _update_export_button_text(self):
        fmt = self.export_format.get()
        if fmt == "STL":
            self.btn_export.set_text("⚡ Generate & Export STL")
        elif fmt == "Both":
            self.btn_export.set_text("⚡ Generate STEP + STL")
        else:
            self.btn_export.set_text("⚡ Generate & Export STEP")

    def _browse_file(self):
        fmt = self.export_format.get()
        if fmt == "STL":
            filetypes = [("STL Mesh Files", "*.stl"), ("STEP CAD Files", "*.step *.stp"), ("All Files", "*.*")]
            def_ext = ".stl"
        else:
            filetypes = [("STEP CAD Files", "*.step *.stp"), ("STL Mesh Files", "*.stl"), ("All Files", "*.*")]
            def_ext = ".step"

        f = filedialog.asksaveasfilename(
            title="Save CAD / Mesh Model As",
            defaultextension=def_ext,
            filetypes=filetypes,
            initialfile=os.path.basename(self.var_outpath.get()),
        )
        if f:
            self.var_outpath.set(os.path.abspath(f))
            ext = os.path.splitext(f)[1].lower()
            if ext == ".stl":
                self._set_export_format("STL")
            elif ext in (".step", ".stp"):
                self._set_export_format("STEP")

    def _on_generate_clicked(self):
        out_path = self.var_outpath.get().strip()
        if not out_path:
            messagebox.showerror("Export Error", "Please provide a valid export destination file path.")
            return

        fmt = self.export_format.get()
        ext = os.path.splitext(out_path)[1].lower()
        if fmt == "STEP" and ext == ".stl":
            fmt = "STL"
            self._set_export_format("STL")
        elif fmt == "STL" and ext in (".step", ".stp"):
            fmt = "STEP"
            self._set_export_format("STEP")

        self.btn_export.set_disabled(True)
        self.btn_export.set_text("⏳ Generating Model...")
        self.lbl_status.config(text=f"Generating OpenCASCADE model & exporting ({fmt})...")

        def worker():
            try:
                solid = None
                if self.active_tab == "spur":
                    s_hub_type = self.spur_hub_type.get()
                    s_btype = self.spur_btype.get()
                    solid = generate_gear(
                        module=self.spur_m.get(),
                        num_teeth=self.spur_z.get(),
                        pressure_angle=self.spur_pa.get(),
                        height=self.spur_h.get(),
                        helix_angle=self.spur_beta.get(),
                        herringbone=self.spur_hb.get(),
                        profile_shift=self.spur_x.get(),
                        backlash=self.spur_bl.get(),
                        bore_type=s_btype,
                        bore_diameter=self.spur_bd.get() if s_btype != "none" else 0.0,
                        keyway_width=self.spur_kw_w.get() if s_btype == "keyway" else 0.0,
                        keyway_depth=self.spur_kw_d.get() if s_btype == "keyway" else 0.0,
                        hub_type=s_hub_type,
                        hub_radius=self.spur_hub_r.get() if s_hub_type != "none" else 0.0,
                        hub_height=self.spur_hub_h.get() if s_hub_type != "none" else 0.0,
                    )
                elif self.active_tab == "internal":
                    solid = generate_internal_gear(
                        module=self.int_m.get(),
                        num_teeth=self.int_z.get(),
                        pressure_angle=self.int_pa.get(),
                        height=self.int_h.get(),
                        rim_thickness=self.int_rim.get(),
                        helix_angle=self.int_beta.get(),
                        backlash=self.int_bl.get(),
                    )
                elif self.active_tab == "rack":
                    solid = generate_rack_gear(
                        module=self.rack_m.get(),
                        num_teeth=self.rack_z.get(),
                        pressure_angle=self.rack_pa.get(),
                        height=self.rack_h.get(),
                        base_thickness=self.rack_base.get(),
                        helix_angle=self.rack_beta.get(),
                    )
                elif self.active_tab == "bevel":
                    b_hub_type = self.bev_hub_type.get()
                    solid = generate_bevel_gear(
                        module=self.bev_m.get(),
                        num_teeth=self.bev_z.get(),
                        face_width=self.bev_fw.get(),
                        pitch_angle_deg=self.bev_pitch_ang.get(),
                        pressure_angle=self.bev_pa.get(),
                        spiral_angle=self.bev_spiral.get(),
                        bore_diameter=self.bev_bd.get(),
                        hub_type=b_hub_type,
                        hub_radius=self.bev_hub_r.get() if b_hub_type != "none" else 0.0,
                        hub_height=self.bev_hub_h.get() if b_hub_type != "none" else 0.0,
                    )
                elif self.active_tab == "worm":
                    solid = generate_worm_screw(
                        module=self.worm_m.get(),
                        num_threads=self.worm_threads.get(),
                        worm_diameter=self.worm_dia.get(),
                        length=self.worm_len.get(),
                        pressure_angle=self.worm_pa.get(),
                        bore_diameter=self.worm_bd.get(),
                    )
                elif self.active_tab == "planetary":
                    solid = generate_planetary_system(
                        module=self.plan_m.get(),
                        sun_teeth=self.plan_sun.get(),
                        planet_teeth=self.plan_planet.get(),
                        num_planets=self.plan_num.get(),
                        height=self.plan_h.get(),
                        helix_angle=self.plan_beta.get(),
                    )
                elif self.active_tab == "pulley":
                    p_hub_type = self.pul_hub_type.get()
                    p_btype = self.pul_btype.get()
                    solid = generate_timing_pulley(
                        pulley_type=self.pul_type.get(),
                        num_teeth=self.pul_z.get(),
                        belt_width=self.pul_width.get(),
                        bore_type=p_btype,
                        bore_diameter=self.pul_bd.get() if p_btype != "none" else 0.0,
                        keyway_width=self.pul_kw_w.get() if p_btype == "keyway" else 0.0,
                        keyway_depth=self.pul_kw_d.get() if p_btype == "keyway" else 0.0,
                        hub_type=p_hub_type,
                        hub_radius=self.pul_hub_r.get() if p_hub_type != "none" else 0.0,
                        hub_height=self.pul_hub_h.get() if p_hub_type != "none" else 0.0,
                    )

                base, curr_ext = os.path.splitext(out_path)
                if fmt == "STL" or curr_ext == ".stl":
                    target_path = base + ".stl"
                    export_gear_to_stl(solid, target_path)
                    success_msg = f"STL mesh model successfully exported to:\n\n{target_path}"
                    summary_path = target_path
                elif fmt == "Both":
                    step_path = base + ".step"
                    stl_path = base + ".stl"
                    export_gear_to_step(solid, step_path)
                    export_gear_to_stl(solid, stl_path)
                    success_msg = f"Models successfully exported to:\n\n• STEP: {step_path}\n• STL: {stl_path}"
                    summary_path = f"{step_path} & {stl_path}"
                else:
                    target_path = base + ".step"
                    export_gear_to_step(solid, target_path)
                    success_msg = f"STEP solid successfully exported to:\n\n{target_path}"
                    summary_path = target_path

                def on_success():
                    self.lbl_status.config(text=f"Exported successfully to: {summary_path}")
                    self.btn_export.set_disabled(False)
                    self._update_export_button_text()
                    messagebox.showinfo("Export Complete", success_msg)

                self.after(0, on_success)
            except Exception as ex:
                def on_error(err=ex):
                    self.lbl_status.config(text=f"Error: {err}")
                    self.btn_export.set_disabled(False)
                    self._update_export_button_text()
                    messagebox.showerror("Error", f"Failed to generate gear model:\n\n{err}")

                self.after(0, on_error)

        threading.Thread(target=worker, daemon=True).start()


def main():
    app = ModernGearApp()
    app.mainloop()


if __name__ == "__main__":
    main()
