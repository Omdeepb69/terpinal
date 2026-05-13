#!/usr/bin/env python3
import sys, os, math, random, time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body
from termcanvas.game.render import DrawBuffer

class OrbitScene(GameScene):
    def on_start(self):
        random.seed(42) # Deterministic start
        self.physics.gravity = (0, 0)
        self.physics.damping = 1.0
        w, h = 80, 50
        
        # Sun is static to prevent drift
        self.sun = self.spawn.circle(w/2, h/2, 4).with_mass(500).with_static().get()
        self.planets = []
        self.last_spawn = 0
        
        # Initial planets
        self.spawn_planet(w/2 + 20, h/2)
        self.spawn_planet(w/2 - 25, h/2 - 10)

    def spawn_planet(self, x, y):
        # Input throttling & Cap
        if len(self.planets) >= 20: return
        if time.time() - self.last_spawn < 0.1: return
        self.last_spawn = time.time()
        
        dx, dy = self.sun.position[0] - x, self.sun.position[1] - y
        dist = math.hypot(dx, dy)
        if dist < 5: return
        
        angle = math.atan2(dy, dx)
        v_mag = math.sqrt(0.8 * self.sun.mass / dist)
        
        # Attach trail directly to metadata (no memory leak on removal)
        p = self.spawn.circle(x, y, 1).with_mass(10).with_vel(-math.sin(angle)*v_mag, math.cos(angle)*v_mag, 0.01)
        p.metadata['trail'] = []
        self.planets.append(p)

    def on_mouse_down(self, x, y, button):
        self.spawn_planet(x, y)

    def on_update(self, dt: float):
        G = 0.8
        to_remove = []
        for p in self.planets:
            dx, dy = self.sun.position[0] - p.position[0], self.sun.position[1] - p.position[1]
            dist_sq = dx*dx + dy*dy
            
            # Culling off-screen or swallowed by sun
            if dist_sq < 4 or dist_sq > 4000:
                to_remove.append(p)
                continue
                
            dist = math.sqrt(dist_sq)
            f = (G * self.sun.mass * p.mass) / dist_sq
            p.apply_force(dx/dist*f, dy/dist*f)
            
            # Trail management
            trail = p.metadata['trail']
            trail.append(tuple(p.position))
            if len(trail) > 50: trail.pop(0)

        for p in to_remove:
            self.planets.remove(p)
            self.physics.remove_body(p)

    def on_render(self, buf: DrawBuffer):
        buf.clear((2, 2, 8))
        for p in self.planets:
            buf.trail(p.metadata['trail'], (100, 200, 255), (2, 2, 8))
            buf.body(p, (100, 200, 255))
        buf.gradient_circle(self.sun.position[0], self.sun.position[1], self.sun.radius, (255, 200, 50), (40, 20, 0))

class OrbitApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        yield TitleBanner("ORBIT SIMULATOR", "Deterministic | Throttled | Static Sun", theme=self.theme_manager.current)
        yield GameLoop(scene=OrbitScene())

if __name__ == "__main__":
    OrbitApp().run()
