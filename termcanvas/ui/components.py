"""
Premium UI Components for TermCanvas.
Uses buf.text() for native terminal-density text (1 char = 1 column).
Pixel rects for backgrounds/borders. Compact, Linear/Raycast-inspired.
"""
import numpy as np
import time
from typing import Tuple, List, Optional, Dict, Any
from .fonts import PixelFont, FontStyle
from .theme import Theme
from .utils import clamp

# ── Easing ────────────────────────────────────────────

def ease_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t

def lerp_color(c1, c2, t: float):
    t = clamp(t, 0.0, 1.0)
    return (int(c1[0]+(c2[0]-c1[0])*t), int(c1[1]+(c2[1]-c1[1])*t), int(c1[2]+(c2[2]-c1[2])*t))

# ── Text cache (for bitmap font compat) ──────────────

class TextCache:
    __slots__ = ('font', '_c', '_max')
    def __init__(self, font: PixelFont, max_entries: int = 192):
        self.font = font
        self._c: Dict[tuple, np.ndarray] = {}
        self._max = max_entries
    def get(self, text: str, color: Tuple[int,int,int]) -> np.ndarray:
        key = (text, color)
        v = self._c.get(key)
        if v is not None: return v
        if len(self._c) >= self._max:
            ks = list(self._c.keys())
            for k in ks[:len(ks)//2]: del self._c[k]
        arr = self.font.render_text(text, color)
        self._c[key] = arr
        return arr
    def measure(self, text: str): return self.font.measure(text)
    def invalidate(self): self._c.clear()

# ── Base ──────────────────────────────────────────────

class Component:
    """Base class for all UI components."""
    def __init__(self, x: int = 0, y: int = 0, w: int = 0, h: int = 0):
        self.x, self.y, self.width, self.height = x, y, w, h
        self.visible = True
        self.z_index = 0
        self.focused = False
        self.hovered = False
        self.active = False
        self.disabled = False
        self.layer = None
        self.children: List['Component'] = []
        self._anim_t = 0.0

    def add(self, child: 'Component') -> 'Component':
        self.children.append(child)
        return child

    def render(self, buf, t: float, theme: Theme):
        if not self.visible: return
        self._render_self(buf, t, theme)
        for child in self.children:
            if child.visible:
                # Basic offset translation could be done here, 
                # but currently components manage absolute positions or compute them.
                child.render(buf, t, theme)

    def _render_self(self, buf, t: float, theme: Theme):
        pass

    def on_key(self, key: str) -> bool:
        if self.disabled: return False
        # Route to focused child first
        for child in reversed(self.children):
            if child.focused and child.on_key(key):
                return True
        return self._on_key_self(key)

    def _on_key_self(self, key: str) -> bool:
        return False

    def on_mouse(self, x: int, y: int, action: str) -> bool:
        if self.disabled: return False
        # Route to children
        for child in reversed(self.children):
            if child.on_mouse(x, y, action):
                return True
        return False

# ── Core Primitives (Step 1) ──────────────────────────

class Label(Component):
    """Typography primitive. Renders native text."""
    def __init__(self, text: str, variant: str = "normal", x=0, y=0):
        super().__init__(x, y)
        self._text = text
        self.variant = variant
        self.width = len(text)
        self.height = 2  # 1 terminal row = 2 pixel rows

    @property
    def text(self): return self._text
    @text.setter
    def text(self, v):
        if v != self._text:
            self._text = v
            self.width = len(v)

    def _render_self(self, buf, t: float, theme: Theme):
        color = theme.rgb("text")
        if self.variant == "muted": color = theme.rgb("muted")
        elif self.variant == "emphasis": color = theme.rgb("accent")
        elif self.variant == "danger": color = theme.rgb("error")
        elif self.variant == "success": color = theme.rgb("success")
        
        trow = self.y // 2
        buf.text(self.x, trow, self._text, color)

class Button(Component):
    """Interactive button primitive."""
    def __init__(self, label: str, variant: str = "primary", x=0, y=0, w=0, on_click=None):
        self.label = label
        self.variant = variant
        self.on_click = on_click
        h = 2 # 1 row tall visually
        w = w or (len(label) + 4) # padding 2 on each side
        super().__init__(x, y, w, h)

    def _render_self(self, buf, t: float, theme: Theme):
        # Target animation state
        target_anim = 1.0 if (self.hovered or self.focused or self.active) else 0.0
        self._anim_t += (target_anim - self._anim_t) * 0.2

        bg = theme.rgb("surface")
        accent = theme.rgb("accent")
        
        # Variants logic
        if self.variant == "primary":
            base_bg = lerp_color(bg, accent, 0.15)
            hover_bg = lerp_color(bg, accent, 0.3)
        elif self.variant == "danger":
            err = theme.rgb("error")
            base_bg = lerp_color(bg, err, 0.15)
            hover_bg = lerp_color(bg, err, 0.3)
            accent = err
        else: # ghost / secondary
            base_bg = bg
            hover_bg = lerp_color(bg, (255,255,255), 0.1)

        current_bg = lerp_color(base_bg, hover_bg, self._anim_t)
        if self.active:
            current_bg = lerp_color(current_bg, (0,0,0), 0.2) # Darken when pressed

        # Background
        buf.rect(self.x, self.y, self.width, self.height, current_bg, filled=True)
        
        # Border indication for focus
        if self.focused:
            buf.rect(self.x, self.y, 1, self.height, accent, filled=True) # left accent bar

        # Text
        trow = self.y // 2
        text_color = (255,255,255) if (self.focused or self.hovered) else theme.rgb("text")
        # Center text
        tx = self.x + max(1, (self.width - len(self.label)) // 2)
        ty = trow if not self.active else trow # native text can't easily sub-pixel shift Y
        buf.text(tx, ty, self.label, text_color, current_bg, clip_x=self.x, clip_w=self.width)

    def _on_key_self(self, key: str) -> bool:
        if key in ("enter", " "):
            self.active = True
            if self.on_click: self.on_click()
            # Simple active flash release is handled in next frames usually, but we fake it for keys
            return True
        return False

class Input(Component):
    """Single line text input."""
    def __init__(self, placeholder: str = "", x=0, y=0, w=20, password: bool = False):
        super().__init__(x, y, w, 2)
        self.placeholder = placeholder
        self.value = ""
        self.password = password

    def _render_self(self, buf, t: float, theme: Theme):
        target_anim = 1.0 if self.focused else 0.0
        self._anim_t += (target_anim - self._anim_t) * 0.2

        bg = theme.rgb("base")
        border = lerp_color(theme.rgb("border"), theme.rgb("accent"), self._anim_t)

        buf.rect(self.x, self.y, self.width, self.height, bg, filled=True)
        
        # Border
        if self.focused:
            buf.rect(self.x, self.y, self.width, 1, border, filled=True) # Bottom border

        display_text = ("*" * len(self.value)) if self.password else self.value
        trow = self.y // 2

        if not self.value and not self.focused:
            buf.text(self.x + 1, trow, self.placeholder[:self.width-2], theme.rgb("muted"), bg)
        else:
            # Shift text if it overflows
            max_chars = self.width - 3
            if len(display_text) > max_chars:
                display_text = "…" + display_text[-(max_chars-1):]
            
            buf.text(self.x + 1, trow, display_text, theme.rgb("text"), bg)
            
            # Cursor
            if self.focused and int(time.time() * 2) % 2 == 0:
                cx = self.x + 1 + len(display_text)
                if cx < self.x + self.width - 1:
                    buf.rect(cx, self.y, 1, self.height, theme.rgb("accent"), filled=True)

    def _on_key_self(self, key: str) -> bool:
        if not self.focused: return False
        if key == "backspace":
            self.value = self.value[:-1]
            return True
        elif len(key) == 1:
            self.value += key
            return True
        return False

class Card(Component):
    """Container with elevated background and optional title."""
    def __init__(self, title: str = "", x=0, y=0, w=0, h=0):
        super().__init__(x, y, w, h)
        self.title = title

    def _render_self(self, buf, t: float, theme: Theme):
        bg = lerp_color(theme.rgb("surface"), (255,255,255), 0.03)
        buf.rect(self.x, self.y, self.width, self.height, bg, filled=True)
        buf.clear_text_rect(self.x, self.y, self.width, self.height)

        # Draw border
        trow_start = self.y // 2
        trow_end = (self.y + self.height) // 2
        
        border_c = theme.rgb("border")
        
        # Top and Bottom borders
        buf.text(self.x, trow_start, "┌" + "─" * (self.width - 2) + "┐", border_c, None)
        buf.text(self.x, trow_end - 1, "└" + "─" * (self.width - 2) + "┘", border_c, None)
        
        # Side borders
        for r in range(trow_start + 1, trow_end - 1):
            buf.text(self.x, r, "│", border_c, None)
            buf.text(self.x + self.width - 1, r, "│", border_c, None)

        if self.title:
            # Header line
            hdr_bg = lerp_color(bg, theme.rgb("accent"), 0.1)
            buf.rect(self.x + 1, self.y + 2, self.width - 2, 2, hdr_bg, filled=True)
            buf.text(self.x + 2, trow_start + 1, self.title, theme.rgb("text"), hdr_bg, clip_x=self.x, clip_w=self.width)


# ── Composition Components (Step 2) ──────────────────

class Container(Component):
    """Invisible grouping container for layout."""
    def _render_self(self, buf, t: float, theme: Theme):
        pass

class Tabs(Component):
    """Horizontal tabs for view switching."""
    def __init__(self, labels: List[str], x=0, y=0, w=0, on_change=None):
        super().__init__(x, y, w, 2)
        self.labels = labels
        self.active_idx = 0
        self.on_change = on_change

    def _render_self(self, buf, t: float, theme: Theme):
        bg = theme.rgb("surface")
        accent = theme.rgb("accent")
        muted = theme.rgb("muted")
        
        cx = self.x
        trow = self.y // 2
        
        for i, label in enumerate(self.labels):
            lw = len(label) + 2
            is_active = (i == self.active_idx)
            is_focused = self.focused and is_active
            
            # Bottom border for active tab
            if is_active:
                buf.rect(cx, self.y + 1, lw, 1, accent, filled=True)
            
            tc = (255,255,255) if is_active else muted
            buf.text(cx + 1, trow, label, tc, bg)
            cx += lw + 1

    def _on_key_self(self, key: str) -> bool:
        if not self.focused: return False
        if key == "left":
            self.active_idx = max(0, self.active_idx - 1)
            if self.on_change: self.on_change(self.active_idx)
            return True
        elif key == "right":
            self.active_idx = min(len(self.labels) - 1, self.active_idx + 1)
            if self.on_change: self.on_change(self.active_idx)
            return True
        return False

class TabPanel(Component):
    """Container that only renders the active child."""
    def __init__(self, tabs_component: Tabs, x=0, y=0, w=0, h=0):
        super().__init__(x, y, w, h)
        self.tabs = tabs_component

    def render(self, buf, t: float, theme: Theme):
        if not self.visible: return
        self._render_self(buf, t, theme)
        idx = self.tabs.active_idx
        if 0 <= idx < len(self.children):
            child = self.children[idx]
            if child.visible: child.render(buf, t, theme)
            
    def on_key(self, key: str) -> bool:
        idx = self.tabs.active_idx
        if 0 <= idx < len(self.children):
            if self.children[idx].on_key(key): return True
        return False

def ease_out_back(t: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2)

def ease_in_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2

class Sidebar(Card):
    """Vertical navigation sidebar with sections and gradients."""
    def __init__(self, sections: List[Dict], x=0, y=0, w=22, h=0, on_change=None):
        super().__init__("", x, y, w, h)
        self.sections = sections
        self.on_change = on_change
        
        # Flatten items for indexing
        self.flat_items = []
        for s in sections:
            for item in s.get("items", []):
                self.flat_items.append({"header": s.get("header"), "label": item})
        self.active_idx = 0

    def _render_self(self, buf, t: float, theme: Theme):
        # Draw the card base (Slate background)
        buf.rect(self.x, self.y, self.width, self.height, theme.rgb("base"), filled=True)
        buf.clear_text_rect(self.x, self.y, self.width, self.height)
        
        # Steel Border
        border_c = theme.rgb("border")
        buf.rect(self.x, self.y, self.width, self.height, border_c, filled=False)
        
        accent = theme.rgb("accent")
        pink = (236, 72, 153) # Tailwind Pink 500
        muted = theme.rgb("muted")
        bg_color = theme.rgb("base")
        
        current_y = self.y // 2 + 1
        item_counter = 0
        
        for s in self.sections:
            # Header
            if s.get("header"):
                buf.text(self.x + 2, current_y, s["header"].upper(), muted, None)
                current_y += 1
            
            for item in s.get("items", []):
                is_active = (item_counter == self.active_idx)
                if is_active:
                    # Horizontal gradient overlay: from rgba(56, 189, 248, 0.15) to transparent
                    # Transparent here means blending with the base background color
                    sel_start = (int(accent[0]*0.15 + bg_color[0]*0.85), 
                                 int(accent[1]*0.15 + bg_color[1]*0.85), 
                                 int(accent[2]*0.15 + bg_color[2]*0.85))
                    buf.rect_gradient(self.x + 1, current_y * 2, self.width - 2, 2, sel_start, bg_color, "horizontal")
                    
                    # Vertical Pink-to-Cyan indicator bar (3px wide)
                    buf.rect_gradient(self.x + 1, current_y * 2, 3, 2, pink, accent, "vertical")
                    
                    buf.text(self.x + 5, current_y, item, (255,255,255), None)
                else:
                    buf.text(self.x + 5, current_y, item, theme.rgb("text"), None)
                
                item_counter += 1
                current_y += 1
            current_y += 1 # spacer

        # Bottom Profile Section (Pinned)
        prof_h = 8
        prof_py = self.y + self.height - prof_h - 1
        # Pinned background gradient (#1e293b to #0f172a)
        buf.rect_gradient(self.x + 1, prof_py, self.width - 2, prof_h, (30, 41, 59), (15, 23, 42), "vertical")
        buf.rect(self.x + 1, prof_py, self.width - 2, 1, (50, 60, 80), filled=True) # Top highlight line
        
        buf.text(self.x + 3, prof_py // 2 + 1, "SYSTEM ADMIN", (255,255,255), None)
        buf.text(self.x + 3, prof_py // 2 + 2, "ROOT@NIKAME", muted, None)

    def _on_key_self(self, key: str) -> bool:
        if not self.focused: return False
        if key == "up":
            self.active_idx = max(0, self.active_idx - 1)
            if self.on_change: self.on_change(self.active_idx)
            return True
        elif key == "down":
            self.active_idx = min(len(self.flat_items) - 1, self.active_idx + 1)
            if self.on_change: self.on_change(self.active_idx)
            return True
        return False

class AreaChart(Component):
    """Modern area chart with vertical Cyan-to-Transparent gradients."""
    def __init__(self, data: List[float], x=0, y=0, w=0, h=0, color=None):
        super().__init__(x, y, w, h)
        self.data = data
        self.color = color
        self._anim_h = 1.0

    def _render_self(self, buf, t: float, theme: Theme):
        if not self.data or self.width <= 0: return
        
        target_h = 1.0 if self.hovered else 0.85
        self._anim_h += (target_h - self._anim_h) * 0.1
        
        bg = theme.rgb("surface")
        buf.rect(self.x, self.y, self.width, self.height, bg, filled=True)
        
        accent = self.color or theme.rgb("accent")
        bg_base = theme.rgb("base")
        
        # Resample
        chunk_size = max(1, len(self.data) / self.width)
        sampled = []
        for i in range(self.width):
            start = int(i * chunk_size)
            end = int((i + 1) * chunk_size)
            slice_data = self.data[start:end]
            if slice_data:
                sampled.append(sum(slice_data) / len(slice_data))
            else:
                sampled.append(0)
        
        max_v = max(sampled) if sampled else 1
        rng = max(1e-6, max_v)
        
        for i, val in enumerate(sampled):
            norm = val / rng
            bh = int(norm * self.height * self._anim_h)
            if bh > 0:
                # Vertical Cyan-to-Transparent (Base BG) gradient
                buf.rect_gradient(self.x + i, self.y + self.height - bh, 1, bh, accent, bg_base, "vertical")

class ToastManager(Component):
    """Slide-in notifications with smooth cubic animation and wide accent bar."""
    def __init__(self):
        super().__init__()
        self.toasts: List[Dict] = []
        self.max_toasts = 4

    def add_toast(self, msg: str, duration: float = 3.0, kind: str = "info"):
        self.toasts.append({"msg": msg, "t0": time.time(), "dur": duration, "kind": kind})
        if len(self.toasts) > self.max_toasts:
            self.toasts.pop(0)

    def render(self, buf, t: float, theme: Theme):
        now = time.time()
        self.toasts = [x for x in self.toasts if now - x["t0"] < x["dur"]]
        if not self.toasts: return

        term_h = buf.height // 2
        base_row = term_h - 2

        for toast in reversed(self.toasts):
            elapsed = now - toast["t0"]
            remaining = toast["dur"] - elapsed
            
            # Entry animation: smooth ease-in-out-cubic
            slide_t = min(1.0, elapsed / 0.6)
            slide = ease_in_out_cubic(slide_t)
            
            fade = 1.0 if remaining > 0.4 else max(0.0, remaining / 0.4)

            msg = toast["msg"]
            tw = len(msg) + 8 # Extra padding
            target_x = buf.width - tw - 2
            bx = int(lerp(buf.width + 5, target_x, slide))
            
            if base_row < 0: continue
            py = base_row * 2
            
            # Surface background with subtle vertical gradient
            bg_top = theme.rgb("surface")
            bg_bot = theme.rgb("base")
            buf.rect_gradient(bx, py, tw, 2, bg_top, bg_bot, "vertical")
            
            # Wide Accent bar (4 pixels wide)
            bar_colors = {"info": theme.rgb("accent"), "success": theme.rgb("success"),
                          "error": theme.rgb("error"), "warning": theme.rgb("warning")}
            bar_c = bar_colors.get(toast["kind"], theme.rgb("accent"))
            buf.rect(bx, py, 4, 2, bar_c, filled=True)
            
            # Text
            fc = tuple(int(c * fade) for c in theme.rgb("text"))
            buf.text(bx + 6, base_row, msg, fc, None, clip_x=bx, clip_w=tw)
            
            # Steel border
            buf.rect(bx, py, tw, 2, theme.rgb("border"), filled=False)
            base_row -= 2 # 1 row space between toasts

class Menu(Component):
    """Floating dropdown/context menu list."""
    def __init__(self, options: List[str], x=0, y=0, w=20, on_select=None):
        h = len(options) * 2 + 2
        super().__init__(x, y, w, h)
        self.options = options
        self.on_select = on_select
        self.selected_idx = 0
        self.visible = False
        self.z_index = 1500

    def show(self):
        self.visible = True
        self.selected_idx = 0

    def hide(self):
        self.visible = False

    def _render_self(self, buf, t: float, theme: Theme):
        bg = lerp_color(theme.rgb("surface"), (255,255,255), 0.05)
        accent = theme.rgb("accent")
        border = theme.rgb("border")
        
        # Clear underneath to prevent text bleeding
        buf.clear_text_rect(self.x, self.y, self.width, self.height)
        
        # Shadow
        buf.rect(self.x + 2, self.y + 2, self.width, self.height, (0,0,0), filled=True)
        # Main Body
        buf.rect(self.x, self.y, self.width, self.height, bg, filled=True)
        
        # Draw border
        trow_start = self.y // 2
        trow_end = (self.y + self.height) // 2
        buf.text(self.x, trow_start, "┌" + "─" * (self.width - 2) + "┐", border, None)
        buf.text(self.x, trow_end - 1, "└" + "─" * (self.width - 2) + "┘", border, None)
        for r in range(trow_start + 1, trow_end - 1):
            buf.text(self.x, r, "│", border, None)
            buf.text(self.x + self.width - 1, r, "│", border, None)
        
        cy = (self.y // 2) + 1
        for i, opt in enumerate(self.options):
            is_sel = (i == self.selected_idx)
            if is_sel:
                sel_bg = lerp_color(bg, accent, 0.2)
                buf.rect(self.x + 1, cy * 2, self.width - 2, 2, sel_bg, filled=True)
                buf.rect(self.x + 1, cy * 2, 1, 2, accent, filled=True)
                buf.text(self.x + 3, cy, opt[:self.width-4], (255,255,255), sel_bg)
            else:
                buf.text(self.x + 3, cy, opt[:self.width-4], theme.rgb("text"), bg)
            cy += 1

    def _on_key_self(self, key: str) -> bool:
        if not self.visible: return False
        if key == "escape":
            self.hide()
            return True
        elif key == "up":
            self.selected_idx = max(0, self.selected_idx - 1)
            return True
        elif key == "down":
            self.selected_idx = min(len(self.options)-1, self.selected_idx + 1)
            return True
        elif key in ("enter", " "):
            self.hide()
            if self.on_select: self.on_select(self.selected_idx)
            return True
        return False

class Dropdown(Button):
    """Button that opens a Menu."""
    def __init__(self, label: str, options: List[str], x=0, y=0, w=0, on_select=None):
        super().__init__(label + " ▼", variant="secondary", x=x, y=y, w=w)
        self.menu = Menu(options, x=x, y=y+2, w=max(w, 20), on_select=self._handle_select)
        self.on_select = on_select
        
    def _handle_select(self, idx):
        if self.on_select: self.on_select(idx)

    def _on_key_self(self, key: str) -> bool:
        if self.menu.visible:
            return self.menu.on_key(key)
        
        if key in ("enter", " "):
            self.menu.show()
            self.active = True
            return True
        return super()._on_key_self(key)

    def render(self, buf, t: float, theme: Theme):
        super().render(buf, t, theme)
        if self.menu.visible:
            # Render menu as an overlay
            self.menu.render(buf, t, theme)

class Dialog(Component):
    """Composable modal dialog container. Dims backdrop."""
    def __init__(self, w=40, h=14):
        super().__init__(0, 0, w, h)
        self.visible = False
        self.z_index = 1000

    def show(self):
        self.visible = True

    def hide(self):
        self.visible = False

    def render(self, buf, t: float, theme: Theme):
        if not self.visible: return
        
        # Backdrop dim
        buf.pixels[:] = (buf.pixels.astype(np.uint16) * 3 // 8).astype(np.uint8)
        buf.dim_text(0.3)

        # Children handle their own positions (assumed to be absolute coordinates)
        super().render(buf, t, theme)

    def on_key(self, key: str) -> bool:
        if not self.visible: return False
        if key == "escape": 
            self.hide()
            return True
        # Trap focus inside dialog
        super().on_key(key)
        return True

# ── Data Components (Step 3) ─────────────────────────

class Pagination(Component):
    """Data navigation component."""
    def __init__(self, total_pages: int, current_page: int = 0, x=0, y=0, w=0, on_change=None):
        super().__init__(x, y, w, 2)
        self.total = max(1, total_pages)
        self.current = max(0, min(current_page, self.total - 1))
        self.on_change = on_change

    def _render_self(self, buf, t: float, theme: Theme):
        bg = theme.rgb("surface")
        accent = theme.rgb("accent")
        text_c = theme.rgb("text")
        muted = theme.rgb("muted")
        
        target_anim = 1.0 if self.focused else 0.0
        self._anim_t += (target_anim - self._anim_t) * 0.2

        buf.rect(self.x, self.y, self.width, self.height, bg, filled=True)
        
        if self.focused:
            buf.rect(self.x, self.y, 1, self.height, accent, filled=True)

        trow = self.y // 2
        cx = self.x + 2
        
        # Prev arrow
        buf.text(cx, trow, "<", text_c if self.current > 0 else muted, bg)
        cx += 2
        
        # Simplified page numbers (e.g. 1 2 ... 10)
        pages = []
        if self.total <= 5:
            pages = list(range(self.total))
        else:
            pages = [0, -1, self.total - 1]
            if self.current > 1: pages.insert(1, self.current - 1)
            if self.current not in pages: pages.insert(pages.index(-1), self.current)
            if self.current < self.total - 2: pages.insert(pages.index(-1), self.current + 1)
            
            # Clean up redundant ellipses
            clean_pages = []
            for p in pages:
                if p == -1 and clean_pages and clean_pages[-1] == -1: continue
                clean_pages.append(p)
            pages = clean_pages

        for p in pages:
            if p == -1:
                buf.text(cx, trow, "..", muted, bg)
                cx += 3
            else:
                is_active = (p == self.current)
                label = str(p + 1)
                lw = len(label)
                if is_active:
                    buf.rect(cx - 1, self.y, lw + 2, 2, lerp_color(bg, accent, 0.2), filled=True)
                    buf.rect(cx - 1, self.y + 1, lw + 2, 1, accent, filled=True) # underline
                    buf.text(cx, trow, label, (255,255,255))
                else:
                    buf.text(cx, trow, label, text_c, bg)
                cx += lw + 2

        # Next arrow
        buf.text(cx, trow, ">", text_c if self.current < self.total - 1 else muted, bg)

    def _on_key_self(self, key: str) -> bool:
        if not self.focused: return False
        changed = False
        if key == "left":
            if self.current > 0:
                self.current -= 1
                changed = True
        elif key == "right":
            if self.current < self.total - 1:
                self.current += 1
                changed = True
                
        if changed and self.on_change:
            self.on_change(self.current)
            return True
        return False

class NativeChart(Component):
    """Highly optimized native text sparkline/bar chart."""
    def __init__(self, data: List[float], x=0, y=0, w=0, h=0, color=None):
        super().__init__(x, y, w, h)
        self.data = data
        self.color = color
        self._bars = [" ", "▂", "▃", "▄", "▅", "▆", "▇", "█"]

    def _render_self(self, buf, t: float, theme: Theme):
        if not self.data or self.width <= 0: return
        
        bg = theme.rgb("surface")
        buf.rect(self.x, self.y, self.width, self.height, bg, filled=True)
        
        color = self.color or theme.rgb("accent")
        trow = self.y // 2
        
        # Resample/chunk data to fit width
        chunk_size = max(1, len(self.data) / self.width)
        sampled = []
        for i in range(self.width):
            start = int(i * chunk_size)
            end = int((i + 1) * chunk_size)
            slice_data = self.data[start:end]
            if slice_data:
                sampled.append(sum(slice_data) / len(slice_data))
            else:
                sampled.append(0)
                
        # Normalize
        min_v = min(sampled) if sampled else 0
        max_v = max(sampled) if sampled else 1
        rng = max(1e-6, max_v - min_v)
        
        for i, val in enumerate(sampled):
            norm = (val - min_v) / rng
            bar_idx = int(norm * (len(self._bars) - 1))
            bar_idx = clamp(bar_idx, 0, len(self._bars) - 1)
            char = self._bars[bar_idx]
            buf.text(self.x + i, trow, char, color, bg)

class Skeleton(Component):
    """Animated loading placeholder."""
    def __init__(self, x=0, y=0, w=0, h=0):
        super().__init__(x, y, w, h)

    def _render_self(self, buf, t: float, theme: Theme):
        bg_base = theme.rgb("surface")
        bg_elevated = lerp_color(bg_base, (255,255,255), 0.05)
        
        # Sine wave animation based on global time
        phase = (time.time() * 2.0) % (2 * np.pi)
        anim = (np.sin(phase) + 1.0) / 2.0 # 0.0 to 1.0
        
        current_bg = lerp_color(bg_base, bg_elevated, anim)
        buf.rect(self.x, self.y, self.width, self.height, current_bg, filled=True)


# ── Virtualized Table (native text) ──────────────────


class VirtualizedTable(Component):
    """Compact data table using native terminal text.
    Coordinates in terminal units: x=col, y=row (terminal rows).
    """
    def __init__(self, columns: List[str], data: List[List[Any]],
                 x=0, y=0, w=0, h=0):
        super().__init__(x, y, w, h)
        self.columns, self.data = columns, data
        self.scroll_y, self.selected_idx = 0, 0
        self._auto = (w == 0)

    def render(self, buf, t: float, theme: Theme):
        if not self.visible: return

        # Terminal dimensions
        term_w = buf.width
        term_h = buf.height // 2

        if self._auto or self.width == 0:
            self.width = term_w - self.x - 1
            self.height = (term_h * 2) - self.y - 2 # pixels

        x, y, w, h = self.x, self.y, self.width, self.height
        
        # terminal row y
        trow = y // 2
        
        # h in terminal rows
        t_h = max(1, h // 2)

        # Colors
        bg     = theme.rgb("surface")
        accent = theme.rgb("accent")
        border = accent if self.focused else theme.rgb("border")
        text_c = theme.rgb("text")
        muted  = theme.rgb("muted")

        # Background (pixel coords)
        px_y = y
        px_h = h
        buf.rect(x, px_y, w, px_h, bg, filled=True)

        # Header background (1 terminal row = 2 pixel rows)
        hdr_bg = lerp_color(bg, accent, 0.15)
        buf.rect(x, px_y, w, 2, hdr_bg, filled=True)

        # Column layout
        col_w = w // len(self.columns)

        # Header text
        for i, col in enumerate(self.columns):
            cx = x + i * col_w + 1
            label = col.upper()[:col_w - 2]
            buf.text(cx, trow, label, accent, hdr_bg, clip_x=x + i*col_w, clip_w=col_w)

        # Separator line (1 pixel)
        buf.rect(x, px_y + 2, w, 1, border, filled=True)

        # Data rows
        vis = t_h - 1  # rows available after header
        start = clamp(self.scroll_y, 0, max(0, len(self.data) - vis))

        for i in range(vis):
            idx = start + i
            if idx >= len(self.data): break
            ry = trow + 1 + i  # terminal row
            sel = (idx == self.selected_idx)

            # Row background
            py = ry * 2
            if sel:
                buf.rect(x, py, w, 2, lerp_color(bg, accent, 0.2), filled=True)
                buf.rect(x, py, 1, 2, accent, filled=True)  # left accent bar
            elif idx % 2 == 0:
                buf.rect(x, py, w, 2, lerp_color(bg, (255,255,255), 0.02), filled=True)

            # Cell text
            rc = (255, 255, 255) if sel else text_c
            row_bg = lerp_color(bg, accent, 0.2) if sel else None
            for j, val in enumerate(self.data[idx]):
                cx = x + j * col_w + 1
                txt = str(val)[:col_w - 2]  # truncate to fit
                buf.text(cx, ry, txt, rc, row_bg, clip_x=x + j*col_w, clip_w=col_w)

        # Scrollbar (pixel coords, right edge)
        total = len(self.data)
        if total > vis and vis > 0:
            sb_area = px_h - 3
            sb_h = max(2, int(sb_area * vis / total))
            sb_y = px_y + 3 + int((sb_area - sb_h) * start / max(1, total - vis))
            buf.rect(x + w - 1, sb_y, 1, sb_h, muted, filled=True)

        # Border (pixel coords)
        buf.rect(x, px_y, w, px_h, border, filled=False)

        # Row counter (bottom-right, native text)
        cnt = f"{self.selected_idx+1}/{total}"
        buf.text(x + w - len(cnt) - 1, trow + t_h - 1, cnt, muted)

    def on_key(self, key: str) -> bool:
        if key == "up":
            self.selected_idx = max(0, self.selected_idx - 1)
        elif key == "down":
            self.selected_idx = min(len(self.data) - 1, self.selected_idx + 1)
        else:
            return False
        vis = max(1, (self.height // 2) - 1)
        if self.selected_idx < self.scroll_y:
            self.scroll_y = self.selected_idx
        elif self.selected_idx >= self.scroll_y + vis:
            self.scroll_y = self.selected_idx - vis + 1
        return True

# ── Command Palette (native text) ────────────────────

class CommandPalette(Component):
    """Raycast-style launcher. Native terminal text."""
    def __init__(self, commands: List[str], w=50):
        super().__init__(w=w)
        self.commands, self.query = commands, ""
        self.results = commands[:6]
        self.selected_idx = 0
        self.visible, self.z_index = False, 2000
        self._t0 = 0.0

    def show(self):
        self.visible, self.query = True, ""
        self.results = self.commands[:6]
        self.selected_idx = 0
        self._t0 = time.time()

    def on_key(self, key: str) -> bool:
        if not self.visible: return False
        if key == "escape": self.visible = False
        elif key == "backspace": self.query = self.query[:-1]
        elif key == "up": self.selected_idx = max(0, self.selected_idx - 1)
        elif key == "down": self.selected_idx = min(len(self.results)-1, self.selected_idx + 1)
        elif key == "enter": self.visible = False
        elif len(key) == 1: self.query += key
        q = self.query.lower()
        self.results = [c for c in self.commands if q in c.lower()][:6]
        self.selected_idx = clamp(self.selected_idx, 0, max(0, len(self.results)-1))
        return True

    def render(self, buf, t: float, theme: Theme):
        if not self.visible: return

        anim = ease_out_cubic(min(1.0, (time.time() - self._t0) * 6.0))
        n = len(self.results)
        # Heights in terminal rows
        full_h = 2 + n  # 1 input + 1 separator + n results
        ah = max(2, int(full_h * anim))

        # Dim backdrop
        buf.pixels[:] = (buf.pixels.astype(np.uint16) * 2 // 5).astype(np.uint8)

        term_w = buf.width
        cx = (term_w - self.width) // 2
        cy = 2  # terminal row
        self.x, self.y = cx, cy * 2
        self.height = ah * 2
        w = self.width

        panel  = theme.rgb("surface")
        accent = theme.rgb("accent")
        base   = theme.rgb("base")
        bord   = theme.rgb("border")

        # Panel background (pixel coords)
        buf.rect(cx, cy * 2, w, ah * 2, panel, filled=True)

        # Input field background
        buf.rect(cx + 1, cy * 2, w - 2, 2, base, filled=True)
        prompt = "> " + self.query + ("_" if int(time.time()*3) % 2 == 0 else " ")
        buf.text(cx + 2, cy, prompt[:w-4], (255,255,255), base, clip_x=cx+1, clip_w=w-2)

        # Separator
        buf.rect(cx + 1, (cy + 1) * 2, w - 2, 1, bord, filled=True)

        # Results
        for i, res in enumerate(self.results):
            ry = cy + 1 + i  # terminal row
            if ry >= cy + ah: break
            sel = (i == self.selected_idx)
            py = ry * 2
            if sel:
                sel_bg = lerp_color(panel, accent, 0.15)
                buf.rect(cx + 1, py, w - 2, 2, sel_bg, filled=True)
                buf.rect(cx + 1, py, 1, 2, accent, filled=True)
                buf.text(cx + 3, ry, res[:w-5], (255,255,255), sel_bg, clip_x=cx+2, clip_w=w-4)
            else:
                buf.text(cx + 3, ry, res[:w-5], theme.rgb("text"), panel, clip_x=cx+2, clip_w=w-4)

        # Border
        buf.rect(cx, cy * 2, w, ah * 2, accent, filled=False)

# ── Legacy compat (visual_showcase.py uses bitmap fonts) ──

class ToggleSwitch(Component):
    def __init__(self, label: str = "", x=0, y=0):
        super().__init__(x, y, 10, 4)
        self.label, self.on, self._anim = label, False, 0.0

    def render(self, buf, t: float, theme: Theme):
        if not self.visible: return
        self._anim += ((1.0 if self.on else 0.0) - self._anim) * 0.15
        track = lerp_color(theme.rgb("border"), theme.rgb("accent"), self._anim)
        buf.rect(self.x, self.y, self.width, self.height, track, filled=True)
        kx = self.x + 1 + int(self._anim * (self.width - 5))
        buf.rect(kx, self.y + 1, 3, self.height - 2, (255,255,255), filled=True)
        if self.label:
            trow = self.y // 2
            buf.text(self.x + self.width + 2, trow, self.label, theme.rgb("text"))

    def on_key(self, key: str) -> bool:
        if key in ("enter", " "):
            self.on = not self.on
            return True
        return False

# ── Legacy compat (visual_showcase.py uses bitmap fonts) ──

class ExtrudedLabel(Component):
    def __init__(self, text, font_style=FontStyle.MINI, size=1, depth=4, x=0, y=0):
        super().__init__(x, y)
        from .text3d import ExtrudedText
        self._et = ExtrudedText(PixelFont(font_style, size), depth=depth)
        self._text, self._cached = text, None
    def render(self, buf, t, theme):
        if not self.visible: return
        if self._cached is None:
            self._et.face_color = theme.rgb("accent")
            self._cached = self._et.render(self._text)
        buf.blit(self.x, self.y, self._cached)

class GlowBox(Component):
    def __init__(self, w=40, h=10, x=0, y=0):
        super().__init__(x, y, w, h)
    def render(self, buf, t, theme):
        if not self.visible: return
        import math
        p = 0.6 + 0.4 * math.sin(t * 3)
        buf.rect(self.x, self.y, self.width, self.height,
                 tuple(int(c*p) for c in theme.rgb("accent")), filled=False)

class TerminalCard(Component):
    def __init__(self, w=60, h=30, title="CARD", x=0, y=0):
        super().__init__(x, y, w, h)
        self.title = title
    def render(self, buf, t, theme):
        if not self.visible: return
        buf.rect(self.x, self.y, self.width, self.height, theme.rgb("surface"), filled=True)
        buf.rect(self.x, self.y, self.width, 2, theme.rgb("accent"), filled=True)
        trow = self.y // 2
        buf.text(self.x + 2, trow, self.title, (255,255,255), theme.rgb("accent"))
        buf.rect(self.x, self.y, self.width, self.height, theme.rgb("border"), filled=False)

class BrailleChart(Component):
    def __init__(self, w=50, h=10, values=None, x=0, y=0):
        super().__init__(x, y, w, h)
        self.values = values or []
    def render(self, buf, t, theme):
        if not self.visible or not self.values: return
        a = theme.rgb("accent"); n = min(len(self.values), self.width)
        mx = max(self.values) if self.values else 1
        for i in range(n):
            bh = max(1, int((self.values[i]/mx)*self.height))
            buf.rect(self.x+i, self.y+self.height-bh, 1, bh, a, filled=True)

class PixelSlider(Component):
    def __init__(self, w=50, x=0, y=0):
        super().__init__(x, y, w, 4)
        self.value = 0.5
    def render(self, buf, t, theme):
        if not self.visible: return
        buf.rect(self.x, self.y+1, self.width, 2, theme.rgb("border"), filled=True)
        fw = int(self.width * clamp(self.value, 0, 1))
        buf.rect(self.x, self.y+1, fw, 2, theme.rgb("accent"), filled=True)
        buf.rect(self.x+fw-2, self.y, 3, 4, (255,255,255), filled=True)
