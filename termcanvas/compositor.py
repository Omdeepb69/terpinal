"""TermCanvasApp — Base Textual App with theme switching, OSC bg color, keybindings."""
from __future__ import annotations
import sys
from typing import Optional

from textual.app import App, ComposeResult
from textual.binding import Binding

from .ui.theme import Theme, ThemeManager, THEMES
from .pixel_canvas import PixelCanvas, Effect, Transition
from .ui.widgets import Notification, StatusBar


class TermCanvasApp(App):
    """
    Base app class. Subclass and override compose() to build your layout.
    Provides: theme cycling, FPS control, effect cycling, pause, OSC bg color.
    """

    BINDINGS = [
        Binding("t", "cycle_theme_next", "Next Theme"),
        Binding("T", "cycle_theme_prev", "Prev Theme"),
        Binding("p", "toggle_pause", "Pause/Resume"),
        Binding("e", "cycle_effects", "Cycle Effect"),
        Binding("plus", "increase_fps", "FPS +5"),
        Binding("minus", "decrease_fps", "FPS -5"),
        Binding("r", "reset", "Reset"),
        Binding("q", "quit", "Quit"),
        Binding("question_mark", "show_help", "Help"),
    ]

    def __init__(self, theme: str = "cyberpunk", initial_fps: float = 12, **kwargs):
        super().__init__(**kwargs)
        self.theme_manager = ThemeManager(theme)
        self.theme_manager.on_change(self._on_theme_changed)
        self._fps = initial_fps
        self._effects_cycle = [
            [],
            [Effect.VIGNETTE],
            [Effect.SCANLINES],
            [Effect.CRT],
            [Effect.GLOW],
            [Effect.CHROMA_ABERRATION],
            [Effect.NOISE],
            [Effect.PIXELATE],
            [Effect.BLUR],
        ]
        self._effects_idx = 0
        self._canvas_ref: Optional[PixelCanvas] = None

    def _on_theme_changed(self, theme: Theme) -> None:
        self.set_terminal_bg(theme.bg)
        self.refresh(layout=True)

    def set_terminal_bg(self, hex_color: str) -> None:
        """Set terminal background via OSC 11 escape sequence."""
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        sys.stdout.write(f"\033]11;#{r:02x}{g:02x}{b:02x}\007")
        sys.stdout.flush()

    def reset_terminal_bg(self) -> None:
        sys.stdout.write("\033]111;\007")
        sys.stdout.flush()

    def register_canvas(self, canvas: PixelCanvas) -> None:
        self._canvas_ref = canvas

    def _find_canvas(self) -> Optional[PixelCanvas]:
        if self._canvas_ref:
            return self._canvas_ref
        try:
            return self.query_one(PixelCanvas)
        except Exception:
            return None

    def notify_user(self, message: str, level: str = "info", duration: float = 2.5) -> None:
        notif = Notification(message, level=level, duration=duration, theme=self.theme_manager.current)
        self.mount(notif)

    def action_cycle_theme_next(self) -> None:
        theme = self.theme_manager.cycle_next()
        self.notify_user(f"Theme: {theme.name}", level="info")

    def action_cycle_theme_prev(self) -> None:
        theme = self.theme_manager.cycle_prev()
        self.notify_user(f"Theme: {theme.name}", level="info")

    def action_toggle_pause(self) -> None:
        canvas = self._find_canvas()
        if canvas:
            canvas.toggle_pause()
            self.notify_user("Paused" if canvas.is_paused else "Playing", level="info")

    def action_cycle_effects(self) -> None:
        self._effects_idx = (self._effects_idx + 1) % len(self._effects_cycle)
        effects = self._effects_cycle[self._effects_idx]
        canvas = self._find_canvas()
        if canvas:
            canvas.effects = list(effects)
            canvas.refresh()
        name = effects[0].value if effects else "None"
        self.notify_user(f"Effect: {name}", level="info")

    def action_increase_fps(self) -> None:
        self._fps = min(60, self._fps + 5)
        canvas = self._find_canvas()
        if canvas:
            canvas.set_fps(self._fps)
        self.notify_user(f"FPS: {self._fps}", level="info")

    def action_decrease_fps(self) -> None:
        self._fps = max(1, self._fps - 5)
        canvas = self._find_canvas()
        if canvas:
            canvas.set_fps(self._fps)
        self.notify_user(f"FPS: {self._fps}", level="info")

    def action_reset(self) -> None:
        canvas = self._find_canvas()
        if canvas:
            canvas.effects = []
            canvas.seek(0)
            if canvas.is_paused:
                canvas.resume()
        self.notify_user("Reset", level="success")

    def action_show_help(self) -> None:
        self.notify_user("t/T: theme  e: effect  g: gradient  p: pause  +/-: FPS  r: reset  q: quit", level="info", duration=5.0)

    def on_mount(self) -> None:
        self.set_terminal_bg(self.theme_manager.current.bg)

    def on_unmount(self) -> None:
        self.reset_terminal_bg()
