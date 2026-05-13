#!/usr/bin/env python3
"""
Brutalist Steel MLOps Dashboard Demo.
Showcases the new professional, Slate & Steel aesthetic.
"""
import sys, os, time, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from termcanvas import TermCanvasApp
from termcanvas.game.loop import GameLoop, GameScene
from termcanvas.ui.components import (
    Sidebar, AreaChart, ToastManager, Card, Label, Tabs, TabPanel, Container
)

class BrutalistScene(GameScene):
    def on_start(self):
        self.focusables = []
        
        # 1. Sidebar (Pinned to left, full height)
        sections = [
            {"header": "Infrastructure", "items": ["NIKAME_SYNC", "Object Storage", "Compute Pool"]},
            {"header": "Telemetry", "items": ["CSAQ_DECODER", "Audit Logs", "System Trace"]},
            {"header": "Management", "items": ["GONYAI_MODEL", "Permissions", "Global Config"]},
        ]
        self.sidebar = self.ui.add(Sidebar(sections, x=0, y=0, w=24, h=48))
        self.focusables.append(self.sidebar)
        
        # 2. Main Content Area
        self.tabs = self.ui.add(Tabs(["ANALYTICS", "DEPLOYMENTS", "NETWORK"], x=26, y=2))
        self.focusables.append(self.tabs)
        
        self.panel = self.ui.add(TabPanel(self.tabs, x=26, y=5, w=52, h=40))
        
        # ── Tab 1: Analytics ──
        tab1 = self.panel.add(Container(x=26, y=5, w=52, h=40))
        
        self.cpu_card = tab1.add(Card("CLUSTER LOAD :: CPU", x=26, y=5, w=50, h=18))
        self.cpu_chart = self.cpu_card.add(AreaChart([0]*100, x=28, y=9, w=46, h=12))
        
        self.mem_card = tab1.add(Card("UTILIZATION :: MEMORY", x=26, y=24, w=50, h=18))
        # Use slate color for memory
        self.mem_chart = self.mem_card.add(AreaChart([0]*100, x=28, y=28, w=46, h=12, color=(148, 163, 184)))

        # ── Tab 2: Deployments (Placeholder) ──
        tab2 = self.panel.add(Container(x=26, y=5, w=52, h=40))
        tab2.add(Card("ACTIVE INSTANCES", x=26, y=5, w=50, h=37))
        tab2.add(Label("No active deployments in this cluster.", variant="muted", x=28, y=9))

        # Global Overlays
        self.toasts = self.ui.add(ToastManager(), layer=self.Layer.OVERLAY)
        self.toasts.add_toast("CONNECTED TO CLUSTER-01", kind="success")
        
        # Help Footer
        self.ui.add(Label("TAB: NAVIGATE | ENTER: SELECT | T: PING TOAST | Q: QUIT", variant="muted", x=26, y=45))

        # Initial Focus
        self._focus_idx = 0
        self.ui.set_focus(self.sidebar)

    def on_key(self, key: str):
        if key == "tab":
            self.focusables[self._focus_idx].focused = False
            self._focus_idx = (self._focus_idx + 1) % len(self.focusables)
            target = self.focusables[self._focus_idx]
            target.focused = True
            self.ui.set_focus(target)
            return
            
        if key == "t":
            kinds = ["info", "success", "warning", "error"]
            k = random.choice(kinds)
            self.toasts.add_toast(f"System Notification: {k.upper()}", kind=k)
        elif key == "q":
            import sys
            sys.exit(0)

    def on_update(self, dt: float):
        t = time.time()
        # Simulated live data with multiple sine waves for "realism"
        self.cpu_chart.data = [
            50 + 30 * math.sin(i * 0.1 + t * 3.0) + 
            10 * math.sin(i * 0.3 + t * 5.0) + 
            random.uniform(-2, 2)
            for i in range(100)
        ]
        
        self.mem_chart.data = [
            60 + 20 * math.cos(i * 0.05 + t * 1.5) + 
            5 * math.sin(i * 0.4) + 
            random.uniform(-1, 1)
            for i in range(100)
        ]
        super().on_update(dt)

    def render(self, buf):
        # Base background
        bg = self.app.theme.rgb("base")
        buf.rect(0, 0, buf.width, buf.height, bg, filled=True)
        
        # Professional soft vignette (Radial Gradient)
        # We can simulate this with a large gradient circle or just leave it clean
        
        super().render(buf)

class MLOpsApp(TermCanvasApp):
    def __init__(self):
        super().__init__(theme="BRUTALIST_STEEL")
        
    def compose(self):
        yield GameLoop(scene=BrutalistScene(), render_fps=24)

if __name__ == "__main__":
    MLOpsApp().run()
