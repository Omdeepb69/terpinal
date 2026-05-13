"""Procedural frame generators for TermCanvas. No Pillow required."""
from __future__ import annotations
import math
from .color_utils import hsv_to_rgb, lerp_color, noise, RGB

Frame = list[list[RGB]]


def make_plasma(n: int = 12, w: int = 60, h: int = 36) -> list[Frame]:
    """Plasma wave animation."""
    frames = []
    for f in range(n):
        t = f / n * 2 * math.pi
        frame = []
        for row in range(h):
            line = []
            for col in range(w):
                v = (
                    math.sin(col / 6.0 + t) +
                    math.sin(row / 4.0 + t * 0.7) +
                    math.sin((col + row) / 8.0 + t * 1.3) +
                    math.sin(math.sqrt(col * col + row * row) / 6.0 + t)
                ) / 4.0
                line.append(hsv_to_rgb((v + 1) / 2, 1.0, 0.9))
            frame.append(line)
        frames.append(frame)
    return frames


def make_circle_pulse(n: int = 12, w: int = 60, h: int = 36) -> list[Frame]:
    """Pulsing colored circle animation."""
    frames = []
    for f in range(n):
        t = f / n
        frame = []
        for row in range(h):
            line = []
            for col in range(w):
                cx, cy = w / 2, h / 2
                dx, dy = col - cx, (row - cy) * 1.5
                r = math.sqrt(dx * dx + dy * dy)
                radius = h * 0.35 + h * 0.1 * math.sin(2 * math.pi * t)
                if r < radius:
                    hue = (t + r / (h * 1.5)) % 1.0
                    line.append(hsv_to_rgb(hue, 0.9, 1.0))
                else:
                    line.append((8, 8, 18))
            frame.append(line)
        frames.append(frame)
    return frames


def make_starfield(n: int = 12, w: int = 60, h: int = 36, num_stars: int = 120) -> list[Frame]:
    """Moving starfield zoom animation."""
    import random
    rng = random.Random(42)
    stars = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.01, 1.0)) for _ in range(num_stars)]
    frames = []
    for f in range(n):
        t = f / n
        frame = [[(0, 0, 8)] * w for _ in range(h)]
        for i, (sx, sy, sz) in enumerate(stars):
            new_z = ((sz - t * 0.15) % 1.0) or 0.01
            stars[i] = (sx, sy, new_z)
            px = int((sx / new_z + 1) / 2 * w)
            py = int((sy / new_z + 1) / 2 * h)
            bv = int((1.0 - new_z) * 255)
            if 0 <= px < w and 0 <= py < h:
                frame[py][px] = (bv, bv, bv)
        frames.append(frame)
    return frames


def make_fire(n: int = 12, w: int = 60, h: int = 36) -> list[Frame]:
    """Cellular automaton fire simulation."""
    FIRE_COLORS = [
        (0, 0, 0), (20, 0, 0), (60, 0, 0), (120, 0, 0),
        (180, 20, 0), (220, 60, 0), (255, 100, 0),
        (255, 160, 20), (255, 220, 80), (255, 255, 180), (255, 255, 255),
    ]
    import random
    rng = random.Random(99)
    buf = [[0] * w for _ in range(h)]
    frames = []
    for _ in range(n):
        for col in range(w):
            buf[h - 1][col] = len(FIRE_COLORS) - 1
        new_buf = [row[:] for row in buf]
        for row in range(h - 1):
            for col in range(w):
                decay = rng.randint(0, 2)
                src_r = min(h - 1, row + 1)
                src_c = max(0, min(w - 1, col + rng.randint(-1, 1)))
                new_buf[row][col] = max(0, buf[src_r][src_c] - decay)
        buf = new_buf
        frame = [[FIRE_COLORS[min(len(FIRE_COLORS) - 1, buf[row][col])] for col in range(w)] for row in range(h)]
        frames.append(frame)
    return frames


def make_matrix_rain(n: int = 12, w: int = 60, h: int = 36) -> list[Frame]:
    """Matrix digital rain effect."""
    import random
    rng = random.Random(7)
    drops = [rng.randint(0, h) for _ in range(w)]
    frames = []
    for _ in range(n):
        frame = [[(0, 8, 0)] * w for _ in range(h)]
        for col in range(w):
            dy = drops[col]
            for trail in range(min(12, dy)):
                row = dy - trail - 1
                if 0 <= row < h:
                    bv = int(200 * (1.0 - trail / 12.0))
                    frame[row][col] = (0, bv, 0)
            if 0 <= dy < h:
                frame[dy][col] = (180, 255, 180)
            drops[col] = (dy + rng.randint(1, 2)) % (h + 10)
        frames.append(frame)
    return frames


def make_gradient_wipe(n: int = 12, w: int = 60, h: int = 36) -> list[Frame]:
    """Cycling gradient preset frames."""
    from .gradient import Gradient
    presets = [Gradient.sunset(), Gradient.ocean(), Gradient.neon(),
               Gradient.fire(), Gradient.aurora(), Gradient.synthwave()]
    frames = []
    for f in range(n):
        frames.append(presets[f % len(presets)].render_frame(h, w))
    return frames


def make_tunnel(n: int = 12, w: int = 60, h: int = 36) -> list[Frame]:
    """Infinite tunnel zoom animation."""
    frames = []
    for f in range(n):
        t = f / n
        frame = []
        for row in range(h):
            line = []
            for col in range(w):
                dx = (col / w - 0.5) * 2
                dy = (row / h - 0.5) * 2
                dist = math.sqrt(dx * dx + dy * dy) + 0.001
                angle = math.atan2(dy, dx) / (2 * math.pi)
                tunnel_t = (1 / dist + t * 2) % 1.0
                stripe = int(tunnel_t * 8) % 2
                hue = (angle + t * 0.5) % 1.0
                line.append(hsv_to_rgb(hue, 0.9, 0.8 if stripe else 0.4))
            frame.append(line)
        frames.append(frame)
    return frames


GENERATORS: dict[str, callable] = {
    "plasma": make_plasma,
    "circle_pulse": make_circle_pulse,
    "starfield": make_starfield,
    "fire": make_fire,
    "matrix_rain": make_matrix_rain,
    "gradient_wipe": make_gradient_wipe,
    "tunnel": make_tunnel,
}
