#!/usr/bin/env python3
import sys, os, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.particles import ParticleBatch
from termcanvas.game.render import DrawBuffer

class ParticleRealScene(GameScene):
    def on_start(self):
        self.particles = ParticleBatch(1000)
        
    def on_update(self, dt: float):
        for _ in range(8):
            self.particles.spawn(
                x=self.physics.width/2, 
                y=5.0,
                vx=random.uniform(-40, 40),
                vy=random.uniform(10, 50),
                lifetime=random.uniform(1.0, 4.0),
                radius=0.3
            )
            
        # Gravity
        mask = self.particles.alive
        self.particles.forces[mask, 1] += 50.0 * self.particles.masses[mask]
        
        # Step
        self.particles.step(dt)
        self.particles.boundary_collide(self.physics.width, self.physics.height)

    def on_render(self, buf: DrawBuffer):
        buf.clear((5, 5, 15))
        
        mask = self.particles.alive
        pos = self.particles.positions[mask]
        lives = self.particles.lifetimes[mask]
        
        for i, p in enumerate(pos):
            # Glow color based on lifetime
            t = min(1.0, lives[i])
            r = int(255 * t + 50 * (1-t))
            g = int(165 * t + 20 * (1-t))
            b = int(50 * (1-t))
            buf.pixel(int(p[0]), int(p[1]), (r, g, b))

class ParticleApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        yield TitleBanner("REAL-TIME PARTICLES", "Vectorized NumPy Integration", theme=self.theme_manager.current)
        yield GameLoop(scene=ParticleRealScene())

if __name__ == "__main__":
    ParticleApp().run()
