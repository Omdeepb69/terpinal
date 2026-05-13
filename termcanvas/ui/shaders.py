import numpy as np
import math
from typing import List, Tuple

class Shader:
    def __init__(self, func=None):
        self.func = func

    def vectorized(self, pixels: np.ndarray, t: float):
        if self.func:
            self.func(pixels, t)

def vignette(pixels: np.ndarray, t: float, strength: float = 0.5):
    h, w, _ = pixels.shape
    y, x = np.ogrid[:h, :w]
    cx, cy = w / 2, h / 2
    
    # Distance from center normalized to 0-1
    dist = np.sqrt(((x - cx) / cx)**2 + ((y - cy) / cy)**2)
    # Vignette mask
    mask = 1.0 - (dist * strength)
    mask = np.clip(mask, 0, 1)
    
    pixels[:] = (pixels * mask[:, :, np.newaxis]).astype(np.uint8)

def chromatic_aberration(pixels: np.ndarray, t: float, amount: int = 1):
    h, w, _ = pixels.shape
    new_pixels = pixels.copy()
    
    # Shift R and B channels
    if amount > 0:
        new_pixels[:, amount:, 0] = pixels[:, :-amount, 0] # Shift Red left
        new_pixels[:, :-amount, 2] = pixels[:, amount:, 2] # Shift Blue right
    
    pixels[:] = new_pixels

def scanlines(pixels: np.ndarray, t: float, strength: float = 0.1):
    h, w, _ = pixels.shape
    # Create horizontal dark lines
    pixels[::2, :, :] = (pixels[::2, :, :] * (1.0 - strength)).astype(np.uint8)

def neon_glow(pixels: np.ndarray, t: float, pulse_speed: float = 2.0):
    # Simple pulse for now (complex glow needs convolution)
    pulse = (math.sin(t * pulse_speed) + 1) / 2 * 0.2 + 0.9
    pixels[:] = np.clip(pixels * pulse, 0, 255).astype(np.uint8)

def noise(pixels: np.ndarray, t: float, strength: float = 0.05):
    h, w, _ = pixels.shape
    noise_vals = np.random.randint(-int(255*strength), int(255*strength), (h, w, 3))
    pixels[:] = np.clip(pixels.astype(np.int16) + noise_vals, 0, 255).astype(np.uint8)

class BuiltInShader(Shader):
    def __init__(self, name: str, **kwargs):
        self.name = name
        self.kwargs = kwargs
        
    def vectorized(self, pixels: np.ndarray, t: float):
        if self.name == "vignette":
            vignette(pixels, t, **self.kwargs)
        elif self.name == "chromatic_aberration":
            chromatic_aberration(pixels, t, **self.kwargs)
        elif self.name == "scanlines":
            scanlines(pixels, t, **self.kwargs)
        elif self.name == "neon_glow":
            neon_glow(pixels, t, **self.kwargs)
        elif self.name == "noise":
            noise(pixels, t, **self.kwargs)
