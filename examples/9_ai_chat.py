#!/usr/bin/env python3
"""
Example 9: AI Chat
Proves: Token-by-token streaming simulation, conversation history, RichLog
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import asyncio
import time
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Input, RichLog
from termcanvas import TermCanvasApp, TitleBanner

LOREM = "I am a simulated AI assistant. I can help you with understanding Textual, parsing ASTs, or writing Python terminal UIs. " * 5

class AIChatApp(TermCanvasApp):
    CSS = """
    Screen { layout: vertical; }
    RichLog { height: 1fr; border: round $accent; padding: 1; }
    Input { dock: bottom; }
    """

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("OSMIUM AI", "Local Inference Chat Interface", theme=theme)
        
        with Vertical():
            yield RichLog(id="chat", markup=True, wrap=True)
            yield Input(placeholder="Ask me anything...", id="prompt")

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        log = self.query_one(RichLog)
        cmd = event.value
        event.input.value = ""
        
        log.write(f"\n[bold cyan]User:[/] {cmd}")
        log.write("[bold purple]AI:[/] ", expand=True)
        
        # Simulate streaming tokens
        import random
        for word in LOREM.split():
            await asyncio.sleep(random.uniform(0.01, 0.05))
            log.write(word + " ", shrink=False)

if __name__ == "__main__":
    AIChatApp(theme="synthwave").run()
