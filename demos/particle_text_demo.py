#!/usr/bin/env python3
import sys, os, time, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.ui.particles_text import ParticleText
from termcanvas.ui.fonts import PixelFont, FontStyle
from termcanvas.ui.backgrounds import StarfieldBackground

class ParticleTextScene(GameScene):
    def __init__(self):
        super().__init__()
        self.words = ["PIXEL", "PHYSICS", "POWER", "TERM"]
        self.word_idx = 0
        self.p_text = None
        self.bg = StarfieldBackground(star_count=50)
        self.last_switch = time.time()
        self.state = "ASSEMBLE" # ASSEMBLE, WAIT, DISASSEMBLE

    def on_start(self):
        self.next_word()

    def next_word(self):
        word = self.words[self.word_idx]
        self.p_text = ParticleText(self.physics, PixelFont(FontStyle.BLOCK_BOLD, size=1))
        # Center the text approx
        self.p_text.assemble(word, 25, 20)
        self.state = "ASSEMBLE"
        self.last_switch = time.time()

    def on_update(self, dt: float):
        if self.p_text:
            self.p_text.update(dt)
            
        elapsed = time.time() - self.last_switch
        if self.state == "ASSEMBLE" and elapsed > 4.0:
            self.state = "DISASSEMBLE"
            self.p_text.disassemble()
            self.last_switch = time.time()
        elif self.state == "DISASSEMBLE" and elapsed > 2.0:
            self.word_idx = (self.word_idx + 1) % len(self.words)
            self.next_word()

    def on_render(self, buf):
        t = time.time()
        self.bg.update(buf.pixels, t)
        
        if self.p_text:
            color = (0, 255, 255) if self.state == "ASSEMBLE" else (255, 100, 0)
            self.p_text.render(buf, color)

class ParticleTextApp(TermCanvasApp):
    def compose(self):
        yield TitleBanner("PARTICLE TEXT DEMO", "Wait for the words to explode and re-assemble...")
        yield GameLoop(scene=ParticleTextScene())

if __name__ == "__main__":
    ParticleTextApp().run()
