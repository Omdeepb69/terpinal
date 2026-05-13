import time
from typing import List, Optional, Any
from enum import Enum, auto

class Layer(Enum):
    BACKGROUND = 0
    SCENE = 1
    UI = 2
    OVERLAY = 3

class UIManager:
    def __init__(self, theme):
        self.theme = theme
        self.components: List[Any] = []
        self.focused_component: Optional[Any] = None
        self.hovered_component: Optional[Any] = None
        self.active_overlay: Optional[Any] = None
        
    def add(self, component: Any, layer: Layer = Layer.UI):
        component.layer = layer
        self.components.append(component)
        self._sort_components()
        return component

    def remove(self, component: Any):
        if component in self.components:
            self.components.remove(component)
            if self.focused_component == component:
                self.focused_component = None
            if self.active_overlay == component:
                self.active_overlay = None

    def _sort_components(self):
        # Sort by layer first, then z_index
        self.components.sort(key=lambda c: (c.layer.value, c.z_index))

    def handle_input(self, key: str) -> bool:
        """
        Input Routing Layer:
        1. Global Overlay (Menu, Dialog, Palette)
        2. Focused UI Component
        Returns True if input was consumed.
        """
        # 1. Aggressive Overlay Trap
        if self.active_overlay and getattr(self.active_overlay, 'visible', False):
            # Overlay fully captures input, if it doesn't process it, we still swallow it 
            # to prevent bleeding into background components, unless explicitly desired.
            self.active_overlay.on_key(key)
            return True
            
        # 2. Focused Component
        if self.focused_component and getattr(self.focused_component, 'visible', False):
            return self.focused_component.on_key(key)
            
        return False

    def handle_mouse(self, x: int, y: int, action: str) -> bool:
        """Mouse routing (Hover/Click)"""
        # Iterate reversed (top-to-bottom)
        for c in reversed(self.components):
            if not c.visible: continue
            if c.x <= x < c.x + c.width and c.y <= y < c.y + c.height:
                self.hovered_component = c
                if action == "down":
                    self.set_focus(c)
                return c.on_mouse(x, y, action)
        return False

    def set_focus(self, component: Any):
        if self.focused_component:
            self.focused_component.focused = False
        self.focused_component = component
        if component:
            component.focused = True

    def render(self, buf, t: float):
        # Guaranteed order: Background -> Scene -> UI -> Overlay
        # (Scene is usually rendered by the GameLoop before UI.render)
        for c in self.components:
            if c.visible:
                c.render(buf, t, self.theme)
