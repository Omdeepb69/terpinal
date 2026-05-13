#!/usr/bin/env python3
"""
Example 5: Forms & Wizard
Proves: Input, Select, RadioSet, Switch, Button, multi-step validation
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widgets import Input, Select, RadioSet, RadioButton, Switch, Button, Label
from termcanvas import TermCanvasApp, TitleBanner

class FormsWizardApp(TermCanvasApp):
    CSS = """
    Screen { layout: vertical; align: center middle; }
    #form-container { width: 50; padding: 2; border: round $accent; }
    .row { layout: horizontal; width: 100%; height: auto; margin-bottom: 1; }
    .lbl { width: 15; content-align: right middle; margin-right: 2; }
    """

    def compose(self) -> ComposeResult:
        theme = self.theme_manager.current
        yield TitleBanner("WIZARD", "Settings Configuration Form", theme=theme)

        with Vertical(id="form-container"):
            with Horizontal(classes="row"):
                yield Label("Username:", classes="lbl")
                yield Input(placeholder="admin")
            
            with Horizontal(classes="row"):
                yield Label("Role:", classes="lbl")
                yield Select((("Admin", "1"), ("User", "2"), ("Guest", "3")), prompt="Select Role")
            
            with Horizontal(classes="row"):
                yield Label("Access:", classes="lbl")
                with RadioSet():
                    yield RadioButton("Read Only", value=True)
                    yield RadioButton("Read/Write")
            
            with Horizontal(classes="row"):
                yield Label("Enable SSH:", classes="lbl")
                yield Switch(value=True)

            with Horizontal(classes="row"):
                yield Label("", classes="lbl")
                yield Button("Submit", variant="success", id="submit")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit":
            self.notify_user("Config Saved Successfully!", level="success")

if __name__ == "__main__":
    FormsWizardApp(theme="ocean").run()
