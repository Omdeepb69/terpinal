#!/usr/bin/env python3
import sys, os, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body, Constraint
from termcanvas.game.render import DrawBuffer

class ChainBridgeScene(GameScene):
    def on_start(self):
        self.physics.gravity = (0, 40.0)
        self.physics.substeps = 10
        w, h = 80, 50
        
        self.anchor_l = self.spawn.circle(2, 15, 0).with_static().get()
        self.anchor_r = self.spawn.circle(w-2, 15, 0).with_static().get()
        
        links, prev = 15, self.anchor_l
        link_len = (w - 4) / links * 1.2
        for i in range(links - 1):
            node = self.spawn.circle(2 + (i+1)*(w/links), 15, 0.6).with_mass(2).get()
            self.physics.add_constraint(Constraint.distance(prev, node, length=link_len))
            prev = node
        self.physics.add_constraint(Constraint.distance(prev, self.anchor_r, length=link_len))
        
        # Heavy balls to drop
        self.falling_balls = []
        for i in range(3):
            b = self.spawn.circle(20 + i*20, -10 - i*20, 2).with_mass(15).with_bounce(0.4).get()
            self.falling_balls.append(b)

    def on_render(self, buf: DrawBuffer):
        buf.clear((15, 10, 5))
        for c in self.physics.constraints: buf.constraint(c, (139, 69, 19))
        for b in self.falling_balls: buf.body(b, (200, 200, 200))

class ChainBridgeApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        yield TitleBanner("ROPE BRIDGE", "Engine-Native Catenary Physics", theme=self.theme_manager.current)
        yield GameLoop(scene=ChainBridgeScene())

if __name__ == "__main__":
    ChainBridgeApp().run()
