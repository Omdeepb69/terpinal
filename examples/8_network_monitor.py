#!/usr/bin/env python3
"""
Example 8: Network Monitor
Proves: Simulated HTTP traffic table, live error rate, latency tracking
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import random
from textual.app import ComposeResult
from textual.widgets import DataTable
from textual.containers import Vertical, Horizontal
from termcanvas import TermCanvasApp, TitleBanner, FPSCounter

class NetworkMonitorApp(TermCanvasApp):
    CSS = """
    Screen { layout: vertical; }
    DataTable { height: 1fr; }
    """

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("NETMON", "Live HTTP Traffic Simulator", theme=theme)
        
        with Vertical():
            self.table = DataTable()
            yield self.table

    def on_mount(self) -> None:
        self.table.add_columns("Request ID", "Method", "Endpoint", "Status", "Latency")
        self.table.cursor_type = "row"
        self.req_id = 0
        self.set_interval(0.3, self.new_request)

    def new_request(self) -> None:
        self.req_id += 1
        method = random.choices(["GET", "POST", "PUT", "DELETE"], weights=[70, 20, 5, 5])[0]
        endpoint = random.choice(["/api/users", "/auth/login", "/static/app.js", "/data/sync"])
        status = random.choices([200, 201, 401, 404, 500], weights=[80, 5, 5, 8, 2])[0]
        
        color = "green" if status < 400 else "red" if status >= 500 else "yellow"
        lat = random.randint(10, 800)
        
        self.table.add_row(
            f"#{self.req_id}", method, endpoint, f"[{color}]{status}[/]", f"{lat}ms",
            key=str(self.req_id)
        )
        if len(self.table.rows) > 15:
            self.table.remove_row(str(self.req_id - 15))

if __name__ == "__main__":
    NetworkMonitorApp(theme="hacker_raw" if "hacker_raw" in __import__("termcanvas.theme").THEMES else "matrix").run()
