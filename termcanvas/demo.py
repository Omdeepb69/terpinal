#!/usr/bin/env python3
"""
TermCanvas Demo — Full Feature Showcase
========================================
Usage:
    python demo.py                          # built-in generators, cyberpunk theme
    python demo.py --frames ./demo_frames/  # load PNG frames
    python demo.py --generator fire --theme matrix
    python demo.py --list-themes
    python demo.py --list-generators

Controls:
    t / T          cycle theme forward / backward
    p              pause / resume
    e              cycle pixel effects
    g              cycle gradient overlays
    a              cycle animation generators
    + / -          FPS +5 / -5
    [ / ]          vignette strength
    1-5            jump to frame 1-5
    r              reset
    s              save screenshot info
    ?              show help
    q              quit
"""
from __future__ import annotations
import argparse
import sys
import time
from pathlib import Path
from typing import Optional

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, Footer, Static
from textual.binding import Binding

from termcanvas import (
    PixelCanvas, Gradient, GradientDirection,
    ThemeManager, THEMES, StatusBar, TitleBanner,
    FPSCounter, ProgressBar, TermCanvasApp,
)
from termcanvas.pixel_canvas import Effect, Transition, load_png_frames
from termcanvas.generators import GENERATORS, make_plasma
from termcanvas.ui.gradient import AnimatedGradient
from termcanvas.color_utils import hex_to_rgb


class TermCanvasDemo(TermCanvasApp):
    """Full TermCanvas demo application."""

    # NOTE: No CSS variable references ($panel_bg etc.) — use only hard Textual vars
    # or plain CSS. Theme-dependent colours are applied programmatically.
    CSS = """
Screen {
    layout: vertical;
}

#header-panel {
    width: 100%;
    height: 3;
    layout: horizontal;
    padding: 0 1;
}

#title-area {
    width: 1fr;
    height: 3;
}

#stats-area {
    width: auto;
    height: 3;
    align: right middle;
    padding: 0 1;
}

#canvas-area {
    width: 100%;
    height: 1fr;
}

#bottom-row {
    width: 100%;
    height: 1;
    layout: horizontal;
}

#progress {
    width: 30;
    height: 1;
}

#main-status {
    width: 1fr;
    height: 1;
}
"""

    BINDINGS = [
        *TermCanvasApp.BINDINGS,
        Binding("g", "cycle_gradient", "Gradient"),
        Binding("a", "cycle_generator", "Generator"),
        Binding("s", "screenshot", "Screenshot"),
        Binding("left_square_bracket", "vignette_decrease", "Vignette-"),
        Binding("right_square_bracket", "vignette_increase", "Vignette+"),
        Binding("1", "seek_1", "Frame 1"),
        Binding("2", "seek_2", "Frame 2"),
        Binding("3", "seek_3", "Frame 3"),
        Binding("4", "seek_4", "Frame 4"),
        Binding("5", "seek_5", "Frame 5"),
    ]

    def __init__(self, frames_dir: Optional[str], generator: str, theme: str, fps: float):
        super().__init__(theme=theme, initial_fps=fps)
        self._frames_dir = frames_dir
        self._generator_name = generator
        self._fps_val = fps

        if frames_dir:
            self._frames = load_png_frames(frames_dir)
            self._source = f"PNG: {frames_dir}"
        else:
            gen_fn = GENERATORS.get(generator, make_plasma)
            self._frames = gen_fn(n=12)
            self._source = f"Generator: {generator}"

        self._gradients = [
            None,
            Gradient.sunset(), Gradient.ocean(), Gradient.neon(),
            Gradient.fire(), Gradient.aurora(), Gradient.synthwave(),
            Gradient.ice(), Gradient.forest(),
        ]
        self._gradient_names = ["None", "Sunset", "Ocean", "Neon", "Fire", "Aurora", "Synthwave", "Ice", "Forest"]
        self._gradient_idx = 0

        self._generator_names = list(GENERATORS.keys())
        self._generator_idx = (
            self._generator_names.index(generator) if generator in self._generator_names else 0
        )

        self._vignette_strength = 0.0
        self._canvas: Optional[PixelCanvas] = None

    # ------------------------------------------------------------------

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current

        with Horizontal(id="header-panel"):
            yield TitleBanner("TERMCANVAS", self._source, theme=theme, id="title-area")
            yield FPSCounter(id="fps-widget")

        canvas = PixelCanvas(frames=self._frames, fps=self._fps_val, id="main-canvas")
        self._canvas = canvas
        self.register_canvas(canvas)

        # Wire FPS counter to canvas after both exist
        yield canvas

        with Horizontal(id="bottom-row"):
            yield ProgressBar(total=len(self._frames), theme=theme, show_percentage=True, id="progress")
            yield StatusBar(
                left="TermCanvas v1.0",
                center="[t]theme  [e]effect  [g]gradient  [p]pause  [?]help  [q]quit",
                right=f"Theme: {theme.name}",
                theme=theme,
                id="main-status",
            )

    def on_mount(self) -> None:
        super().on_mount()
        # Wire FPS counter to canvas
        try:
            fps_w = self.query_one("#fps-widget", FPSCounter)
            fps_w._canvas = self._canvas
        except Exception:
            pass
        self.set_interval(0.1, self._update_progress)
        self.notify_user("Welcome to TermCanvas!  Press ? for help.", level="info", duration=4)

    def _update_progress(self) -> None:
        if not self._canvas:
            return
        try:
            self.query_one("#progress", ProgressBar).set_progress(self._canvas.frame_index + 1)
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def action_cycle_gradient(self) -> None:
        self._gradient_idx = (self._gradient_idx + 1) % len(self._gradients)
        gradient = self._gradients[self._gradient_idx]
        name = self._gradient_names[self._gradient_idx]
        if self._canvas:
            if gradient is None:
                self._canvas.set_fg_gradient(None)
            else:
                self._canvas.set_fg_gradient(AnimatedGradient(gradient, hue_shift_speed=0.005, position_shift_speed=0.02))
        self.notify_user(f"Gradient: {name}", level="info")

    def action_cycle_generator(self) -> None:
        if self._frames_dir:
            self.notify_user("PNG mode: generator cycling disabled", level="warning")
            return
        self._generator_idx = (self._generator_idx + 1) % len(self._generator_names)
        name = self._generator_names[self._generator_idx]
        new_frames = GENERATORS[name](n=12)
        if self._canvas:
            self._canvas.set_frames(new_frames, transition=Transition.FADE)
            self._frames = new_frames
            try:
                self.query_one("#progress", ProgressBar).total = len(new_frames)
            except Exception:
                pass
        self.notify_user(f"Generator: {name}", level="success")

    def action_screenshot(self) -> None:
        ts = int(time.time())
        path = f"termcanvas_screenshot_{ts}.txt"
        theme = self.theme_manager.current
        canvas = self._canvas
        with open(path, "w") as f:
            f.write("\n".join([
                f"TermCanvas Screenshot — {ts}",
                f"Theme: {theme.name}",
                f"Source: {self._source}",
                f"Frame: {canvas.frame_index if canvas else 0}/{len(self._frames)}",
                f"FPS: {self._fps_val}",
                f"Effects: {[e.value for e in (canvas.effects if canvas else [])]}",
            ]))
        self.notify_user(f"Saved: {path}", level="success")

    def action_vignette_decrease(self) -> None:
        self._vignette_strength = max(0.0, self._vignette_strength - 0.15)
        self._apply_vignette()

    def action_vignette_increase(self) -> None:
        self._vignette_strength = min(1.5, self._vignette_strength + 0.15)
        self._apply_vignette()

    def _apply_vignette(self) -> None:
        canvas = self._canvas
        if not canvas:
            return
        canvas.effects = [e for e in canvas.effects if e != Effect.VIGNETTE]
        if self._vignette_strength > 0.01:
            canvas.effects.insert(0, Effect.VIGNETTE)
        self.notify_user(f"Vignette: {self._vignette_strength:.2f}", level="info")

    def _seek_frame(self, idx: int) -> None:
        if self._canvas:
            self._canvas.seek(idx)
            self.notify_user(f"Frame: {idx + 1}", level="info")

    def action_seek_1(self) -> None: self._seek_frame(0)
    def action_seek_2(self) -> None: self._seek_frame(1)
    def action_seek_3(self) -> None: self._seek_frame(2)
    def action_seek_4(self) -> None: self._seek_frame(3)
    def action_seek_5(self) -> None: self._seek_frame(4)

    def action_cycle_theme_next(self) -> None:
        super().action_cycle_theme_next()
        self._refresh_themed_widgets()

    def action_cycle_theme_prev(self) -> None:
        super().action_cycle_theme_prev()
        self._refresh_themed_widgets()

    def _refresh_themed_widgets(self) -> None:
        theme = self.theme_manager.current
        for widget_id, cls in [("#main-status", StatusBar), ("#progress", ProgressBar)]:
            try:
                w = self.query_one(widget_id, cls)
                w._theme = theme
                w.refresh()
            except Exception:
                pass
        try:
            self.query_one("#main-status", StatusBar).set_right(f"Theme: {theme.name}")
        except Exception:
            pass


# ------------------------------------------------------------------
# CLI
# ------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(
        description="TermCanvas — Pixel-perfect terminal animation framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--frames", "-f", metavar="FOLDER",
                        help="Folder containing PNG frame files (sorted = frame order)")
    parser.add_argument("--generator", "-g", default="plasma",
                        choices=list(GENERATORS.keys()),
                        help="Built-in animation generator (default: plasma)")
    parser.add_argument("--theme", default="cyberpunk",
                        choices=list(THEMES.keys()),
                        help="Starting theme (default: cyberpunk)")
    parser.add_argument("--fps", type=float, default=12.0,
                        help="Target frames per second (default: 12)")
    parser.add_argument("--list-themes", action="store_true")
    parser.add_argument("--list-generators", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    if args.list_themes:
        print("Available themes:"); [print(f"  {n}") for n in THEMES]; return
    if args.list_generators:
        print("Available generators:"); [print(f"  {n}") for n in GENERATORS]; return
    TermCanvasDemo(
        frames_dir=args.frames,
        generator=args.generator,
        theme=args.theme,
        fps=args.fps,
    ).run()


if __name__ == "__main__":
    main()
