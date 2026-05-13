#!/usr/bin/env python3
import sys, os, math, time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.game.physics import Body, Constraint
from termcanvas.game.render import DrawBuffer

class ClothScene(GameScene):
    def on_start(self):
        self.physics.gravity = (0, 30.0)
        self.physics.damping = 0.98
        self.physics.substeps = 10
        
        w, h = 80, 50
        cols, rows = 15, 12
        spacing = 3
        start_x = (w - (cols * spacing)) / 2
        start_y = 5
        
        self.nodes = []
        for r in range(rows):
            row_nodes = []
            for c in range(cols):
                is_static = (r == 0) # Pin top row
                node = self.spawn.circle(start_x + c * spacing, start_y + r * spacing, 0.5).with_mass(1.0).with_static(is_static).get()
                row_nodes.append(node)
            self.nodes.append(row_nodes)
            
        # Connect constraints
        self.cloth_constraints = []
        for r in range(rows):
            for c in range(cols):
                # Horizontal
                if c < cols - 1:
                    cons = self.physics.add_constraint(Constraint.distance(
                        self.nodes[r][c], self.nodes[r][c+1], length=spacing
                    ))
                    self.cloth_constraints.append(cons)
                # Vertical
                if r < rows - 1:
                    cons = self.physics.add_constraint(Constraint.distance(
                        self.nodes[r][c], self.nodes[r+1][c], length=spacing
                    ))
                    self.cloth_constraints.append(cons)
                # Diagonal (Shear)
                if r < rows - 1 and c < cols - 1:
                    cons = self.physics.add_constraint(Constraint.distance(
                        self.nodes[r][c], self.nodes[r+1][c+1], length=spacing * 1.414
                    ))
                    self.cloth_constraints.append(cons)

    def on_update(self, dt: float):
        t = time.time()
        # Apply wind
        for r_nodes in self.nodes:
            for node in r_nodes:
                if not node.static:
                    wind = math.sin(t * 2 + node.position[1] * 0.1) * 15
                    node.apply_force(wind, 0)
                    
        # Tearing logic
        to_remove = []
        for c in self.cloth_constraints:
            dist = math.hypot(c.body_b.position[0] - c.body_a.position[0], c.body_b.position[1] - c.body_a.position[1])
            if dist > c.length * 2.5:
                to_remove.append(c)
                
        for c in to_remove:
            if c in self.physics.constraints: self.physics.constraints.remove(c)
            if c in self.cloth_constraints: self.cloth_constraints.remove(c)

    def on_render(self, buf: DrawBuffer):
        buf.clear((10, 10, 15))
        for c in self.cloth_constraints: buf.constraint(c, (60, 120, 255))
        for r_nodes in self.nodes:
            for node in r_nodes:
                buf.body(node, (200, 220, 255))

class ClothApp(TermCanvasApp):
    def compose(self):
        self.theme_manager.set_theme("cyberpunk")
        yield TitleBanner("CLOTH SIMULATION", "Distance Constraints & Wind Force", theme=self.theme_manager.current)
        yield GameLoop(scene=ClothScene())

if __name__ == "__main__":
    ClothApp().run()
