#!/usr/bin/env python3
"""
Example 7: Snake Game
Proves: Real-time game loop via set_interval, pixel rendering, inputs
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import random
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from termcanvas import TermCanvasApp, TitleBanner, PixelCanvas

class SnakeGameApp(TermCanvasApp):
    BINDINGS = [
        *TermCanvasApp.BINDINGS,
        Binding("w", "up", "Up"), Binding("s", "down", "Down"),
        Binding("a", "left", "Left"), Binding("d", "right", "Right"),
    ]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.w, self.h = 40, 20
        self.snake = [(10, 10), (10, 11), (10, 12)]
        self.d = (0, -1)
        self.food = self._spawn_food()
        self.dead = False

    def _spawn_food(self):
        while True:
            f = (random.randint(0, self.w-1), random.randint(0, self.h-1))
            if f not in self.snake: return f

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("SNAKE", "WASD to move", theme=theme)
        
        self.canvas = PixelCanvas(frames=[self._draw()], fps=1)
        self.register_canvas(self.canvas)
        
        with Vertical():
            yield self.canvas

    def on_mount(self):
        super().on_mount()
        self.game_loop = self.set_interval(0.1, self.tick)

    def action_up(self): self.d = (0, -1) if self.d != (0, 1) else self.d
    def action_down(self): self.d = (0, 1) if self.d != (0, -1) else self.d
    def action_left(self): self.d = (-1, 0) if self.d != (1, 0) else self.d
    def action_right(self): self.d = (1, 0) if self.d != (-1, 0) else self.d

    def tick(self):
        if self.dead: return
        head = self.snake[0]
        nxt = (head[0] + self.d[0], head[1] + self.d[1])
        
        if not (0 <= nxt[0] < self.w and 0 <= nxt[1] < self.h) or nxt in self.snake:
            self.dead = True
            self.notify_user("Game Over!", level="error")
            return
            
        self.snake.insert(0, nxt)
        if nxt == self.food:
            self.food = self._spawn_food()
        else:
            self.snake.pop()
            
        self.canvas.frames = [self._draw()]
        self.canvas.refresh()

    def _draw(self):
        frame = [[(0, 0, 0) for _ in range(self.w)] for _ in range(self.h)]
        for x, y in self.snake:
            frame[y][x] = (0, 255, 0)
        fx, fy = self.food
        frame[fy][fx] = (255, 0, 0)
        return frame

if __name__ == "__main__":
    SnakeGameApp(theme="terminal_classic").run()
