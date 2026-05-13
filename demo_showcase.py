#!/usr/bin/env python3
"""
TermCanvas Showcase 2.0: "The Impossible Screenshot"
Adhering to strict aesthetic principles: Depth, Motion, Cohesion, Personality.
No rainbow text. No flat black panels. No massive scanlines.
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from textual.app import ComposeResult
from textual.containers import Grid, Vertical, Horizontal
from textual.widgets import Label

from termcanvas import TermCanvasApp, PixelCanvas, Effect, Gradient
from termcanvas.gradient import AnimatedGradient
from termcanvas.generators import make_plasma, make_fire
from termcanvas.widgets import TitleBanner, StatusBar, ProgressBar, Notification
from termcanvas.theme import Theme, THEMES

class DemocenterApp(TermCanvasApp):
    CSS = """
    Screen { 
        layout: vertical; 
        background: #08080f; /* Deep, subtle blue-black base */
        padding: 0;
    }
    
    #main-grid {
        height: 1fr;
        grid-size: 3 3; 
        grid-columns: 1fr 2fr 1fr;
        grid-rows: 1fr 2fr 1fr;
        margin: 1 2;
        grid-gutter: 1 2;
    }
    
    .surface-card {
        border: solid #1c1c28; /* Subtle border, NOT white */
        background: #0d0d16;   /* Minor bump up from base for surface */
        height: 100%;
        width: 100%;
    }
    
    .hero-canvas {
        border: solid #2a2a3a;
        height: 100%;
        width: 100%;
        column-span: 2;
        row-span: 3;
    }

    .side-panel {
        layout: vertical;
        height: 100%;
        padding: 1;
    }
    
    .label-muted { color: #5a5a72; margin-bottom: 1; }
    """

    def compose(self) -> ComposeResult:
        # Create a bespoke high-end editorial dark theme
        custom_theme = Theme(
            name="dracula_editorial",
            bg="#08080f",
            fg="#e0e0e0",
            panel_bg="#0d0d16",
            accent="#bd93f9",   # Soft purple primary
            accent2="#ff79c6",  # Pink secondary for gradient
            muted="#5a5a72",
            success="#50fa7b",
            warning="#f1fa8c",
            error="#ff5555"
        )
        THEMES["dracula_editorial"] = custom_theme
        self.theme_manager.set_theme("dracula_editorial")
        
        # 1. Elegant top header, two-color gradient
        yield TitleBanner("SYSTEM DASHBOARD", "TERMINAL PIXEL CONTEXT :: ONLINE", theme=custom_theme)
        
        # 2. Main Layout Grid
        with Grid(id="main-grid"):
            # LEFT: Data / Controls with surfaces
            with Vertical(classes="surface-card side-panel"):
                yield Label("CPU ALLOCATION", classes="label-muted")
                yield ProgressBar(total=100, theme=custom_theme, id="cpu_bar")
                
                yield Label("MEMORY BURST", classes="label-muted")
                yield ProgressBar(total=100, theme=custom_theme, id="mem_bar")
                
                yield Label("AERODYNAMICS", classes="label-muted")
                yield ProgressBar(total=100, theme=custom_theme, id="aero_bar")
            
            # CENTER: Hero Canvas
            # Using VIGNETTE primarily, minimal CHROMA, NO scanlines
            core_ui = PixelCanvas(
                frames=make_plasma(n=25),
                fps=24, # Cinematic
                effects=[Effect.VIGNETTE],
                bg_color="#08080f"
            )
            core_ui.set_fg_gradient(AnimatedGradient(Gradient.synthwave(), hue_shift_speed=0.03))
            core_ui.add_class("hero-canvas")
            yield core_ui
            
            # RIGHT: Secondary Canvas
            feed = PixelCanvas(
                frames=make_fire(n=10),
                fps=15,
                effects=[Effect.CHROMA_ABERRATION],
                bg_color="#08080f"
            )
            # Aurora provides deep blues/greens contrasting the synthwave core
            feed.set_fg_gradient(AnimatedGradient(Gradient.aurora(), hue_shift_speed=0.01))
            feed.add_class("surface-card")
            yield feed

        # 3. Status Bar at the bottom
        yield StatusBar(left="[OK] SYNCED", center="Awaiting command input...", right="0.00ms", theme=custom_theme)

    def on_mount(self):
        # Fire off an animated toast
        self.mount(Notification("Connected to telemetry stream.", level="success", theme=self.theme_manager.current))
        
        # Set dummy progress values
        self.query_one("#cpu_bar", ProgressBar).set_progress(78)
        self.query_one("#mem_bar", ProgressBar).set_progress(45)
        self.query_one("#aero_bar", ProgressBar).set_progress(92)

if __name__ == "__main__":
    DemocenterApp().run()
