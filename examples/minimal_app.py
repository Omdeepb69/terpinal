#!/usr/bin/env python3
"""Example 1 — Minimal pixel animation app."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from textual.app import App, ComposeResult
from termcanvas import PixelCanvas
from termcanvas.generators import make_plasma

class MinimalApp(App):
    CSS = "Screen { background: #0a0a0f; }"

    def compose(self) -> ComposeResult:
        yield PixelCanvas(make_plasma(n=12), fps=12)

if __name__ == "__main__":
    MinimalApp().run()
