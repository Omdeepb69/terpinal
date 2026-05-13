import numpy as np
import math
import random
from typing import Tuple

class Background:
    def update(self, pixels: np.ndarray, t: float):
        pass

class GridBackground(Background):
    def __init__(self, cell_size: int = 8, color: Tuple[int, int, int] = (40, 40, 50), dot_intersections: bool = True):
        self.cell_size = cell_size
        self.color = color
        self.dot_intersections = dot_intersections

    def update(self, pixels: np.ndarray, t: float):
        h, w, _ = pixels.shape
        # Vectorized grid lines
        pixels[::self.cell_size, :] = self.color
        pixels[:, ::self.cell_size] = self.color
            
        if self.dot_intersections:
            dot_color = tuple(min(255, c + 40) for c in self.color)
            pixels[::self.cell_size, ::self.cell_size] = dot_color

class StarfieldBackground(Background):
    def __init__(self, star_count: int = 100, speed: float = 5.0):
        self.star_count = star_count
        self.speed = speed
        self.stars = None # (N, 3) array: x, y, z

    def update(self, pixels: np.ndarray, t: float):
        h, w, _ = pixels.shape
        if self.stars is None:
            self.stars = np.random.rand(self.star_count, 3)
            self.stars[:, 0] *= w
            self.stars[:, 1] *= h
            self.stars[:, 2] = self.stars[:, 2] * 2 + 1
        
        # Vectorized movement
        self.stars[:, 0] = (self.stars[:, 0] - self.speed * (1.0 / self.stars[:, 2])) % w
        
        # Extract coords and brightness
        sx = self.stars[:, 0].astype(int)
        sy = self.stars[:, 1].astype(int)
        br = (255 / self.stars[:, 2]).astype(np.uint8)
        
        # Draw (numpy doesn't have a vectorized 'pixel' but we can do this)
        # We need to handle duplicates if any, but for stars it's fine
        pixels[sy, sx] = np.stack([br, br, br], axis=1)

class CircuitBackground(Background):
    def __init__(self, color: Tuple[int, int, int] = (0, 100, 200), density: float = 0.1):
        self.color = color
        self.density = density
        self.traces = []

    def update(self, pixels: np.ndarray, t: float):
        h, w, _ = pixels.shape
        if not self.traces:
            for _ in range(int(w * h * self.density / 10)):
                x, y = random.randint(0, w-1), random.randint(0, h-1)
                length = random.randint(5, 20)
                horizontal = random.random() > 0.5
                self.traces.append((x, y, length, horizontal))

        # Still using a loop for traces but slicing is fast
        for x, y, length, horiz in self.traces:
            if horiz:
                pixels[y, x:min(w, x+length)] = self.color
                # Pulse
                offset = int(t * 20) % length
                pixels[y, min(w-1, x + offset)] = (255, 255, 255)
            else:
                pixels[y:min(h, y+length), x] = self.color
                # Pulse
                offset = int(t * 20) % length
                pixels[min(h-1, y + offset), x] = (255, 255, 255)

class NoiseBackground(Background):
    def __init__(self, color_a=(10,10,20), color_b=(40,40,80)):
        self.color_a = np.array(color_a)
        self.color_b = np.array(color_b)

    def update(self, pixels: np.ndarray, t: float):
        h, w, _ = pixels.shape
        y, x = np.ogrid[:h, :w]
        # Optimized noise math
        noise = (np.sin(x * 0.1 + t) + np.sin(y * 0.15 + t * 0.8) + 2) * 0.25
        pixels[:] = (self.color_a + (self.color_b - self.color_a) * noise[:, :, np.newaxis]).astype(np.uint8)
