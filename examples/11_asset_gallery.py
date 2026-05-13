#!/usr/bin/env python3
"""
Example 11: Asset Gallery
Proves: Simultaneous concurrent pixel animations using real PNG sequences from the filesystem.
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from textual.app import ComposeResult
from textual.containers import Grid, Vertical
from textual.widgets import Label
from termcanvas import TermCanvasApp, PixelCanvas, TitleBanner, Effect
from termcanvas.pixel_canvas import load_png_frames

class LabeledCanvas(Vertical):
    DEFAULT_CSS = "LabeledCanvas { border: round $accent; height: 100%; width: 100%; }"

    def __init__(self, title, frames):
        super().__init__()
        self.canvas_title = title
        self.frames = frames

    def compose(self) -> ComposeResult:
        yield Label(f"[b]{self.canvas_title}[/b]", classes="box-title")
        yield PixelCanvas(frames=self.frames, fps=15)

class AssetGalleryApp(TermCanvasApp):
    CSS = """
    Screen { layout: vertical; }
    Grid { grid-size: 2 2; width: 100%; height: 1fr; padding: 1; }
    .box-title { width: 100%; content-align: center middle; background: $surface; color: $text; }
    """

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("ASSET GALLERY", "4 Concurrent PNG Animation Sequences", theme=theme)
        
        base_dir = os.path.join(os.path.dirname(__file__), "..", "example-assets")
        
        folders = [
            "nikame_loadhammer",
            "nikame_logo_animation",
            "nikame_radar",
            "nikame_rollback"
        ]
        
        with Grid():
            for folder in folders:
                folder_path = os.path.join(base_dir, folder)
                # Ensure the folder exists to avoid unhandled loading crashes
                if os.path.isdir(folder_path):
                    try:
                        frames = load_png_frames(folder_path)
                        yield LabeledCanvas(folder, frames)
                    except Exception as e:
                        yield TitleBanner(folder, f"Error Loading: {e}", theme=theme)
                else:
                    yield TitleBanner(folder, "Directory Not Found", theme=theme)

if __name__ == "__main__":
    AssetGalleryApp(theme="cyberpunk").run()
