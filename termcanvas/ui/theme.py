"""Premium Theme system for TermCanvas."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
from termcanvas.core.color import hex_to_rgb, RGB
from .fonts import FontStyle

@dataclass
class Theme:
    name: str
    base: str = "#000000"
    surface: str = "#111111"
    border: str = "#444444"
    accent: str = "#00ff88"
    accent2: str = "#ff6600"
    text: str = "#ffffff"
    muted: str = "#666666"
    success: str = "#00cc66"
    warning: str = "#ffaa00"
    error: str = "#ff3333"
    elevated: str = "#222222"
    
    # Typography
    font_style: FontStyle = FontStyle.BLOCK_THIN
    font_size: int = 1
    
    # Borders
    border_style: str = "rounded" # rounded, heavy, double, glow
    
    # Motion
    animation_speed: float = 1.0
    
    # Background & Effects
    background_opacity: float = 0.1
    vignette_strength: float = 0.3
    default_effects: List[str] = field(default_factory=lambda: ["vignette"])

    def rgb(self, attr: str) -> Tuple[int, int, int]:
        val = getattr(self, attr)
        return hex_to_rgb(val)

    @property
    def bg(self) -> str:
        return self.base

THEMES: dict[str, Theme] = {
    "OPENCODE_DARK": Theme(
        name="OPENCODE_DARK", base="#0a0a0f", surface="#11111e",
        accent="#00ffcc", accent2="#ff2d78", border="#1a1a3a",
        text="#e0e0ff", muted="#444466",
        font_style=FontStyle.BLOCK_THIN, border_style="heavy"
    ),
    "DASHBOARD_CHIC": Theme(
        name="DASHBOARD_CHIC", base="#0a0a0e", surface="#121318",
        accent="#40b4c8", accent2="#506080", border="#2a2e3a",
        text="#e2e8f0", muted="#64748b",
        font_style=FontStyle.BLOCK_THIN, border_style="rounded"
    ),
    "BRUTALIST_STEEL": Theme(
        name="BRUTALIST_STEEL", base="#0a0b10", surface="#1b1e2b",
        accent="#38bdf8", accent2="#0ea5e9", border="#2d3343",
        text="#e2e8f0", muted="#94a3b8",
        font_style=FontStyle.BLOCK_THIN, border_style="heavy"
    ),
    "CYBERPUNK_NEON": Theme(
        name="CYBERPUNK_NEON", base="#050505", surface="#101010",
        accent="#00ffff", accent2="#ff00ff", border="#333333",
        text="#ffffff", muted="#444444",
        font_style=FontStyle.BLOCK_BOLD, font_size=2,
        border_style="glow", background_opacity=0.2,
        default_effects=["vignette", "chromatic_aberration", "scanlines"]
    ),
    "EDITORIAL_WARM": Theme(
        name="EDITORIAL_WARM", base="#1c1c1a", surface="#2a2a28",
        accent="#d4a017", accent2="#8b4513", border="#3a3a38",
        text="#f5f5dc", muted="#707060",
        font_style=FontStyle.SERIF_PIXEL, border_style="rounded",
        animation_speed=0.6
    ),
    "RETRO_TERMINAL": Theme(
        name="RETRO_TERMINAL", base="#000000", surface="#000a00",
        accent="#00ff00", accent2="#008800", border="#004400",
        text="#33ff33", muted="#004400",
        font_style=FontStyle.MONO_RETRO, border_style="heavy",
        default_effects=["scanlines", "vignette"]
    ),
    "COLD_MINIMAL": Theme(
        name="COLD_MINIMAL", base="#030305", surface="#08080c",
        accent="#58a6ff", accent2="#3fb950", border="#161b22",
        text="#c9d1d9", muted="#484f58",
        font_style=FontStyle.BLOCK_THIN, animation_speed=2.0,
        vignette_strength=0.0
    ),
    "VAPORWAVE": Theme(
        name="VAPORWAVE", base="#120458", surface="#2d033b",
        accent="#ff71ce", accent2="#01cdfe", border="#b967ff",
        text="#fffb96", muted="#7000ff",
        font_style=FontStyle.BLOCK_BOLD, border_style="double"
    ),
    "HACKER": Theme(
        name="HACKER", base="#000000", surface="#001100",
        accent="#00ff00", accent2="#003300", border="#002200",
        text="#00ff00", muted="#003300",
        font_style=FontStyle.MONO_RETRO,
        default_effects=["vignette", "noise"]
    )
}

class ThemeManager:
    def __init__(self, initial: str = "OPENCODE_DARK"):
        if initial not in THEMES:
            initial = "OPENCODE_DARK"
        self._current_name = initial
        self._current = THEMES[initial]
        self._callbacks: list = []

    @property
    def current(self) -> Theme:
        return self._current

    def set_theme(self, name: str) -> None:
        if name not in THEMES:
            raise ValueError(f"Unknown theme '{name}'")
        self._current_name = name
        self._current = THEMES[name]
        for cb in self._callbacks:
            cb(self._current)

    def on_change(self, callback) -> None:
        self._callbacks.append(callback)

    def cycle_next(self) -> Theme:
        names = list(THEMES.keys())
        idx = names.index(self._current_name)
        self.set_theme(names[(idx + 1) % len(names)])
        return self._current
