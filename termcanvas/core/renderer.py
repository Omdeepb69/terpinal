import math
import os
from enum import Enum
from typing import List, Tuple, Callable
from PIL import Image

from rich.segment import Segment
from rich.style import Style
from textual.widget import Widget
from textual.strip import Strip

from termcanvas.ui.gradient import AnimatedGradient, Gradient
from termcanvas.core.color import RGB, blend_color, clamp_rgb

# Provide classes & Enums
class Effect(Enum):
    VIGNETTE = "vignette"
    CHROMA_ABERRATION = "chroma"
    SCANLINES = "scanlines"
    BLUR = "blur"
    PIXELATE = "pixelate"
    GLOW = "glow"
    CRT = "crt"
    NOISE = "noise"

def load_png_frames(folder_path, size=None) -> List[List[List[RGB]]]:
    frames = []
    if not os.path.exists(folder_path): return [[[ (0,0,0) ]]]
    files = sorted([f for f in os.listdir(folder_path) if f.endswith('.png')])
    for file in files:
        img = Image.open(os.path.join(folder_path, file)).convert("RGB")
        if size: img = img.resize(size, Image.NEAREST)
        w, h = img.size
        # Read as list of lists of RGB
        px = list(img.getdata())
        frame = [px[i*w:(i+1)*w] for i in range(h)]
        frames.append(frame)
    return frames

class Transition(Enum):
    FADE = "fade"

class PixelCanvas(Widget):
    """A high-performance frame-buffer backed pixel widget utilizing TrueColor."""
    DEFAULT_CSS = "PixelCanvas { height: 1fr; width: 1fr; }"

    def __init__(self, frames: List[List[List[RGB]]] = None, fps: float = 15, effects: List[Effect] = None, bg_color="#000000", **kwargs):
        super().__init__(**kwargs)
        self.frames = frames or []
        self.fps = fps
        self.effects = effects or []
        self.effect_params = kwargs.get("effect_params", {})
        
        # Enforce no ugly defaults; NOISE max 0.06, SCANLINES max 0.12
        self._validate_effects()
        
        self.bg_hex = bg_color
        
        self.fg_gradient: AnimatedGradient = None
        self.bg_gradient: AnimatedGradient = None
        self.overlay_color: RGB = None
        self.overlay_alpha: float = 0.25
        self.overlay_mode: str = "additive"
        
        self._current_frame_idx = 0
        self.time_t = 0.0

    def set_fg_gradient(self, grad: AnimatedGradient):
        self.fg_gradient = grad

    def set_bg_gradient(self, grad: AnimatedGradient):
        self.bg_gradient = grad

    def _validate_effects(self):
        limits = {
            Effect.SCANLINES: 0.12,
            Effect.NOISE: 0.06,
            Effect.CHROMA_ABERRATION: 2,
            Effect.VIGNETTE: 0.7,
            Effect.BLUR: 2,
            Effect.GLOW: 0.3
        }
        for effect, value in self.effect_params.items():
            if effect in limits and value > limits[effect]:
                raise ValueError(f"Effect {effect.value} strength {value} exceeds maximum allowed {limits[effect]}")

    def on_mount(self):
        self._timer = self.set_interval(1.0 / self.fps, self._tick)

    def _tick(self):
        self.time_t += 1.0 / self.fps
        if self.frames:
            self._current_frame_idx = (self._current_frame_idx + 1) % len(self.frames)
        self.refresh()
        
    def _apply_effects(self, frame: List[List[RGB]]) -> List[List[RGB]]:
        h = len(frame)
        w = len(frame[0]) if h > 0 else 0
        if w == 0: return frame

        out = [[c for c in row] for row in frame]

        for effect in self.effects:
            if effect == Effect.VIGNETTE:
                strength = self.effect_params.get(Effect.VIGNETTE, 0.35)
                cx, cy = w/2, h/2
                max_d = math.sqrt(cx**2 + cy**2)
                for y in range(h):
                    for x in range(w):
                        d = math.sqrt((x-cx)**2 + (y-cy)**2)
                        factor = 1.0 - (d / max_d) * strength
                        out[y][x] = clamp_rgb(out[y][x][0]*factor, out[y][x][1]*factor, out[y][x][2]*factor)

            elif effect == Effect.SCANLINES:
                strength = self.effect_params.get(Effect.SCANLINES, 0.1)
                for y in range(h):
                    if y % 2 == 0:
                        for x in range(w):
                            out[y][x] = clamp_rgb(out[y][x][0]*(1-strength), out[y][x][1]*(1-strength), out[y][x][2]*(1-strength))

            elif effect == Effect.CHROMA_ABERRATION:
                offset = 1 # Max 1px
                temp = [[c for c in r] for r in out]
                for y in range(h):
                    for x in range(w):
                        xl = max(0, x - offset)
                        xr = min(w - 1, x + offset)
                        out[y][x] = (temp[y][xl][0], temp[y][x][1], temp[y][xr][2])

        return out

    def render_line(self, y: int) -> Strip:
        h = self.size.height * 2
        w = self.size.width
        if w == 0 or h == 0 or not self.frames: return Strip([])

        frame_id = min(self._current_frame_idx, len(self.frames) - 1)
        source = self.frames[frame_id]
        sh, sw = len(source), len(source[0]) if len(source)>0 else 0
        if sw == 0: return Strip([])

        py1 = int((y * 2 / h) * sh)
        py2 = int(((y*2 + 1) / h) * sh)
        py1 = min(py1, sh-1)
        py2 = min(py2, sh-1)

        # Apply compositing for these two rows
        s1 = source[py1]
        s2 = source[py2]
        
        # Sub-cell Antialiasing Logic mapping
        segments = []
        for x in range(w):
            px = int((x / w) * sw)
            px = min(px, sw-1)
            
            c1 = s1[px]
            c2 = s2[px]

            # Fg gradient applies
            if self.fg_gradient:
                grad_c = self.fg_gradient.base.sample(py1, px, sh, sw) # naive call for speed
                # multiply
                c1 = blend_color(c1, grad_c, 0.5, "multiply")
                c2 = blend_color(c2, grad_c, 0.5, "multiply")
                
            # Anti-aliasing threshold
            brightness1 = sum(c1)
            brightness2 = sum(c2)
            if abs(brightness1 - brightness2) < 20 * 3:
                # Blend toward center
                c_avg = ((c1[0]+c2[0])//2, (c1[1]+c2[1])//2, (c1[2]+c2[2])//2)
                c1 = blend_color(c1, c_avg, 0.2, "normal")
                c2 = blend_color(c2, c_avg, 0.2, "normal")

            style_str = f"#{c1[0]:02x}{c1[1]:02x}{c1[2]:02x} on #{c2[0]:02x}{c2[1]:02x}{c2[2]:02x}"
            segments.append(Segment("▀", Style.parse(style_str)))

        return Strip(segments)
