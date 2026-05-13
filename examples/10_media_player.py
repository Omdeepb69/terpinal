#!/usr/bin/env python3
"""
Example 10: Media Player
Proves: 48-bar FFT audio visualizer simulation, pixel canvas drawing
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import random
import math
from textual.app import ComposeResult
from termcanvas import TermCanvasApp, TitleBanner, PixelCanvas

class MediaPlayerApp(TermCanvasApp):
    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("AUDIO VISUALIZER", "Playing: Synthwave_mix.mp3", theme=theme)
        
        # Create an empty frame
        self.w, self.h = 48, 20
        empty = [[(0, 0, 0)] * self.w for _ in range(self.h)]
        self.canvas = PixelCanvas(frames=[empty], fps=1)
        self.register_canvas(self.canvas)
        yield self.canvas

    def on_mount(self):
        super().on_mount()
        self.time_t = 0.0
        self.set_interval(0.05, self.update_fft)

    def update_fft(self):
        self.time_t += 0.1
        frame = [[(0, 0, 0)] * self.w for _ in range(self.h)]
        
        for bar in range(self.w):
            # Simulated FFT frequencies bouncing
            base = abs(math.sin(self.time_t * 2 + bar * 0.5)) * 10
            noise = random.randint(0, 8)
            height = int(base + noise)
            
            for y in range(self.h - 1, self.h - 1 - height, -1):
                if y < 0: break
                if y > self.h * 0.7:
                    color = (0, 255, 100) # Green bottom
                elif y > self.h * 0.3:
                    color = (255, 200, 0) # Yellow middle
                else:
                    color = (255, 0, 0)   # Red peak
                frame[y][bar] = color
                
        self.canvas.frames = [frame]
        self.canvas.refresh()

if __name__ == "__main__":
    MediaPlayerApp(theme="cyberpunk").run()
