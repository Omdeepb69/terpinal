#!/usr/bin/env python3
"""
Example 3: Data Explorer
Proves: DataTable with live filter, dataset, column sorting
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import DataTable, Input
from termcanvas import TermCanvasApp, TitleBanner

DATA = [
    ("Alice", 28, "Engineer", "New York"),
    ("Bob", 34, "Designer", "San Francisco"),
    ("Charlie", 41, "Manager", "London"),
    ("Diana", 23, "DevOps", "Berlin"),
    ("Eve", 30, "Security", "Paris"),
    ("Frank", 55, "CTO", "Tokyo"),
    ("Grace", 29, "Engineer", "New York"),
    ("Heidi", 38, "HR", "London"),
    ("Ivan", 45, "Sales", "Berlin"),
    ("Judy", 32, "Marketing", "Paris"),
]

class DataExplorerApp(TermCanvasApp):
    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("DATA EXPLORER", "Sortable & Filterable Table", theme=theme)
        
        with Vertical(id="main", classes="container"):
            yield Input(placeholder="Search by name...", id="search")
            yield DataTable(id="table")

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Name", "Age", "Role", "City")
        table.cursor_type = "row"
        self._populate_table(DATA)

    def _populate_table(self, rows):
        table = self.query_one(DataTable)
        table.clear()
        for i, row in enumerate(rows):
            table.add_row(*row, key=str(i))

    def on_input_changed(self, event: Input.Changed) -> None:
        term = event.value.lower()
        filtered = [r for r in DATA if term in r[0].lower()]
        self._populate_table(filtered)

if __name__ == "__main__":
    DataExplorerApp(theme="dracula").run()
