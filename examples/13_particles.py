#!/usr/bin/env python3
"""
TermCanvas Showcase Game 2: Particle Sandbox
"""
import sys, os, random
import time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp
from termcanvas.game import GameLoop, GameScene, PhysicsWorld
from textual.app import ComposeResult
from termcanvas.widgets import TitleBanner

class ParticleSandboxScene(GameScene):
    FPS = 60
    
    def on_start(self):
        self.particles = []
        
    def on_update(self, dt: float):
        # Spawner: spawn 3 particles per frame
        for _ in range(3):
            # x, y, vx, vy, life, color
            self.particles.append([
                40.0, 10.0,
                random.uniform(-15.0, 15.0), # vx
                random.uniform(10.0, 30.0),  # vy
                random.uniform(1.0, 2.5),    # life
                (255, int(random.uniform(50, 200)), 0) # Fire colors
            ])
            
        # Update particles
        alive = []
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 40.0 * dt # Gravity
            p[4] -= dt
            
            # Floor collision
            if p[1] > 48:
                p[1] = 48
                p[3] *= -0.5 # Bounce
                
            if p[4] > 0:
                alive.append(p)
                
        self.particles = alive

    def on_render(self) -> list:
        buffer = [[(5, 5, 10) for _ in range(80)] for _ in range(50)]
        
        for p in self.particles:
            x, y = int(p[0]), int(p[1])
            if 0 <= y < 50 and 0 <= x < 80:
                # Additive blending simulation for overlapping particles
                c_current = buffer[y][x]
                p_col = p[5]
                # Fade color by life
                factor = min(1.0, p[4])
                c_blend = (
                    min(255, c_current[0] + int(p_col[0] * factor)),
                    min(255, c_current[1] + int(p_col[1] * factor)),
                    min(255, c_current[2] + int(p_col[2] * factor))
                )
                buffer[y][x] = c_blend
                
        return buffer

class ParticleApp(TermCanvasApp):
    CSS = "Screen { layout: vertical; padding: 1; }"
    def compose(self) -> ComposeResult:
        self.theme_manager.set_theme("cyberpunk")
        theme = self.theme_manager.current
        theme.bg = "#05050a"
        yield TitleBanner("PARTICLE SANDBOX", "Physics & Additive Blending", theme=theme)
        yield GameLoop(scene=ParticleSandboxScene(), render_fps=30)
        
if __name__ == "__main__":
    ParticleApp().run()
