#!/usr/bin/env python3
"""
Example 1: Pixel Animation
Proves: Half-block ▀ renderer, generators, effects, overlays, transitions
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from textual.app import ComposeResult
from termcanvas import TermCanvasApp, PixelCanvas, Effect, Gradient
from termcanvas.gradient import AnimatedGradient
from termcanvas.generators import make_fire, make_plasma

class PixelAnimationApp(TermCanvasApp):
    def compose(self) -> ComposeResult:
        # 1. Procedural FIRE generator
        frames = make_fire(n=30)
        
        # 2. PixelCanvas rendering half-blocks
        canvas = PixelCanvas(
            frames=frames,
            fps=20,
            effects=[Effect.SCANLINES, Effect.VIGNETTE], # 3. Effects
            bg_color="#000000"
        )
        # 4. Animated Gradient Overlay
        canvas.set_fg_gradient(AnimatedGradient(Gradient.fire()))
        
        self.register_canvas(canvas)
        yield canvas

if __name__ == "__main__":
    PixelAnimationApp(theme="matrix").run()
