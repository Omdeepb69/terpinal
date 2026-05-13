import random
import math
import numpy as np
from typing import List, Tuple
from .fonts import PixelFont
from ..game.physics import Body, Constraint

class ParticleText:
    def __init__(self, world, font: PixelFont):
        self.world = world
        self.font = font
        self.bodies: List[Body] = []
        # NumPy arrays for fast physics
        self.pos = None # (N, 2)
        self.vel = None # (N, 2)
        self.targets = None # (N, 2)
        self.active = False

    def assemble(self, text: str, x: int, y: int):
        # 1. Render text to pixels
        pixels = self.font.render_text(text, (255, 255, 255))
        
        # 2. Extract active pixels
        y_coords, x_coords = np.where(pixels[:, :, 3] > 0)
        self.targets = np.stack([x_coords + x, y_coords + y], axis=1).astype(float)
        
        n = len(self.targets)
        # 3. Create particles at random starting positions
        self.pos = np.random.rand(n, 2)
        self.pos[:, 0] *= self.world.width
        self.pos[:, 1] *= self.world.height
        self.vel = np.zeros((n, 2))
        self.active = True
        self.bodies = [] # Clear previous

    def update(self, dt: float):
        if not self.active: return
        
        # Vectorized spring force
        # F = k * dx - c * v
        dx = self.targets - self.pos
        stiffness = 100.0
        damping = 5.0
        
        accel = dx * stiffness - self.vel * damping
        self.vel += accel * dt
        self.pos += self.vel * dt

    def render(self, buf, color: Tuple[int, int, int]):
        if not self.active: return
        
        # Vectorized pixel drawing
        # Clip to screen
        px = self.pos[:, 0].astype(int)
        py = self.pos[:, 1].astype(int)
        
        mask = (px >= 0) & (px < buf.width) & (py >= 0) & (py < buf.height)
        buf.pixels[py[mask], px[mask]] = color
            
    def disassemble(self):
        self.active = False
        # If we want them to become real physics bodies now:
        for i in range(len(self.pos)):
            p = self.world.add_body(Body.circle(self.pos[i, 0], self.pos[i, 1], radius=0.4))
            p.apply_impulse(random.uniform(-30, 30), random.uniform(-30, 30))
            self.bodies.append(p)
