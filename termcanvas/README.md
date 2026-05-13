# TermCanvas

Pixel-perfect terminal UI framework. Half-block rendering (`▀`), real gradients, 12 themes, 8 effects, frame transitions, and animated PNG playback.

## Install

```bash
pip install textual rich
pip install Pillow   # only needed for PNG frame loading
```

## Run

```bash
# No images needed — built-in generators
python demo.py

# Load your own PNG frames (sorted alphabetically = playback order)
python demo.py --frames ./demo_frames/

# Generate sample PNGs first
python generate_demo_frames.py
python demo.py --frames ./demo_frames/

# Pick a generator and theme
python demo.py --generator fire --theme matrix --fps 20

# List options
python demo.py --list-themes
python demo.py --list-generators
```

## Controls

| Key | Action |
|-----|--------|
| `t` / `T` | Next / prev theme (12 built-in) |
| `e` | Cycle effects: vignette → scanlines → CRT → glow → chroma → noise → pixelate → blur |
| `g` | Cycle gradient overlays: sunset, ocean, neon, fire, aurora, synthwave, ice, forest |
| `a` | Cycle generators: plasma, circle_pulse, starfield, fire, matrix_rain, gradient_wipe, tunnel |
| `p` | Pause / resume |
| `+` / `-` | FPS +5 / -5 |
| `[` / `]` | Vignette strength |
| `1` – `5` | Jump to frame 1–5 |
| `r` | Reset all |
| `s` | Save screenshot info |
| `?` | Help |
| `q` | Quit |

## Project Structure

```
termcanvas/
├── termcanvas/
│   ├── __init__.py        public API
│   ├── pixel_canvas.py    PixelCanvas widget (half-block renderer, effects, transitions)
│   ├── gradient.py        Gradient + AnimatedGradient (8 directions, 8 presets)
│   ├── theme.py           12 built-in themes + ThemeManager
│   ├── generators.py      7 procedural generators (no Pillow needed)
│   ├── widgets.py         StatusBar, TitleBanner, ProgressBar, FPSCounter, Notification, LayerStack
│   ├── compositor.py      TermCanvasApp base class
│   └── color_utils.py     Color math: lerp, hsv, blend, noise, clamp
├── demo.py                Full demo app
├── generate_demo_frames.py  Create sample PNGs
├── requirements.txt
└── README.md
```

## The Half-Block Trick

```
▀  (U+2580 UPPER HALF BLOCK)
   Top half  → foreground color  = pixel row N
   Bot half  → background color  = pixel row N+1
   Result    → 2 pixels per terminal cell → doubled vertical resolution
```

## Quick Code Examples

### Minimal animation
```python
from textual.app import App, ComposeResult
from termcanvas import PixelCanvas
from termcanvas.generators import make_plasma

class MyApp(App):
    def compose(self) -> ComposeResult:
        yield PixelCanvas(make_plasma(n=12), fps=12)

MyApp().run()
```

### Load PNG frames
```python
from termcanvas.pixel_canvas import load_png_frames, PixelCanvas
frames = load_png_frames("./my_frames/")   # requires Pillow
```

### Apply effects
```python
from termcanvas.pixel_canvas import Effect
canvas = PixelCanvas(frames, effects=[Effect.CRT, Effect.VIGNETTE])
```

### Custom gradient
```python
from termcanvas import Gradient, GradientDirection
g = Gradient([(0, "#ff0080"), (0.5, "#8000ff"), (1, "#00ffff")],
             direction=GradientDirection.CONIC)
frame = g.render_frame(40, 80)
```

### Full themed app
```python
from termcanvas import TermCanvasApp, PixelCanvas, TitleBanner, StatusBar
from termcanvas.generators import make_tunnel
from textual.app import ComposeResult

class MyApp(TermCanvasApp):
    def __init__(self):
        super().__init__(theme="synthwave", initial_fps=15)

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("MY APP", "subtitle", theme=theme)
        canvas = PixelCanvas(make_tunnel(n=12), fps=15)
        self.register_canvas(canvas)
        yield canvas
        yield StatusBar(left="MyApp", right="q: quit", theme=theme)

MyApp().run()
```

## Themes
`cyberpunk` `dracula` `nord` `monokai` `gruvbox` `ocean` `synthwave` `github_dark` `matrix` `pastel` `solarized_dark` `terminal_classic`

## Generators
`plasma` `circle_pulse` `starfield` `fire` `matrix_rain` `gradient_wipe` `tunnel`
