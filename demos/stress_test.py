#!/usr/bin/env python3
import sys, os, random, time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.join(os.path.dirname(__file__), ".."))))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.render import DrawBuffer

class StressTestScene(GameScene):
    def on_start(self):
        random.seed(1337)
        self.physics.gravity = (0, 50.0)
        self.physics.damping = 0.99
        self.physics.substeps = 2 # Optimized for performance
        self.count = 0
        self.mode = "scatter"
        self.show_telemetry = True
        
        # Initial burst
        for _ in range(50): self.spawn_ball()

    def spawn_ball(self):
        w, h = self.physics.width, self.physics.height
        if self.mode == "scatter":
            x, y = random.uniform(5, w-5), random.uniform(5, h/2)
        else: # Hell Mode: tight cluster in center
            x, y = w/2 + random.uniform(-10, 10), h/2 + random.uniform(-10, 10)
            
        self.spawn.circle(x, y, radius=1.0).with_mass(1.0).with_bounce(0.5).with_vel(random.uniform(-15, 15), 0)
        self.count += 1

    def on_update(self, dt: float):
        # Auto-culling: remove bodies that fall off bottom
        to_remove = []
        for b in self.physics.bodies:
            if b.position[1] > self.physics.height + 10:
                to_remove.append(b)
        
        for b in to_remove:
            self.physics.remove_body(b)
            self.count -= 1

        # High-performance population control
        if self.count < 1200:
            for _ in range(5): self.spawn_ball()

    def on_key(self, key: str):
        if key == "h": self.mode = "hell" if self.mode == "scatter" else "scatter"
        if key == "space":
            for _ in range(100): self.spawn_ball()

    def on_render(self, buf: DrawBuffer):
        buf.clear((5, 5, 10))
        
        # Optimization: Don't render sleeping bodies every frame (only every 10th frame if we had a cache)
        # For now, we just use the engine's built-in skip_sleeping if we want extreme speed
        for b in self.physics.bodies:
            color = (255, 100, 100) if self.mode == "hell" else (100, 200, 255)
            if b.is_sleeping:
                color = (40, 40, 60) # Dimmed
                # buf.body(b, color, skip_sleeping=True) # Could skip entirely
            buf.body(b, color)

class StressTestApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        banner = TitleBanner("PERFORMANCE TEST: 1200+ BODIES", "[H] Toggle Hell Mode | [Space] Spawn 100", theme=self.theme_manager.current)
        yield banner
        
        # We'll use the widget's own update loop to show telemetry in the banner
        self.loop = GameLoop(scene=StressTestScene())
        yield self.loop

    def on_idle(self):
        # Update the banner with live telemetry
        loop = self.loop
        self.query_one(TitleBanner).subtitle = (
            f"Bodies: {loop.scene.count} | UPS: {loop.ups} | FPS: {loop.fps} | "
            f"Phys: {loop.physics_ms:.1f}ms | Render: {loop.render_ms:.1f}ms | Skip: {loop.scene.FRAME_SKIP}"
        )

if __name__ == "__main__":
    StressTestApp().run()
