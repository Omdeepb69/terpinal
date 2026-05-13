import time
import inspect
from textual.widget import Widget
from textual.strip import Strip
from textual import events
from rich.segment import Segment
from rich.style import Style
from .render import DrawBuffer
from .physics import PhysicsWorld
from ..ui.manager import UIManager, Layer
from ..ui.theme import ThemeManager

class GameScene:
    PHYSICS_HZ = 120
    RENDER_HZ = 30
    FRAME_SKIP = 1 # 1 = render every frame, 2 = render every 2nd frame

    def __init__(self):
        self.physics = PhysicsWorld(80, 50)
        self.spawn = self.physics.spawn
        self.tm = ThemeManager()
        self.ui = UIManager(self.tm.current)
        self.Layer = Layer # For easy access in subclasses
        
    def on_start(self): pass
    def on_update(self, dt: float): pass
    def on_render(self, buf: DrawBuffer) -> None: pass
    def on_key(self, key: str): pass
    def on_mouse_down(self, x: float, y: float, button: int): pass
    def on_mouse_move(self, x: float, y: float): pass
    def on_mouse_up(self, x: float, y: float, button: int): pass

class GameLoop(Widget):
    """Real Fixed-timestep GameLoop with Backward Compatibility for old signatures."""
    DEFAULT_CSS = "GameLoop { height: 1fr; width: 1fr; }"
    can_focus = True
    _style_cache = {}

    @classmethod
    def get_style(cls, c1, c2):
        key = (tuple(c1), tuple(c2))
        if key not in cls._style_cache:
            from rich.color import Color
            cls._style_cache[key] = Style(
                color=Color.from_rgb(c1[0], c1[1], c1[2]),
                bgcolor=Color.from_rgb(c2[0], c2[1], c2[2])
            )
        return cls._style_cache[key]
    
    def __init__(self, scene: GameScene, **kwargs):
        # Handle render_fps vs RENDER_HZ naming conflict in old examples
        if "render_fps" in kwargs:
            scene.RENDER_HZ = kwargs.pop("render_fps")
            
        super().__init__(**kwargs)
        self.scene = scene
        self._accumulator = 0.0
        self._last_time = time.time()
        self.dt = 1.0 / self.scene.PHYSICS_HZ
        self.render_hz = self.scene.RENDER_HZ
        self._draw_buffer = None
        self._tick_count = 0
        
        # Telemetry
        self.fps = 0
        self.ups = 0
        self.physics_ms = 0.0
        self.render_ms = 0.0
        self._frame_count = 0
        self._update_count = 0
        self._last_telemetry_time = time.time()
        
        # Inspection for backward compatibility
        self._on_render_takes_arg = len(inspect.signature(self.scene.on_render).parameters) > 0

    def on_mount(self):
        self.scene.on_start()
        self.set_interval(1.0/self.render_hz, self._tick_render)
        self.focus()
        
    def on_resize(self, event):
        new_w, new_h = self.size.width, self.size.height * 2
        self.scene.physics.resize(new_w, new_h, self.dt)
        self._draw_buffer = DrawBuffer(int(new_w), int(new_h))

    def _tick_render(self):
        now = time.time()
        frame_time = min(now - self._last_time, 0.05)
        self._last_time = now
        self._accumulator += frame_time
        
        # Physics Update
        start_phys = time.time()
        while self._accumulator >= self.dt:
            self.scene.physics.step(self.dt)
            self.scene.on_update(self.dt)
            self._accumulator -= self.dt
            self._update_count += 1
        self.physics_ms = (time.time() - start_phys) * 1000
            
        # Render Update with Frame Skipping
        self._tick_count += 1
        if self._draw_buffer and self._tick_count % self.scene.FRAME_SKIP == 0:
            start_render = time.time()
            
            # Compatibility Logic
            if self._on_render_takes_arg:
                res = self.scene.on_render(self._draw_buffer)
            else:
                res = self.scene.on_render()
                
            if isinstance(res, list):
                # User returned a raw buffer list (old style)
                # Copy into our internal buffer
                for y in range(min(len(res), self._draw_buffer.height)):
                    row = res[y]
                    target_row = self._draw_buffer.buffer[y]
                    for x in range(min(len(row), self._draw_buffer.width)):
                        target_row[x] = row[x]
            
            self.scene.ui.render(self._draw_buffer, now)
            self._draw_buffer.apply_filters()
            self.render_ms = (time.time() - start_render) * 1000
            self.refresh()
            self._frame_count += 1
        
        # Telemetry update
        if now - self._last_telemetry_time >= 1.0:
            self.fps = self._frame_count
            self.ups = self._update_count
            self._frame_count = 0
            self._update_count = 0
            self._last_telemetry_time = now
            if self.physics_ms > 10 and self.scene.FRAME_SKIP == 1:
                self.scene.FRAME_SKIP = 2
            elif self.physics_ms < 5 and self.scene.FRAME_SKIP == 2:
                self.scene.FRAME_SKIP = 1

    def on_key(self, event: events.Key):
        # 1. UI Manager handles input first (Routing Priority)
        if self.scene.ui.handle_input(event.key):
            return # Input consumed by UI
            
        # 2. Scene handles input fallback
        self.scene.on_key(event.key)

    def on_mouse_move(self, event: events.MouseMove):
        self.scene.on_mouse_move(event.x, event.y * 2)

    def on_mouse_down(self, event: events.MouseDown):
        self.scene.on_mouse_down(event.x, event.y * 2, event.button)

    def on_mouse_up(self, event: events.MouseUp):
        self.scene.on_mouse_up(event.x, event.y * 2, event.button)

    def render_line(self, y: int) -> Strip:
        if not self._draw_buffer: return Strip([])
        
        buf = self._draw_buffer
        pixels = buf.pixels
        py1, py2 = y * 2, y * 2 + 1
        
        if py1 >= pixels.shape[0]: return Strip([])
        
        # Pull data as lists to avoid NumPy overhead in the loop
        s1 = pixels[py1].tolist()
        s2 = pixels[py2].tolist() if py2 < pixels.shape[0] else s1
        
        width = min(len(s1), self.size.width)
        overlay = buf.text_overlay
        
        segments = []
        get_style = self.get_style
        
        last_style = None
        last_text = ""
        
        # Hot loop optimization with segment merging
        for x in range(width):
            entry = overlay.get((x, y))
            if entry:
                ch, fg, bg = entry
                if bg is None:
                    c1, c2 = s1[x], s2[x]
                    bg = ((c1[0] + c2[0]) >> 1, (c1[1] + c2[1]) >> 1, (c1[2] + c2[2]) >> 1)
                style = get_style(fg, bg)
            else:
                ch = "▀"
                style = get_style(s1[x], s2[x])
            
            if style == last_style:
                last_text += ch
            else:
                if last_style is not None:
                    segments.append(Segment(last_text, last_style))
                last_style = style
                last_text = ch
        
        if last_style is not None:
            segments.append(Segment(last_text, last_style))
            
        return Strip(segments)

