#!/usr/bin/env python3
import sys, os, time, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.ui.shaders import BuiltInShader
from termcanvas.ui.fonts import PixelFont, FontStyle
from termcanvas.ui.backgrounds import NoiseBackground

class ShaderScene(GameScene):
    def __init__(self):
        super().__init__()
        self.shaders = {
            "NONE": [],
            "VIGNETTE": [BuiltInShader("vignette", strength=0.8)],
            "CHROMATIC": [BuiltInShader("chromatic_aberration", amount=3)],
            "SCANLINES": [BuiltInShader("scanlines", strength=0.3)],
            "NEON": [BuiltInShader("neon_glow", pulse_speed=4.0)],
            "COMBINED": [
                BuiltInShader("vignette", strength=0.5),
                BuiltInShader("scanlines", strength=0.1),
                BuiltInShader("chromatic_aberration", amount=1)
            ]
        }
        self.keys = list(self.shaders.keys())
        self.idx = 0
        self.font = PixelFont(FontStyle.BLOCK_BOLD, size=3)
        self.bg = NoiseBackground()
        self.start_t = time.time()

    def on_key(self, key: str):
        if key == "right" or key == "space":
            self.idx = (self.idx + 1) % len(self.keys)
        elif key == "left":
            self.idx = (self.idx - 1) % len(self.keys)

    def on_render(self, buf):
        t = time.time() - self.start_t
        mode = self.keys[self.idx]
        
        # Draw background
        self.bg.update(buf.pixels, t)
        
        # Draw some reference text
        data = self.font.render_text("SHADERS", (255, 255, 255))
        h, w = len(data), len(data[0])
        cx, cy = (buf.width - w) // 2, (buf.height - h) // 2
        for r_idx, row in enumerate(data):
            for c_idx, pixel in enumerate(row):
                if pixel[3] > 0:
                    buf.pixel(cx + c_idx, cy + r_idx, pixel[:3])
        
        # Apply shaders
        for shader in self.shaders[mode]:
            shader.vectorized(buf.pixels, t)

class ShaderApp(TermCanvasApp):
    def compose(self):
        yield TitleBanner("SHADER DEMO", "Arrows: Switch Mode | Space: Next")
        yield GameLoop(scene=ShaderScene())

if __name__ == "__main__":
    ShaderApp().run()
