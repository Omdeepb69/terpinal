#!/usr/bin/env python3
"""
TermCanvas Showcase Game 3: Platformer Prototype
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp
from termcanvas.game import GameLoop, GameScene, Entity, Position, Velocity, RectCollider
from textual.app import ComposeResult
from termcanvas.widgets import TitleBanner

class Player(Entity):
    def __init__(self, x, y):
        super().__init__()
        self.add(Position(x, y))
        self.add(Velocity(0, 0))
        self.add(RectCollider(w=4, h=6))

class Platform(Entity):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.add(Position(x, y))
        self.add(RectCollider(w=w, h=h))

class PlatformerScene(GameScene):
    FPS = 60
    
    def on_start(self):
        self.player = Player(x=10, y=10)
        self.platforms = [
            Platform(x=0, y=40, w=80, h=10),    # Floor
            Platform(x=30, y=30, w=15, h=2),    # Jump pad 1
            Platform(x=55, y=20, w=15, h=2)     # Jump pad 2
        ]
        
    def on_update(self, dt: float):
        # Apply Gravity
        vel = self.player.get(Velocity)
        pos = self.player.get(Position)
        vel.vy += 30.0 * dt
        
        # Move X (Auto-scroll right simulation)
        vel.vx = 15.0
        
        pos.x += vel.vx * dt
        pos.y += vel.vy * dt
        
        if pos.x > 80: pos.x = 0 # loop screen
        
        # Simple AABB Collision against platforms
        pw, ph = self.player.get(RectCollider).w, self.player.get(RectCollider).h
        for plat in self.platforms:
            px, py = plat.get(Position).x, plat.get(Position).y
            pw_plat, ph_plat = plat.get(RectCollider).w, plat.get(RectCollider).h
            
            if (pos.x < px + pw_plat and pos.x + pw > px and 
                pos.y < py + ph_plat and pos.y + ph > py):
                # Hit floor
                if vel.vy > 0: 
                    pos.y = py - ph
                    vel.vy = -25.0 # Auto bounce / jump!
                    
    def on_render(self) -> list:
        buffer = [[(15, 20, 30) for _ in range(80)] for _ in range(50)]
        
        # Render Platforms (Teal)
        for plat in self.platforms:
            px, py = int(plat.get(Position).x), int(plat.get(Position).y)
            pw, ph = int(plat.get(RectCollider).w), int(plat.get(RectCollider).h)
            for y in range(max(0, py), min(50, py+ph)):
                for x in range(max(0, px), min(80, px+pw)):
                    buffer[y][x] = (80, 250, 200)

        # Render Player (Pink)
        px, py = int(self.player.get(Position).x), int(self.player.get(Position).y)
        pw, ph = int(self.player.get(RectCollider).w), int(self.player.get(RectCollider).h)
        for y in range(max(0, py), min(50, py+ph)):
            for x in range(max(0, px), min(80, px+pw)):
                buffer[y][x] = (255, 121, 198)
                
        return buffer

class PlatformerApp(TermCanvasApp):
    CSS = "Screen { layout: vertical; padding: 1; }"
    def compose(self) -> ComposeResult:
        self.theme_manager.set_theme("cyberpunk")
        theme = self.theme_manager.current
        theme.bg = "#0f141e"
        yield TitleBanner("PLATFORMER", "AABB Collision & Jumping", theme=theme)
        yield GameLoop(scene=PlatformerScene(), render_fps=30)
        
if __name__ == "__main__":
    PlatformerApp().run()
