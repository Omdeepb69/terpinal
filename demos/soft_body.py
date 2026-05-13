#!/usr/bin/env python3
import sys, os, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body, Constraint
from termcanvas.game.render import DrawBuffer

class SoftBodyScene(GameScene):
    def on_start(self):
        self.physics.gravity = (0, 30.0)
        self.physics.damping = 0.99
        self.physics.substeps = 8
        
        w, h = 80, 50
        cx, cy = w / 2, 20
        radius, nodes = 8, 12
        
        self.core = self.physics.add_body(Body.circle(cx, cy, radius=2, mass=10.0))
        self.perim = []
        for i in range(nodes):
            angle = (i / nodes) * math.pi * 2
            node = self.physics.add_body(Body.circle(cx + math.cos(angle)*radius, cy + math.sin(angle)*radius, radius=0.8, mass=1.0))
            self.perim.append(node)
            
        # Structure
        for p in self.perim:
            self.physics.add_constraint(Constraint.spring(self.core, p, rest_length=radius, stiffness=150.0, damping=2.0))
            
        perim_dist = math.hypot(self.perim[0].position[0] - self.perim[1].position[0], self.perim[0].position[1] - self.perim[1].position[1])
        for i in range(nodes):
            self.physics.add_constraint(Constraint.spring(self.perim[i], self.perim[(i+1)%nodes], rest_length=perim_dist, stiffness=200.0, damping=2.5))
            
    def on_update(self, dt: float):
        self.core.apply_force(0, -150) # Floating buoyancy

    def on_render(self, buf: DrawBuffer):
        buf.clear((10, 10, 15))
        
        # Draw springs with stress coloring
        for c in self.physics.constraints:
            if c.type == "spring":
                dx, dy = c.body_b.position[0] - c.body_a.position[0], c.body_b.position[1] - c.body_a.position[1]
                stretch = math.hypot(dx, dy) / c.length
                if stretch > 1.2: color = (255, 50, 50)
                elif stretch < 0.8: color = (50, 50, 255)
                else: color = (80, 255, 120)
                buf.constraint(c, color)
                        
        for p in self.perim:
            buf.body(p, (255, 255, 255))
            
        buf.gradient_circle(self.core.position[0], self.core.position[1], self.core.radius, (255, 50, 100), (50, 10, 20))

class SoftBodyApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        yield TitleBanner("NEON JELLYFISH", "Spring Stress Visualization", theme=self.theme_manager.current)
        yield GameLoop(scene=SoftBodyScene())

if __name__ == "__main__":
    SoftBodyApp().run()
