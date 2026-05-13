#!/usr/bin/env python3
"""Example 2 — Fire with CRT effect and custom theme."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from textual.app import App, ComposeResult
from termcanvas import PixelCanvas
from termcanvas.pixel_canvas import Effect
from termcanvas.generators import make_fire

class FireApp(App):
    CSS = "Screen { background: #000000; }"
    BINDINGS = [("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield PixelCanvas(make_fire(n=16), fps=20, effects=[Effect.CRT])

if __name__ == "__main__":
    FireApp().run()
