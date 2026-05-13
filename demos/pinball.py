#!/usr/bin/env python3
import sys, os, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body, Constraint
from termcanvas.game.render import DrawBuffer

class PinballScene(GameScene):
    def on_start(self):
        self.physics.gravity = (0, 60.0)
        self.physics.damping = 0.995
        self.physics.substeps = 8
        w, h = 80, 50
        
        # Bumpers using Fluent API
        self.bumpers = [
            self.spawn.circle(w/2, 10, 3).with_static().with_bounce(1.5).get(),
            self.spawn.circle(w/2 - 12, 18, 3).with_static().with_bounce(1.5).get(),
            self.spawn.circle(w/2 + 12, 18, 3).with_static().with_bounce(1.5).get(),
        ]
            
        # Slanted Walls
        for i in range(12):
            self.spawn.circle(5 + i*2, 15 + i*3, 1).with_static()
            self.spawn.circle(w - (5 + i*2), 15 + i*3, 1).with_static()
            
        # Flipper Paddles
        self.flipper_l = self.spawn.rect(w/2 - 12, h - 8, 8, 2).with_mass(10).get()
        self.flipper_r = self.spawn.rect(w/2 + 4, h - 8, 8, 2).with_mass(10).get()
        
        # Keep flippers in place
        self.physics.add_constraint(Constraint.distance(self.spawn.circle(w/2-12, h-8, 0).with_static().get(), self.flipper_l, 0))
        self.physics.add_constraint(Constraint.distance(self.spawn.circle(w/2+12, h-8, 0).with_static().get(), self.flipper_r, 0))
            
        # Ball
        self.ball = self.spawn.circle(w/2, 5, 1.2).with_mass(5).with_bounce(0.6).get()

    def on_key(self, key: str):
        # Left flipper
        if key == "left" or key == "a":
            self.flipper_l.apply_impulse(0, -300)
        # Right flipper
        if key == "right" or key == "d":
            self.flipper_r.apply_impulse(0, -300)

    def on_update(self, dt: float):
        if self.ball.position[1] > self.physics.height - 2:
            self.ball.position = [self.physics.width / 2, 5]
            self.ball.position_prev = [self.physics.width / 2, 5]

    def on_render(self, buf: DrawBuffer):
        buf.clear((10, 10, 15))
        for b in self.bumpers:
            buf.gradient_circle(b.position[0], b.position[1], b.radius, (255, 100, 200), (60, 20, 50))
        for b in self.physics.bodies:
            if b.static and b not in self.bumpers:
                buf.body(b, (80, 80, 100))
        buf.body(self.flipper_l, (100, 255, 100))
        buf.body(self.flipper_r, (100, 255, 100))
        buf.body(self.ball, (255, 255, 255))

class PinballApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        yield TitleBanner("CYBER PINBALL", "Use [A][D] or Arrows to Flip", theme=self.theme_manager.current)
        yield GameLoop(scene=PinballScene())

if __name__ == "__main__":
    PinballApp().run()
