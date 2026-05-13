#!/usr/bin/env python3
import sys, os, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body
from termcanvas.game.render import DrawBuffer

class BilliardsScene(GameScene):
    def on_start(self):
        self.physics.gravity = (0, 0)
        self.physics.damping = 0.985 # Felt friction
        self.physics.substeps = 10
        
        w, h = 80, 50
        
        # Rack of balls (Triangle)
        self.balls = []
        start_x = w * 0.7
        start_y = h / 2
        spacing = 4.2
        
        for i in range(5):
            for j in range(i + 1):
                bx = start_x + i * (spacing * 0.866)
                by = start_y + (j - i/2.0) * spacing
                ball = self.spawn.circle(bx, by, 2).with_mass(5).with_bounce(0.98).get()
                self.balls.append(ball)
                
        # Cue ball
        self.cue_ball = self.spawn.circle(w * 0.25, h / 2, 2).with_mass(5).with_bounce(0.98).get()
        # Initial strike
        self.cue_ball.apply_impulse(vx=1500, vy=0)

    def on_update(self, dt: float):
        # Pocket detection (corners)
        w, h = self.physics.width, self.physics.height
        pockets = [(0, 0), (w, 0), (0, h), (w, h), (w/2, 0), (w/2, h)]
        
        to_remove = []
        for b in self.balls + [self.cue_ball]:
            for px, py in pockets:
                dist = math.hypot(b.position[0] - px, b.position[1] - py)
                if dist < 4:
                    to_remove.append(b)
                    break
                    
        for b in to_remove:
            if b in self.balls:
                self.balls.remove(b)
            if b in self.physics.bodies:
                self.physics.bodies.remove(b)
            if b == self.cue_ball:
                # Reset cue ball
                self.cue_ball.position = [w * 0.25, h / 2]
                self.cue_ball.position_prev = [w * 0.25, h / 2]
                self.cue_ball.wake()

    def on_render(self, buf: DrawBuffer):
        buf.clear((10, 40, 20)) # Green felt
        
        # Draw pockets
        w, h = buf.width, buf.height
        pockets = [(0, 0), (w, 0), (0, h), (w, h), (w/2, 0), (w/2, h)]
        for px, py in pockets:
            buf.circle(px, py, 4, (5, 5, 5))

        # Draw balls
        for b in self.balls:
            color = (200, 20, 20) if not b.is_sleeping else (60, 10, 10)
            buf.body(b, color)
        
        buf.body(self.cue_ball, (255, 255, 255))

class BilliardsApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        theme = self.theme_manager.current
        theme.bg = "#052010"
        yield TitleBanner("TERMINAL BILLIARDS", "High Precision Kinematics", theme=theme)
        yield GameLoop(scene=BilliardsScene())

if __name__ == "__main__":
    BilliardsApp().run()
