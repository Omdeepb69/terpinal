"""Gradient generators for TermCanvas."""
from __future__ import annotations
import math
import colorsys
from enum import Enum
from termcanvas.core.color import lerp_color, hsv_to_rgb, noise, RGB


class GradientDirection(Enum):
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    DIAGONAL_TL = "diagonal_tl"
    DIAGONAL_TR = "diagonal_tr"
    RADIAL = "radial"
    CONIC = "conic"
    DIAMOND = "diamond"
    SPIRAL = "spiral"


class Gradient:
    """
    Multi-stop gradient. Supports 8 directions, noise, and repeat.

    Usage:
        g = Gradient([(0, "#ff0000"), (1, "#0000ff")], direction=GradientDirection.RADIAL)
        color = g.sample(row, col, height, width)
        frame = g.render_frame(40, 80)
    """

    def __init__(
        self,
        stops: list[tuple[float, str | RGB]],
        direction: GradientDirection = GradientDirection.HORIZONTAL,
        repeat: bool = False,
        noise_amount: float = 0.0,
        noise_seed: int = 42,
        center: tuple[float, float] = (0.5, 0.5),
    ):
        from termcanvas.core.color import hex_to_rgb
        self.stops: list[tuple[float, RGB]] = []
        for pos, color in stops:
            if isinstance(color, str):
                color = hex_to_rgb(color)
            self.stops.append((pos, color))
        self.stops.sort(key=lambda s: s[0])
        self.direction = direction
        self.repeat = repeat
        self.noise_amount = noise_amount
        self.noise_seed = noise_seed
        self.center = center

    def _sample_stops(self, t: float) -> RGB:
        if self.repeat:
            t = t % 1.0
        t = max(0.0, min(1.0, t))
        if t <= self.stops[0][0]:
            return self.stops[0][1]
        if t >= self.stops[-1][0]:
            return self.stops[-1][1]
        for i in range(len(self.stops) - 1):
            p0, c0 = self.stops[i]
            p1, c1 = self.stops[i + 1]
            if p0 <= t <= p1:
                local_t = (t - p0) / (p1 - p0) if p1 != p0 else 0
                return lerp_color(c0, c1, local_t)
        return self.stops[-1][1]

    def _position(self, row: int, col: int, height: int, width: int) -> float:
        ny = row / max(height - 1, 1)
        nx = col / max(width - 1, 1)
        cy, cx = self.center
        d = self.direction
        if d == GradientDirection.HORIZONTAL:
            return nx
        elif d == GradientDirection.VERTICAL:
            return ny
        elif d == GradientDirection.DIAGONAL_TL:
            return (nx + ny) / 2
        elif d == GradientDirection.DIAGONAL_TR:
            return (nx + (1 - ny)) / 2
        elif d == GradientDirection.RADIAL:
            dx, dy = (nx - cx) * 2, (ny - cy) * 2
            return min(1.0, math.sqrt(dx * dx + dy * dy))
        elif d == GradientDirection.CONIC:
            dx, dy = nx - cx, ny - cy
            return (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
        elif d == GradientDirection.DIAMOND:
            dx, dy = abs(nx - cx), abs(ny - cy)
            return min(1.0, (dx + dy))
        elif d == GradientDirection.SPIRAL:
            dx, dy = nx - cx, ny - cy
            r = math.sqrt(dx * dx + dy * dy)
            a = (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
            return (r + a * 0.3) % 1.0
        return nx

    def sample(self, row: int, col: int, height: int, width: int) -> RGB:
        t = self._position(row, col, height, width)
        rgb = self._sample_stops(t)
        if self.noise_amount > 0:
            n = noise(self.noise_seed, col, row) * self.noise_amount
            from termcanvas.core.color import clamp_rgb
            rgb = clamp_rgb(rgb[0] + (n - 0.5) * 60, rgb[1] + (n - 0.5) * 60, rgb[2] + (n - 0.5) * 60)
        return rgb

    def render_frame(self, height: int, width: int) -> list[list[RGB]]:
        return [[self.sample(row, col, height, width) for col in range(width)] for row in range(height)]

    # ---- Presets ----
    @classmethod
    def sunset(cls) -> "Gradient":
        return cls([(0.0, "#0f0c29"), (0.3, "#302b63"), (0.6, "#ff6a00"), (0.85, "#ee0979"), (1.0, "#ffecd2")], direction=GradientDirection.VERTICAL)

    @classmethod
    def ocean(cls) -> "Gradient":
        return cls([(0.0, "#0052d4"), (0.5, "#4364f7"), (1.0, "#6fb1fc")], direction=GradientDirection.DIAGONAL_TL)

    @classmethod
    def neon(cls) -> "Gradient":
        return cls([(0.0, "#f953c6"), (0.5, "#b91d73"), (1.0, "#00c6ff")], direction=GradientDirection.CONIC)

    @classmethod
    def forest(cls) -> "Gradient":
        return cls([(0.0, "#0f3443"), (0.5, "#34e89e"), (1.0, "#6dd5ed")], direction=GradientDirection.RADIAL)

    @classmethod
    def fire(cls) -> "Gradient":
        return cls([(0.0, "#000000"), (0.3, "#7f0000"), (0.6, "#ff4500"), (0.85, "#ff8c00"), (1.0, "#ffffe0")], direction=GradientDirection.VERTICAL, noise_amount=0.15)

    @classmethod
    def aurora(cls) -> "Gradient":
        return cls([(0.0, "#000428"), (0.25, "#004e92"), (0.5, "#00b09b"), (0.75, "#96c93d"), (1.0, "#000428")], direction=GradientDirection.DIAGONAL_TL)

    @classmethod
    def synthwave(cls) -> "Gradient":
        return cls([(0.0, "#2b0035"), (0.4, "#7303c0"), (0.7, "#ec38bc"), (1.0, "#fdeff9")], direction=GradientDirection.VERTICAL)

    @classmethod
    def ice(cls) -> "Gradient":
        return cls([(0.0, "#a8edea"), (1.0, "#fed6e3")], direction=GradientDirection.DIAGONAL_TR)


class AnimatedGradient:
    """Gradient that animates hue / position over time. Call get_frame(t, h, w)."""

    def __init__(self, base_gradient: Gradient, hue_shift_speed: float = 0.01, position_shift_speed: float = 0.0):
        self.base = base_gradient
        self.hue_speed = hue_shift_speed
        self.pos_speed = position_shift_speed

    def get_frame(self, t: float, height: int, width: int) -> list[list[RGB]]:
        hue_offset = t * self.hue_speed
        frame = []
        for row in range(height):
            line = []
            for col in range(width):
                pos = self.base._position(row, col, height, width)
                pos_shifted = (pos + t * self.pos_speed) % 1.0
                rgb = self.base._sample_stops(pos_shifted)
                r, g, b = (c / 255 for c in rgb)
                h, s, v = colorsys.rgb_to_hsv(r, g, b)
                h = (h + hue_offset) % 1.0
                r2, g2, b2 = colorsys.hsv_to_rgb(h, s, v)
                line.append((int(r2 * 255), int(g2 * 255), int(b2 * 255)))
            frame.append(line)
        return frame
