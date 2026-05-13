import math
import time
from typing import Callable, List, Tuple, Union

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t

class Easing:
    @staticmethod
    def linear(t: float) -> float:
        return t

    @staticmethod
    def ease_in_quad(t: float) -> float:
        return t * t

    @staticmethod
    def ease_out_quad(t: float) -> float:
        return t * (2 - t)

    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        return 2 * t * t if t < 0.5 else -1 + (4 - 2 * t) * t

    @staticmethod
    def ease_out_cubic(t: float) -> float:
        return 1 - pow(1 - t, 3)

    @staticmethod
    def bounce(t: float) -> float:
        if t < 1 / 2.75:
            return 7.5625 * t * t
        elif t < 2 / 2.75:
            t -= 1.5 / 2.75
            return 7.5625 * t * t + 0.75
        elif t < 2.5 / 2.75:
            t -= 2.25 / 2.75
            return 7.5625 * t * t + 0.9375
        else:
            t -= 2.625 / 2.75
            return 7.5625 * t * t + 0.984375

    @staticmethod
    def elastic(t: float) -> float:
        if t == 0: return 0
        if t == 1: return 1
        return pow(2, -10 * t) * math.sin((t - 0.075) * (2 * math.pi) / 0.3) + 1

class Animation:
    def __init__(self, duration: float = 1.0, easing: Callable[[float], float] = Easing.ease_out_cubic):
        self.duration = duration
        self.easing = easing
        self.start_time = None
        self.active = False
        self.loop = False

    def start(self, loop: bool = False):
        self.start_time = time.time()
        self.active = True
        self.loop = loop

    def get_progress(self) -> float:
        if not self.active: return 0.0
        elapsed = time.time() - self.start_time
        if elapsed >= self.duration:
            if self.loop:
                self.start_time = time.time()
                return 0.0
            else:
                self.active = False
                return 1.0
        return self.easing(elapsed / self.duration)

# Text Animations
class TextAnimation:
    def update(self, t: float, buf, x: int, y: int, text_data: List[List[Tuple[int, int, int, int]]]):
        pass

class TypeWriter(TextAnimation):
    def __init__(self, speed: float = 12.0):
        self.speed = speed

    def update(self, t: float, buf, x: int, y: int, text_data: List[List[Tuple[int, int, int, int]]]):
        chars_visible = int(t * self.speed)
        # This requires knowing character boundaries, which render_text doesn't expose easily.
        # Simplification: show percentage of columns
        w = len(text_data[0])
        cols_visible = min(w, int(t * self.speed * 5)) # approx 5px per char
        for row_idx, row in enumerate(text_data):
            for col_idx, pixel in enumerate(row[:cols_visible]):
                if pixel[3] > 0:
                    buf.pixel(x + col_idx, y + row_idx, pixel[:3])

class GlitchIn(TextAnimation):
    def __init__(self, duration: float = 0.6):
        self.duration = duration

    def update(self, t: float, buf, x: int, y: int, text_data: List[List[Tuple[int, int, int, int]]]):
        import random
        progress = t / self.duration
        if progress < 0.8:
            # Noise + Jitter
            offset_x = random.randint(-2, 2)
            for row_idx, row in enumerate(text_data):
                for col_idx, pixel in enumerate(row):
                    if pixel[3] > 0:
                        if random.random() > 0.3:
                            # Color shift (Chroma)
                            r, g, b = pixel[:3]
                            if random.random() > 0.8: r = 255
                            buf.pixel(x + col_idx + offset_x, y + row_idx, (r, g, b))
        else:
            # Snap to clean
            for row_idx, row in enumerate(text_data):
                for col_idx, pixel in enumerate(row):
                    if pixel[3] > 0:
                        buf.pixel(x + col_idx, y + row_idx, pixel[:3])

class Breathe(TextAnimation):
    def __init__(self, period: float = 3.0, depth: float = 0.15):
        self.period = period
        self.depth = depth

    def update(self, t: float, buf, x: int, y: int, text_data: List[List[Tuple[int, int, int, int]]]):
        osc = math.sin(t * (2 * math.pi) / self.period)
        brightness = 1.0 - (self.depth * (osc + 1) / 2)
        for row_idx, row in enumerate(text_data):
            for col_idx, pixel in enumerate(row):
                if pixel[3] > 0:
                    r, g, b = [int(c * brightness) for c in pixel[:3]]
                    buf.pixel(x + col_idx, y + row_idx, (r, g, b))
