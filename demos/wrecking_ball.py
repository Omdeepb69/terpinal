#!/usr/bin/env python3
import sys, os, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body, Constraint
from termcanvas.game.render import DrawBuffer

class WreckingBallScene(GameScene):
    def on_start(self):
        self.physics.gravity = (0, 60.0)
        self.physics.damping = 0.999
        self.physics.substeps = 8
        w, h = 80, 50
        
        # Anchor
        self.anchor = self.spawn.circle(w/2, 0, 0).with_static().get()
        
        # Wrecking Ball
        self.ball = self.spawn.circle(w/2 - 20, 30, 4).with_mass(50).with_bounce(0.2).get()
        self.ball.metadata['trail'] = []
        
        # Chain
        prev = self.anchor
        links = 8
        link_len = 30 / links
        for i in range(links):
            b = self.spawn.circle(w/2 - 20 * ((i+1)/links), 30 * ((i+1)/links), 0.5).with_mass(1).get()
            self.physics.add_constraint(Constraint.distance(prev, b, length=link_len))
            prev = b
        self.physics.add_constraint(Constraint.distance(prev, self.ball, length=0))
        
        # Targets
        self.targets = []
        for x in range(30, 50, 4):
            for y in range(35, 50, 4):
                t = self.spawn.circle(x, y, 1.5).with_mass(1).with_bounce(0.5).get()
                self.targets.append(t)
                
        self.particle_metadata = []

    def on_update(self, dt: float):
        # Trail (Memory Safe)
        trail = self.ball.metadata['trail']
        trail.append(tuple(self.ball.position))
        if len(trail) > 12: trail.pop(0)
        
        # Particle update
        for p in self.particle_metadata[:]:
            p["life"] -= dt
            if p["life"] <= 0:
                self.physics.remove_body(p["body"])
                self.particle_metadata.remove(p)
                
        # Impact detection for visuals
        for t in self.targets:
            dx, dy = t.position[0] - self.ball.position[0], t.position[1] - self.ball.position[1]
            if dx*dx + dy*dy < (self.ball.radius + t.radius + 1)**2:
                # Spawn burst
                for _ in range(2):
                    if len(self.particle_metadata) > 50: break
                    p_body = self.spawn.circle(t.position[0], t.position[1], 0.5).with_mass(0.1).get()
                    p_body.apply_impulse(random.uniform(-40, 40), random.uniform(-40, 40))
                    self.particle_metadata.append({"body": p_body, "life": 0.4})

    def on_render(self, buf: DrawBuffer):
        buf.clear((15, 15, 20))
        buf.trail(self.ball.metadata['trail'], (50, 50, 100), (15, 15, 20))
        
        for c in self.physics.constraints:
            buf.constraint(c, (100, 100, 120))
            
        for t in self.targets:
            # Targets sleep when knocked over and still
            color = (255, 100, 50) if not t.is_sleeping else (60, 30, 20)
            buf.body(t, color)
            
        for p in self.particle_metadata:
            buf.body(p["body"], (255, 200, 100))
            
        buf.gradient_circle(self.ball.position[0], self.ball.position[1], self.ball.radius, 
                            (220, 220, 255), (60, 60, 80))

class WreckingBallApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        yield TitleBanner("ULTRA WRECKING BALL", "Fluid Physics | Adaptive Sleep", theme=self.theme_manager.current)
        yield GameLoop(scene=WreckingBallScene())

if __name__ == "__main__":
    WreckingBallApp().run()
