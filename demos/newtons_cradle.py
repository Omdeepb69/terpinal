#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body, Constraint
from termcanvas.game.render import DrawBuffer

class NewtonsCradleScene(GameScene):
    def on_start(self):
        self.physics.gravity = (0, 50.0)
        self.physics.damping = 1.0 # Perfect energy conservation
        self.physics.substeps = 15
        
        w, h = 80, 50
        cx = w/2
        
        self.balls = []
        # 5 balls
        radius = 2
        spacing = radius * 2
        start_x = cx - (spacing * 2)
        
        for i in range(5):
            bx = start_x + (i * spacing)
            anchor = self.spawn.circle(bx, 10, 0).with_static().get()
            
            # Lift the first ball
            ball_x = bx - 20 if i == 0 else bx
            ball_y = 10 if i == 0 else 30
            
            ball = self.spawn.circle(ball_x, ball_y, radius).with_mass(10).with_bounce(1.0).get()
            self.physics.add_constraint(Constraint.distance(anchor, ball, length=20))
            self.balls.append(ball)

    def on_render(self, buf: DrawBuffer):
        buf.clear((20, 20, 20))
        
        # Strings
        for c in self.physics.constraints:
            buf.constraint(c, (100, 100, 120))
                    
        # Balls
        for b in self.balls:
            buf.gradient_circle(b.position[0], b.position[1], b.radius, (100, 220, 255), (20, 50, 80))

class NewtonsCradleApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        theme = self.theme_manager.current
        theme.bg = "#141414"
        yield TitleBanner("NEWTON'S CRADLE", "Elastic Collisions & Constraints", theme=theme)
        yield GameLoop(scene=NewtonsCradleScene())

if __name__ == "__main__":
    NewtonsCradleApp().run()
