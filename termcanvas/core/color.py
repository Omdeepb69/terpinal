import math
import random
from typing import Tuple

RGB = Tuple[int, int, int]

def hex_to_rgb(hex_str: str) -> RGB:
    hex_str = hex_str.lstrip('#')
    return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))

def hsv_to_rgb(h: float, s: float, v: float) -> RGB:
    i = math.floor(h * 6)
    f = h * 6 - i
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)
    r, g, b = [
        (v, t, p), (q, v, p), (p, v, t),
        (p, q, v), (t, p, v), (v, p, q)
    ][int(i % 6)]
    return (int(r * 255), int(g * 255), int(b * 255))

def rgb_to_lab(r: int, g: int, b: int) -> Tuple[float, float, float]:
    r_f, g_f, b_f = r/255.0, g/255.0, b/255.0
    
    r_f = ((r_f + 0.055)/1.055)**2.4 if r_f > 0.04045 else r_f / 12.92
    g_f = ((g_f + 0.055)/1.055)**2.4 if g_f > 0.04045 else g_f / 12.92
    b_f = ((b_f + 0.055)/1.055)**2.4 if b_f > 0.04045 else b_f / 12.92
    
    # sRGB to XYZ
    x = (r_f * 0.4124 + g_f * 0.3576 + b_f * 0.1805) * 100
    y = (r_f * 0.2126 + g_f * 0.7152 + b_f * 0.0722) * 100
    z = (r_f * 0.0193 + g_f * 0.1192 + b_f * 0.9505) * 100
    
    # XYZ to LAB
    x /= 95.047
    y /= 100.000
    z /= 108.883
    
    def f(t): return t**(1/3) if t > 0.008856 else (7.787 * t) + (16 / 116)
    
    l = (116 * f(y)) - 16
    a = 500 * (f(x) - f(y))
    b_lab = 200 * (f(y) - f(z))
    return l, a, b_lab

def lab_to_rgb(l: float, a: float, b_lab: float) -> RGB:
    y = (l + 16) / 116
    x = a / 500 + y
    z = y - b_lab / 200
    
    def inv_f(t): return t**3 if t**3 > 0.008856 else (t - 16/116) / 7.787
    
    x = 95.047 * inv_f(x)
    y = 100.000 * inv_f(y)
    z = 108.883 * inv_f(z)
    
    x /= 100
    y /= 100
    z /= 100
    
    r = x * 3.2406 + y * -1.5372 + z * -0.4986
    g = x * -0.9689 + y * 1.8758 + z * 0.0415
    b = x * 0.0557 + y * -0.2040 + z * 1.0570
    
    def srgb(c): return max(0, min(1, 1.055*c**(1/2.4) - 0.055 if c > 0.0031308 else 12.92*c))
    
    return (int(srgb(r)*255), int(srgb(g)*255), int(srgb(b)*255))

def lerp_color(c1: RGB, c2: RGB, t: float) -> RGB:
    l1, a1, b1 = rgb_to_lab(*c1)
    l2, a2, b2 = rgb_to_lab(*c2)
    return lab_to_rgb(l1 + (l2-l1)*t, a1 + (a2-a1)*t, b1 + (b2-b1)*t)

def blend_color(bottom: RGB, top: RGB, alpha: float, mode="normal") -> RGB:
    if mode == "additive":
        return clamp_rgb(bottom[0] + top[0]*alpha, bottom[1] + top[1]*alpha, bottom[2] + top[2]*alpha)
    elif mode == "multiply":
        # Fake multiply
        return clamp_rgb(bottom[0] * (top[0]/255) * alpha, bottom[1] * (top[1]/255) * alpha, bottom[2] * (top[2]/255) * alpha)
    return (int(bottom[0] * (1-alpha) + top[0] * alpha),
            int(bottom[1] * (1-alpha) + top[1] * alpha),
            int(bottom[2] * (1-alpha) + top[2] * alpha))

def clamp_rgb(r, g, b) -> RGB:
    return (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))

def noise(seed: int, x: float, y: float) -> float:
    random.seed(seed + int(x*100) + int(y*10000))
    return random.random()
