#!/usr/bin/env python3
"""
Designer Architecture Demo — Composition UI.

Showcases the Step 2 Composition Components:
- Sidebar (vertical navigation)
- Tabs & TabPanel (horizontal view switching)
- Dropdown & Menu (floating overlays)
- Dialog (composable modal with children)
- active_overlay input routing

Controls:
  Arrows/Tab  — Navigate focus
  Enter       — Activate selection
  P           — Open Command Palette
  Q           — Quit
"""
import sys, os, time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp, TitleBanner
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.ui.components import (
    VirtualizedTable, ToastManager, CommandPalette,
    ToggleSwitch, Dialog, Label, Button, Input, Card,
    Sidebar, Tabs, TabPanel, Dropdown, NativeChart, Pagination, Skeleton
)

import math
from termcanvas.ui.theme import THEMES

class DesignerScene(GameScene):
    def on_start(self):
        self.focusables = []
        
        # 1. Sidebar Navigation (Left) - Added x=2 padding
        self.sidebar = self.ui.add(
            Sidebar(["[ 🏠 ] Dashboard", "[ ⚙ ] Processes", "[ 🌐 ] Network", "[ 💾 ] Storage", "[ 🛠 ] Settings"], x=2, y=2, w=18, h=42)
        )
        self.focusables.append(self.sidebar)

        # 2. Main Content Area (Tabs) - Spaced out from Sidebar
        self.tabs = self.ui.add(Tabs(["Metrics & Data", "System Config"], x=22, y=2))
        self.focusables.append(self.tabs)
        
        # 3. TabPanel
        self.panel = self.ui.add(TabPanel(self.tabs, x=22, y=5, w=56, h=39))
        
        # ── Tab 1: Metrics & Data ──
        from termcanvas.ui.components import Container
        tab1 = self.panel.add(Container(x=22, y=5, w=56, h=39))
        
        # Top half: Charts & Loaders (More vertical room)
        self.chart_card = tab1.add(Card("CPU Usage [Live]", x=22, y=5, w=27, h=12))
        chart_data = [math.sin(i * 0.2) * 50 + 50 for i in range(100)]
        self.chart = self.chart_card.add(NativeChart(chart_data, x=24, y=9, w=23, h=4))

        self.skel_card = tab1.add(Card("Network [Loading]", x=51, y=5, w=27, h=12))
        self.skel_card.add(Skeleton(x=53, y=10, w=23, h=4))

        # Bottom half: Table with Pagination
        statuses = ["Running", "Idle", "Zombie", "Stopped"]
        self.table_data = [[4000 + i, f"worker_thread_{i:02d}", statuses[i % 4]] for i in range(100)]
        self.table = tab1.add(
            VirtualizedTable(["PID", "THREAD", "STATE"], self.table_data, x=22, y=18, w=56, h=18)
        )
        
        self.pagination = tab1.add(
            Pagination(total_pages=10, current_page=0, x=22, y=38, w=56, 
                       on_change=lambda p: self.toasts.add_toast(f"Page changed to {p+1}", kind="info"))
        )
        self.focusables.append(self.pagination)

        # ── Tab 2: Settings ──
        tab2 = self.panel.add(Container(x=22, y=5, w=56, h=39))
        self.settings = tab2.add(Card("Daemon Configuration", x=22, y=5, w=56, h=30))
        self.settings.add(Label("Host Address", variant="muted", x=24, y=9))
        self.inp_host = self.settings.add(Input(placeholder="127.0.0.1", x=24, y=11, w=30))
        
        self.settings.add(Label("Features", variant="muted", x=24, y=15))
        self.sw_telemetry = self.settings.add(ToggleSwitch("Telemetry", x=24, y=17))
        self.sw_telemetry.on = True

        # 4. Dropdown Menu (Action button)
        self.dropdown = self.ui.add(
            Dropdown("Actions", ["Restart", "Hibernate", "Kill All"], x=64, y=2, w=14, 
                     on_select=lambda idx: self.toasts.add_toast(f"Action {idx} executed.", kind="warning"))
        )
        self.focusables.append(self.dropdown)

        # 5. Dialog (Composable)
        self.dialog = self.ui.add(Dialog(w=80, h=48), layer=self.Layer.OVERLAY)
        
        # Center the card in the 80x48 pixel grid
        diag_card = self.dialog.add(Card("[ 🔒 ] Authentication", x=20, y=16, w=40, h=14))
        
        diag_card.add(Label("Enter admin credentials:", variant="muted", x=22, y=20))
        self.diag_inp = diag_card.add(Input(placeholder="Password...", x=22, y=22, w=36, password=True))
        
        diag_card.add(Button("Login", variant="primary", x=22, y=26, w=14, on_click=self.dialog.hide))
        diag_card.add(Button("Cancel", variant="ghost", x=38, y=26, w=14, on_click=self.dialog.hide))

        # Global Overlays
        self.palette = self.ui.add(
            CommandPalette(["Open Dialog", "Toggle Theme", "Exit"], w=40),
            layer=self.Layer.OVERLAY
        )

        self.toasts = self.ui.add(ToastManager(), layer=self.Layer.OVERLAY)
        self.toasts.add_toast("Workspace loaded.", kind="success")
        
        # Footer Help Text
        self.ui.add(Label("Tab: Focus | D: Open Dialog | P: Palette | T: Toast | Q: Quit", variant="muted", x=2, y=45))

        # Initial Focus
        self._focus_idx = 0
        self.ui.set_focus(self.sidebar)

    def on_key(self, key: str):
        current_focusables = [self.sidebar, self.tabs]
        if self.tabs.active_idx == 0:
            current_focusables.extend([self.pagination])
        else:
            current_focusables.extend([self.inp_host, self.sw_telemetry])
        current_focusables.append(self.dropdown)

        if self._focus_idx >= len(current_focusables):
            self._focus_idx = 0

        if key == "tab":
            current_focusables[self._focus_idx].focused = False
            self._focus_idx = (self._focus_idx + 1) % len(current_focusables)
            target = current_focusables[self._focus_idx]
            target.focused = True
            self.ui.set_focus(target)
            return
            
        if key == "p":
            self.ui.active_overlay = self.palette
            self.palette.show()
        elif key == "d":
            self.ui.active_overlay = self.dialog
            self.dialog.show()
            self.diag_inp.focused = True
        elif key == "t":
            self.toasts.add_toast("Ping!", kind="info")
        elif key == "q":
            self.app.exit() if hasattr(self, 'app') else None

    def on_update(self, dt: float):
        t = time.time()
        self.chart.data = [math.sin(i * 0.2 + t * 5) * 50 + 50 for i in range(100)]
        super().on_update(dt)

    def render(self, buf):
        # Fill background with Theme's base color instead of pure black
        bg = self.app.theme.rgb("base")
        buf.rect(0, 0, buf.width, buf.height, bg, filled=True)
        super().render(buf)

class DesignerApp(TermCanvasApp):
    def __init__(self):
        super().__init__(theme="DASHBOARD_CHIC")
        
    def compose(self):
        # Removed TitleBanner to give more breathing room at the top
        yield GameLoop(scene=DesignerScene())

if __name__ == "__main__":
    DesignerApp().run()

