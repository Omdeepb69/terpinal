#!/usr/bin/env python3
"""
Example 2: Dashboard
Proves: Live sparklines, metric cards, scrolling log, reactive updates
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import asyncio
import random
from textual.app import ComposeResult
from textual.containers import Grid, Vertical
from textual.widgets import RichLog, Digits, Label
from termcanvas import TermCanvasApp, TitleBanner, ProgressBar, StatusBar

class MetricCard(Vertical):
    DEFAULT_CSS = "MetricCard { border: round $accent; padding: 1; align: center middle; }"
    def __init__(self, title: str, id=None):
        super().__init__(id=id)
        self.title_label = title

    def compose(self) -> ComposeResult:
        yield Label(self.title_label)
        yield Digits("0", id="val")

class DashboardApp(TermCanvasApp):
    CSS = """
    Screen { layout: vertical; }
    Grid { grid-size: 4 2; height: 1fr; margin: 1; grid-columns: 1fr; grid-rows: 1fr; }
    """
    
    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("SYSTEM DASHBOARD", "Live server metrics", theme=theme)
        
        with Grid():
            for i in range(4):
                yield MetricCard(f"Core {i} Load", id=f"core-{i}")
            
            yield Vertical(Label("CPU Usage"), ProgressBar(total=100, theme=theme, id="cpu"), id="cpu-card", classes="box")
            yield Vertical(Label("RAM Usage"), ProgressBar(total=100, theme=theme, id="ram"), id="ram-card", classes="box")
            yield RichLog(id="logs", markup=True)
            yield MetricCard("Network I/O", id="net")
            
        yield StatusBar(left="v1.0", center="Dashboard Running...", theme=theme)

    def on_mount(self) -> None:
        self.log_widget = self.query_one("#logs", RichLog)
        self.set_interval(0.5, self.update_metrics)

    def update_metrics(self) -> None:
        for i in range(4):
            val = random.randint(10, 99)
            self.query_one(f"#core-{i} #val", Digits).update(f"{val}%")
        
        self.query_one("#cpu", ProgressBar).set_progress(random.randint(20, 80))
        self.query_one("#ram", ProgressBar).set_progress(random.randint(40, 95))
        self.query_one("#net #val", Digits).update(f"{random.randint(100, 999)}MB")
        
        status = random.choice(["[green]OK[/]", "[yellow]WARN[/]"])
        self.log_widget.write(f"System Check ... {status}")

if __name__ == "__main__":
    DashboardApp(theme="cyberpunk").run()
