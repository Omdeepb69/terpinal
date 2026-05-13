#!/usr/bin/env python3
import sys, os, time, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.ui.fonts import PixelFont, FontStyle
from termcanvas.ui.text3d import ExtrudedText, PerspectiveText

class TypographyScene(GameScene):
    def __init__(self):
        super().__init__()
        self.fonts = [
            PixelFont(FontStyle.BLOCK_BOLD, size=1),
            PixelFont(FontStyle.BLOCK_THIN, size=1),
            PixelFont(FontStyle.MONO_RETRO, size=1),
            PixelFont(FontStyle.SERIF_PIXEL, size=1),
        ]
        self.styles = ["NORMAL", "GRADIENT", "OUTLINE", "SHADOW", "EXTRUDE", "PERSPECTIVE"]
        self.style_idx = 0
        self.start_t = time.time()

    def on_key(self, key: str):
        if key == "right" or key == "space":
            self.style_idx = (self.style_idx + 1) % len(self.styles)
        elif key == "left":
            self.style_idx = (self.style_idx - 1) % len(self.styles)

    def on_render(self, buf):
        t = time.time() - self.start_t
        style = self.styles[self.style_idx]
        theme = self.tm.current if hasattr(self, "tm") else None
        accent = (0, 255, 200) # Fallback if no theme
        
        y_offset = 10
        text = "TYPOGRAPHY"
        
        if style == "NORMAL":
            for font in self.fonts:
                data = font.render_text(text, accent)
                self.draw_data(buf, 10, y_offset, data)
                y_offset += 15
                
        elif style == "GRADIENT":
            font = self.fonts[0]
            # Horizontal Gradient
            data = font.render_gradient(text, (255, 0, 100), (0, 200, 255))
            self.draw_data(buf, 10, 10, data)
            # Vertical Gradient
            data = font.render_vertical_gradient(text, (255, 255, 0), (255, 0, 255))
            self.draw_data(buf, 10, 30, data)
            
        elif style == "OUTLINE":
            font = self.fonts[0]
            data = font.render_outlined(text, (255, 255, 255), (0, 100, 255))
            self.draw_data(buf, 10, 20, data)
            
        elif style == "SHADOW":
            font = self.fonts[0]
            data = font.render_shadow(text, (255, 255, 255), (50, 50, 50), offset=(3, 3))
            self.draw_data(buf, 10, 20, data)
            
        elif style == "EXTRUDE":
            font = self.fonts[0]
            extruder = ExtrudedText(font, depth=8, direction=(1, 1), face_color=(255, 255, 255))
            pixels = extruder.render(text)
            self.draw_pixels(buf, 10, 20, pixels)
            
        elif style == "PERSPECTIVE":
            font = self.fonts[0]
            vp = (int(math.sin(t) * 50), 0)
            persp = PerspectiveText(font, vp=vp, depth=15, face_color=(0, 255, 150))
            pixels = persp.render(text)
            self.draw_pixels(buf, 10, 20, pixels)

    def draw_data(self, buf, x, y, data):
        for r_idx, row in enumerate(data):
            for c_idx, pixel in enumerate(row):
                if pixel[3] > 0:
                    buf.pixel(x + c_idx, y + r_idx, pixel[:3])

    def draw_pixels(self, buf, x, y, pixels):
        h, w, _ = pixels.shape
        for r in range(h):
            for c in range(w):
                if pixels[r, c, 3] > 0:
                    buf.pixel(x + c, y + r, pixels[r, c, :3])

class TypographyApp(TermCanvasApp):
    def compose(self):
        yield TitleBanner("TYPOGRAPHY DEMO", "Arrows: Switch Style | Space: Next")
        yield GameLoop(scene=TypographyScene())

if __name__ == "__main__":
    TypographyApp().run()
