#!/usr/bin/env python3
"""
TermCanvas Showcase Game 1: Breakout
Proving a real ECS architecture + Verlet Physics running natively inside the terminal.
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, Theme, THEMES
from termcanvas.game import (
    GameLoop, GameScene, Entity, Position, Velocity, CircleCollider, RectCollider
)
from textual.app import ComposeResult
from textual.containers import Vertical
from termcanvas.widgets import TitleBanner

class Ball(Entity):
    def __init__(self, x, y, vx, vy):
        super().__init__()
        self.add(Position(x, y))
        self.add(Velocity(vx, vy))
        self.add(CircleCollider(radius=1.0))

class Paddle(Entity):
    def __init__(self, x, y):
        super().__init__()
        self.add(Position(x, y))
        self.add(RectCollider(w=10, h=2))

class Brick(Entity):
    def __init__(self, x, y, w=4, h=2, color="#bd93f9"):
        super().__init__()
        self.add(Position(x, y))
        self.add(RectCollider(w=w, h=h))
        self.color = color

class BreakoutScene(GameScene):
    FPS = 60
    
    def on_start(self):
        # Build Level
        self.physics.gravity = (0, 0) # No gravity, top-down perspective simulation
        self.ball = Ball(x=40, y=30, vx=15.0, vy=-10.0)
        self.paddle = Paddle(x=40, y=45)
        self.physics.add_body(self.ball)
        self.physics.add_body(self.paddle)
        
        self.bricks = []
        for row in range(5):
            for col in range(10):
                brick = Brick(x=10 + col*6, y=5 + row*3)
                self.bricks.append(brick)
                self.physics.add_body(brick)
                
    def on_render(self) -> list:
        # Build a 50x80 buffer mapped with half-block RGB colors
        buffer = [[(13,13,22) for _ in range(80)] for _ in range(50)]
        
        # Render Paddle
        px, py = int(self.paddle.get(Position).x), int(self.paddle.get(Position).y)
        for y in range(max(0, py), min(50, py+2)):
            for x in range(max(0, px-5), min(80, px+5)):
                buffer[y][x] = (80, 250, 123)
                
        # Render Bricks
        for b in self.bricks:
            bx, by = int(b.get(Position).x), int(b.get(Position).y)
            for y in range(max(0, by), min(50, by+2)):
                for x in range(max(0, bx), min(80, bx+4)):
                    buffer[y][x] = (189, 147, 249)
                    
        # Render Ball
        bx, by = int(self.ball.get(Position).x), int(self.ball.get(Position).y)
        if 0 <= by < 50 and 0 <= bx < 80:
            buffer[by][bx] = (255, 121, 198)

        return buffer

class BreakoutApp(TermCanvasApp):
    CSS = "Screen { layout: vertical; padding: 1; }"
    def compose(self) -> ComposeResult:
        self.theme_manager.set_theme("cyberpunk")
        theme = self.theme_manager.current
        theme.bg = "#08080f"
        theme.panel_bg = "#0d0d16"
        yield TitleBanner("BREAKOUT", "Fixed-Timestep ECS Loop", theme=theme)
        yield GameLoop(scene=BreakoutScene(), render_fps=30)
        
if __name__ == "__main__":
    BreakoutApp(theme="dracula_editorial").run()
