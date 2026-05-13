"""TermCanvas — Pixel-perfect terminal UI framework."""
from .pixel_canvas import PixelCanvas, Effect, Transition
from .ui.gradient import Gradient, GradientDirection
from .ui.theme import Theme, ThemeManager, THEMES
from .ui.widgets import StatusBar, TitleBanner, ProgressBar, Notification
from .compositor import TermCanvasApp
from .core.color import lerp_color, hsv_to_rgb, hex_to_rgb, blend_color

__version__ = "1.0.0"
__all__ = [
    "PixelCanvas", "Effect", "Transition", "Gradient", "GradientDirection",
    "Theme", "ThemeManager", "THEMES",
    "StatusBar", "TitleBanner", "ProgressBar",
    "Notification",
    "TermCanvasApp",
    "lerp_color", "hsv_to_rgb", "hex_to_rgb", "blend_color",
]
