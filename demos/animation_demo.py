#!/usr/bin/env python3
import sys, os, time, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.ui.animations import Easing, TypeWriter, GlitchIn, Breathe
from termcanvas.ui.fonts import PixelFont, FontStyle
from termcanvas.ui.transitions import Transition
import numpy as np

class AnimationScene(GameScene):
    def __init__(self):
        super().__init__()
        self.font = PixelFont(FontStyle.BLOCK_BOLD, size=2)
        self.modes = ["TYPEWRITER", "GLITCH", "BREATHE", "TRANSITIONS"]
        self.mode_idx = 0
        self.start_t = time.time()
        self.last_mode_switch = time.time()
        
        # Buffers for transition demo
        self.buf_a = None
        self.buf_b = None

    def on_key(self, key: str):
        if key == "right" or key == "space":
            self.mode_idx = (self.mode_idx + 1) % len(self.modes)
            self.last_mode_switch = time.time()
        elif key == "left":
            self.mode_idx = (self.mode_idx - 1) % len(self.modes)
            self.last_mode_switch = time.time()

    def on_render(self, buf):
        t = time.time() - self.start_t
        mt = time.time() - self.last_mode_switch
        mode = self.modes[self.mode_idx]
        
        text = "ANIMATE"
        data = self.font.render_text(text, (0, 255, 128))
        
        if mode == "TYPEWRITER":
            anim = TypeWriter(speed=15.0)
            anim.update(mt, buf, 10, 20, data)
            
        elif mode == "GLITCH":
            anim = GlitchIn(duration=1.5)
            anim.update(mt, buf, 10, 20, data)
            
        elif mode == "BREATHE":
            anim = Breathe(period=2.0)
            anim.update(t, buf, 10, 20, data)
            
        elif mode == "TRANSITIONS":
            if self.buf_a is None:
                # Prepare buffers
                self.buf_a = np.zeros((buf.height, buf.width, 3), dtype=np.uint8)
                self.buf_b = np.zeros((buf.height, buf.width, 3), dtype=np.uint8)
                # Fill A with pattern
                self.buf_a[::2, :, 1] = 100
                # Fill B with pattern
                self.buf_b[:, ::2, 2] = 100
                
            # Cycle through transitions
            cycle = (mt % 4.0) / 4.0
            if cycle < 0.25:
                res = Transition.fade(self.buf_a, self.buf_b, cycle * 4)
            elif cycle < 0.5:
                res = Transition.slide_left(self.buf_b, self.buf_a, (cycle - 0.25) * 4)
            elif cycle < 0.75:
                res = Transition.wipe_right(self.buf_a, self.buf_b, (cycle - 0.5) * 4)
            else:
                res = Transition.glitch(self.buf_b, self.buf_a, (cycle - 0.75) * 4)
            
            buf.pixels[:] = res

class AnimationApp(TermCanvasApp):
    def compose(self):
        yield TitleBanner("ANIMATION DEMO", "Arrows: Switch Mode | Space: Reset Timer")
        yield GameLoop(scene=AnimationScene())

if __name__ == "__main__":
    AnimationApp().run()
