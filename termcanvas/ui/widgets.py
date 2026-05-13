import math
from typing import Optional, Tuple
from rich.segment import Segment
from rich.style import Style
from textual.widget import Widget
from textual.strip import Strip
from termcanvas.ui.theme import Theme
from termcanvas.core.color import hex_to_rgb, lerp_color, RGB

def rgb_to_style(rgb: RGB, bg_rgb: RGB = None) -> Style:
    style_str = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
    if bg_rgb:
        style_str += f" on #{bg_rgb[0]:02x}{bg_rgb[1]:02x}{bg_rgb[2]:02x}"
    return Style.parse(style_str)

def get_base_surfaces(theme: Theme) -> Tuple[RGB, RGB, RGB, RGB]:
    bg = hex_to_rgb(theme.bg)
    surface = hex_to_rgb(theme.surface)
    border = (min(255, surface[0]+20), min(255, surface[1]+20), min(255, surface[2]+20))
    muted = hex_to_rgb(theme.muted)
    return bg, surface, border, muted


class TitleBanner(Widget):
    """A completely static, clean title banner with a 2-stop gradient on the text."""
    DEFAULT_CSS = "TitleBanner { height: 2; margin: 1; }"

    def __init__(self, title: str, subtitle: str = "", theme: Theme = None, **kwargs):
        super().__init__(**kwargs)
        self.title_text = title.upper()
        self.subtitle_text = subtitle
        self.theme = theme

    def render_line(self, y: int) -> Strip:
        if not self.theme:
            return Strip([Segment(self.title_text if y==0 else self.subtitle_text)])

        bg, surface, border, muted = get_base_surfaces(self.theme)
        padding = 2
        
        if y == 0:
            segments = [Segment(" " * padding, rgb_to_style(bg, bg))]
            # Gradient text left-to-right from accent to accent2
            acc1 = hex_to_rgb(self.theme.accent)
            acc2 = hex_to_rgb(self.theme.accent2)
            length = len(self.title_text)
            for i, char in enumerate(self.title_text):
                t = i / max(1, (length - 1))
                c = lerp_color(acc1, acc2, t)
                segments.append(Segment(char, rgb_to_style(c, bg) + Style(bold=True)))
            return Strip(segments)
        
        elif y == 1:
            segments = [
                Segment(" " * padding, rgb_to_style(bg, bg)),
                Segment(self.subtitle_text.lower(), rgb_to_style(muted, bg))
            ]
            return Strip(segments)
            
        return Strip([])


class StatusBar(Widget):
    """A 1-row immersive dark status bar. No animation except time."""
    DEFAULT_CSS = "StatusBar { height: 1; dock: bottom; }"

    def __init__(self, left: str, center: str = "", right: str = "", theme: Theme = None, **kwargs):
        super().__init__(**kwargs)
        self.left_text = left
        self.center_text = center
        self.right_text = right
        self.theme = theme

    def render_line(self, y: int) -> Strip:
        if not self.theme: return Strip([])
        
        bg, surface, border, muted = get_base_surfaces(self.theme)
        acc1 = hex_to_rgb(self.theme.accent)
        w = self.size.width
        if w < 10: return Strip([])

        surf_light = (min(255, surface[0]+5), min(255, surface[1]+5), min(255, surface[2]+5))

        # Gradient background
        segments = []
        l_len = len(self.left_text)
        c_len = len(self.center_text)
        r_len = len(self.right_text)

        for col in range(w):
            t = col / w
            bg_c = lerp_color(surface, surf_light, t)
            
            # Left part
            if col == 1: char = "▪"
            elif 3 <= col < 3 + l_len: char = self.left_text[col - 3]
            elif col == 4 + l_len: char = "▕"
            # Center part
            elif w//2 - c_len//2 <= col < w//2 + c_len//2 + (c_len%2):
                char = self.center_text[col - (w//2 - c_len//2)]
            # Right part
            elif col == w - r_len - 3: char = "▕"
            elif w - r_len - 1 <= col < w - 1:
                char = self.right_text[col - (w - r_len - 1)]
            else:
                char = " "

            # Determine color
            fg_c = muted
            if col == 1: fg_c = acc1
            elif 3 <= col < 3 + l_len: fg_c = acc1
            elif char == "▕": fg_c = border

            segments.append(Segment(char, rgb_to_style(fg_c, bg_c)))
            
        return Strip(segments)


class ProgressBar(Widget):
    """Designed half-block progress bar with animated shimmer."""
    DEFAULT_CSS = "ProgressBar { height: 1; }"

    def __init__(self, total: float = 100, theme: Theme = None, **kwargs):
        super().__init__(**kwargs)
        self.total = total
        self.progress = 0
        self.theme = theme
        self.time_t = 0.0

    def on_mount(self):
        self._timer = self.set_interval(1/20, self._tick)

    def _tick(self):
        self.time_t += 0.05
        self.refresh()

    def set_progress(self, val: float):
        self.progress = max(0, min(self.total, val))
        self.refresh()

    def render_line(self, y: int) -> Strip:
        if not self.theme: return Strip([])
        w = self.size.width
        if w == 0: return Strip([])
        
        bg, surface, border, muted = get_base_surfaces(self.theme)
        acc1 = hex_to_rgb(self.theme.accent)
        acc2 = hex_to_rgb(self.theme.accent2)

        fill_w = int((self.progress / self.total) * w)
        shimmer_pos = int((self.time_t * 15) % max(1, fill_w + 10)) - 5

        segments = []
        for col in range(w):
            bg_c = surface
            if col < fill_w:
                t = col / max(1, fill_w)
                fg_c = lerp_color(acc1, acc2, t)
                if abs(col - shimmer_pos) < 2:
                    fg_c = (255, 255, 255) # Bright white shimmer
                
                if col == fill_w - 1:
                    fg_c = (min(255, acc2[0]+50), min(255, acc2[1]+50), min(255, acc2[2]+50))
                
                segments.append(Segment("█", rgb_to_style(fg_c, bg_c)))
            else:
                # Track using lower-half block
                surf_dark = (max(0, surface[0]-5), max(0, surface[1]-5), max(0, surface[2]-5))
                segments.append(Segment("▄", rgb_to_style(surf_dark, bg_c)))

        return Strip(segments)

class Notification(Widget):
    """Animated notification toaster."""
    DEFAULT_CSS = "Notification { height: 3; width: 30; dock: top; align: right middle; layer: toast; margin: 1; }"

    def __init__(self, message: str, level: str = "info", theme: Theme = None, **kwargs):
        self.dismiss_time = kwargs.pop("duration", 3.0)
        super().__init__(**kwargs)
        self.message = message
        self.level = level
        self.theme = theme
        self.time_t = 0.0

    def on_mount(self):
        self._timer = self.set_interval(1/30, self._tick)

    def _tick(self):
        self.time_t += 1/30
        if self.time_t > self.dismiss_time + 0.5:
            self.remove()
        self.refresh()

    def render_line(self, y: int) -> Strip:
        w = self.size.width
        if not self.theme or w == 0: return Strip([])
        
        bg, surface, border, muted = get_base_surfaces(self.theme)
        txt = (200, 200, 200)

        # Slide in animation
        slide = min(1.0, self.time_t * 5)
        # Slide out
        if self.time_t > self.dismiss_time:
            slide = max(0.0, 1.0 - (self.time_t - self.dismiss_time) * 5)

        visible_w = int(w * (1 - (1 - slide)**3)) # Ease out cubic
        
        sem_color = hex_to_rgb(self.theme.accent)
        if self.level == "error": sem_color = (255, 60, 60)
        elif self.level == "success": sem_color = (60, 255, 60)
        elif self.level == "warning": sem_color = (255, 200, 0)

        segments = []
        for col in range(w):
            if col < w - visible_w:
                segments.append(Segment(" ", rgb_to_style(bg, bg)))
                continue

            local_col = col - (w - visible_w)
            t = local_col / visible_w
            bg_c = lerp_color(sem_color, surface, t**0.5)

            char = " "
            fg_c = txt
            if y == 1:
                if local_col == 1:
                    char = "⚠" if self.level == "warning" else ("✓" if self.level == "success" else ("✗" if self.level == "error" else "ℹ"))
                    fg_c = sem_color
                elif 4 <= local_col < 4 + len(self.message):
                    char = self.message[local_col - 4]
            elif y == 2:
                # depletion bar
                remaining = 1.0 - min(1.0, self.time_t / self.dismiss_time)
                if local_col < remaining * visible_w:
                    char = "▔"
                    fg_c = sem_color

            segments.append(Segment(char, rgb_to_style(fg_c, bg_c)))
        return Strip(segments)
