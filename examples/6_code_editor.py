#!/usr/bin/env python3
"""
Example 6: Code Editor
Proves: TextArea with Python syntax highlighting, live exec()
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import TextArea, RichLog
from textual.binding import Binding
from termcanvas import TermCanvasApp, TitleBanner

DEFAULT_CODE = '''def greet(name):
    print(f"Hello, {name}!")

greet("TermCanvas User")
'''

class CodeEditorApp(TermCanvasApp):
    BINDINGS = [
        *TermCanvasApp.BINDINGS,
        Binding("ctrl+r", "run_code", "Run Code"),
    ]

    CSS = """
    Screen { layout: vertical; }
    TextArea { height: 1fr; border-bottom: solid $accent; }
    RichLog { height: 10; }
    """

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("CODE EDITOR", "Press Ctrl+R to Execute", theme=theme)
        
        editor = TextArea(DEFAULT_CODE, language="python")
        editor.theme = "monokai"
        
        with Vertical():
            yield editor
            yield RichLog(id="output")

    def action_run_code(self) -> None:
        editor = self.query_one(TextArea)
        logger = self.query_one(RichLog)
        
        code = editor.text
        logger.write("--- Executing ---")
        
        import sys, io
        old_stdout = sys.stdout
        redirected_output = sys.stdout = io.StringIO()
        
        try:
            exec(code, {})
            logger.write(redirected_output.getvalue())
        except Exception as e:
            logger.write(f"[red]Error:[/] {e}")
        finally:
            sys.stdout = old_stdout

if __name__ == "__main__":
    CodeEditorApp(theme="monokai").run()
