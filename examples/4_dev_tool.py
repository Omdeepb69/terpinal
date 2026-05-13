#!/usr/bin/env python3
"""
Example 4: Dev Tool
Proves: DirectoryTree + Syntax-highlighted code viewer + live RichLog panel
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import DirectoryTree, Static, RichLog
from termcanvas import TermCanvasApp, TitleBanner
from rich.syntax import Syntax

class DevToolApp(TermCanvasApp):
    CSS = """
    Screen { layout: vertical; }
    #mainpanes { height: 1fr; width: 100%; layout: horizontal; }
    #tree { width: 30%; height: 100%; border-right: solid $accent; }
    #editor { width: 1fr; height: 100%; overflow: auto; }
    #logger { height: 10; width: 100%; border-top: solid $accent; }
    """

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("DEV TOOL", "Directory Tree & Source Viewer", theme=theme)
        
        with Vertical():
            with Horizontal(id="mainpanes"):
                yield DirectoryTree(".", id="tree")
                yield Static("Select a python file...", id="editor")
            yield RichLog(id="logger")

    def on_directory_tree_file_selected(self, event: DirectoryTree.FileSelected) -> None:
        path = event.path
        logger = self.query_one(RichLog)
        editor = self.query_one("#editor", Static)
        
        logger.write(f"Loaded: {path}")
        
        if str(path).endswith(".py"):
            try:
                syntax = Syntax.from_path(str(path), line_numbers=True, theme="monokai", word_wrap=True)
                editor.update(syntax)
            except Exception as e:
                editor.update(f"Error reading file:\n{e}")
        else:
            editor.update(f"Non-python file selected: {path}")

if __name__ == "__main__":
    DevToolApp(theme="nord").run()
