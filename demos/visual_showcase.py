#!/usr/bin/env python3
import sys, os, time, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.ui.fonts import PixelFont, FontStyle
from termcanvas.ui.animations import Breathe, GlitchIn, TypeWriter
from termcanvas.ui.text3d import ExtrudedText
from termcanvas.ui.components import PixelLabel, ExtrudedLabel, GlowBox, TerminalCard, BrailleChart, PixelSlider
from termcanvas.ui.shaders import BuiltInShader
from termcanvas.ui.backgrounds import CircuitBackground, StarfieldBackground, GridBackground
from termcanvas.ui.particles_text import ParticleText
from termcanvas.ui.theme import ThemeManager

class ShowcaseScene(GameScene):
    def __init__(self, theme_manager):
        super().__init__()
        self.tm = theme_manager
        self.screen_idx = 0
        self.screens = ["WELCOME", "3D_TEXT", "PARTICLES", "COMPONENTS", "SHADERS"]
        self.start_t = time.time()
        self.last_switch = time.time()
        
        # Backgrounds
        self.bg_circuit = CircuitBackground()
        self.bg_stars = StarfieldBackground()
        self.bg_grid = GridBackground()
        
        # Shaders
        self.vignette = BuiltInShader("vignette", strength=0.6)
        self.scanlines = BuiltInShader("scanlines", strength=0.1)
        self.chroma = BuiltInShader("chromatic_aberration", amount=2)
        
        # UI Components
        self.p_text = None
        
    def on_start(self):
        self.init_screen()

    def init_screen(self):
        screen = self.screens[self.screen_idx]
        if screen == "PARTICLES":
            self.p_text = ParticleText(self.physics, PixelFont(FontStyle.BLOCK_BOLD, size=1))
            self.p_text.assemble("TERM", 20, 20)

    def on_key(self, key: str):
        if key == "right" or key == "space":
            self.screen_idx = (self.screen_idx + 1) % len(self.screens)
            self.init_screen()
        elif key == "left":
            self.screen_idx = (self.screen_idx - 1) % len(self.screens)
            self.init_screen()
        elif key == "t":
            self.tm.cycle_next()

    def on_update(self, dt: float):
        if self.p_text:
            self.p_text.update(dt)

    def on_render(self, buf):
        t = time.time() - self.start_t
        theme = self.tm.current
        
        # 1. Backgrounds
        screen = self.screens[self.screen_idx]
        if screen == "WELCOME":
            self.bg_circuit.update(buf.pixels, t)
        elif screen == "3D_TEXT":
            self.bg_grid.update(buf.pixels, t)
        else:
            self.bg_stars.update(buf.pixels, t)
            
        # 2. Content
        if screen == "WELCOME":
            # Hero Text
            label = PixelLabel("TERMCANVAS", FontStyle.BLOCK_BOLD, size=2, 
                               animation=GlitchIn(), x=10, y=15)
            label.render(buf, t, theme)
            
            sub = PixelLabel("Visual Component System v1.0", FontStyle.BLOCK_THIN, x=10, y=35)
            sub.render(buf, t, theme)
            
        elif screen == "3D_TEXT":
            label = ExtrudedLabel("VOLUME", FontStyle.BLOCK_BOLD, size=2, depth=6, x=15, y=15)
            label.render(buf, t, theme)
            
            glow = GlowBox(40, 10, x=15, y=35)
            glow.render(buf, t, theme)
            
        elif screen == "PARTICLES":
            self.p_text.render(buf, theme.rgb("accent"))
            
        elif screen == "COMPONENTS":
            card = TerminalCard(60, 35, title="SYSTEM_METRICS", x=10, y=5)
            card.render(buf, t, theme)
            
            chart = BrailleChart(50, 10, [random.random() for _ in range(50)], x=15, y=15)
            chart.render(buf, t, theme)
            
            slider = PixelSlider(50, x=15, y=30)
            slider.value = 0.5 + 0.4 * math.sin(t)
            slider.render(buf, t, theme)

        elif screen == "SHADERS":
            # Show text with multiple shaders
            label = PixelLabel("SHADERS", FontStyle.BLOCK_BOLD, size=3, x=15, y=15)
            label.render(buf, t, theme)
            self.chroma.vectorized(buf.pixels, t)
            self.scanlines.vectorized(buf.pixels, t)

        # Global Shader
        self.vignette.vectorized(buf.pixels, t)

class ShowcaseApp(TermCanvasApp):
    def compose(self):
        yield TitleBanner("VISUAL SHOWCASE", "Arrows: Switch Screen | [T]: Cycle Theme")
        yield GameLoop(scene=ShowcaseScene(self.theme_manager))

if __name__ == "__main__":
    ShowcaseApp().run()
