import math
from typing import Tuple, List
from termcanvas.core.color import lerp_color, RGB, clamp_rgb

class ColorGrade:
    def __init__(self, brightness=1.0, contrast=1.0, saturation=1.0, gamma=1.0, shadows=0.0, highlights=0.0):
        self.brightness = brightness
        self.contrast = contrast
        self.saturation = saturation
        self.gamma = gamma
        self.shadows = shadows
        self.highlights = highlights

    def apply(self, rgb: RGB) -> RGB:
        r, g, b = [c / 255.0 for c in rgb]
        
        # 1. Brightness
        r *= self.brightness
        g *= self.brightness
        b *= self.brightness
        
        # 2. Gamma
        r = r ** self.gamma
        g = g ** self.gamma
        b = b ** self.gamma
        
        # 3. Contrast (S-curve)
        def contrast_adj(c, contrast):
            return 0.5 + (c - 0.5) * contrast
        r = contrast_adj(r, self.contrast)
        g = contrast_adj(g, self.contrast)
        b = contrast_adj(b, self.contrast)
        
        # 4. Saturation
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        r = luma + (r - luma) * self.saturation
        g = luma + (g - luma) * self.saturation
        b = luma + (b - luma) * self.saturation
        
        # 5. Shadows/Highlights
        if luma < 0.5:
            r += self.shadows * (1 - luma)
            g += self.shadows * (1 - luma)
            b += self.shadows * (1 - luma)
        else:
            r += self.highlights * luma
            g += self.highlights * luma
            b += self.highlights * luma

        return clamp_rgb(r * 255, g * 255, b * 255)

class LUT:
    CINEMATIC_DARK = ColorGrade(brightness=0.8, contrast=1.2, saturation=0.7, shadows=-0.1)
    NEON_SATURATED = ColorGrade(brightness=1.1, contrast=1.3, saturation=1.5, highlights=0.1)
    WARM_FILM = ColorGrade(brightness=1.0, contrast=1.1, saturation=0.9, shadows=0.05)
    COOL_TERMINAL = ColorGrade(brightness=0.9, contrast=1.0, saturation=0.8, shadows=-0.05)
