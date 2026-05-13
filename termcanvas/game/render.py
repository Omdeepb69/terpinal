import math
import numpy as np
from typing import List, Tuple, Callable, Optional
from .physics import Body, Constraint

RGB = Tuple[int, int, int]
FilterFunc = Callable[[int, int, RGB], RGB]

class DrawBuffer:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        # Internal buffer as a NumPy array (H, W, 3) for speed
        self.pixels = np.zeros((height, width, 3), dtype=np.uint8)
        self.filters: List[FilterFunc] = []
        # Text overlay: dict of (col, row) -> (char, fg_rgb, bg_rgb_or_None)
        # row is in TERMINAL rows (not pixel rows)
        self.text_overlay: dict = {}

    def clear(self, color: RGB = (0, 0, 0)):
        self.pixels[:] = color
        self.text_overlay.clear()

    def text(self, col: int, row: int, string: str, fg: RGB, bg: RGB = None,
             clip_x: int = 0, clip_w: int = 0):
        """Place real terminal text at (col, row) in terminal coordinates.
        row is in terminal rows (each = 2 pixel rows).
        col is in terminal columns (each = 1 pixel column).
        clip_x/clip_w: horizontal clip region (0 = no clip).
        """
        for i, ch in enumerate(string):
            cx = col + i
            if cx < 0 or cx >= self.width: continue
            if clip_w > 0 and (cx < clip_x or cx >= clip_x + clip_w): continue
            self.text_overlay[(cx, row)] = (ch, fg, bg)

    def clear_text_rect(self, x: int, y: int, w: int, h: int):
        """Clear text overlay entries within a pixel bounding box.
        x, y, w, h are in PIXELS (y and h correspond to terminal rows * 2).
        """
        min_row = y // 2
        max_row = (y + h) // 2
        min_col = x
        max_col = x + w
        
        # Collect keys to delete
        to_delete = []
        for (col, row) in self.text_overlay.keys():
            if min_col <= col < max_col and min_row <= row <= max_row:
                to_delete.append((col, row))
                
        for k in to_delete:
            del self.text_overlay[k]
            
    def dim_text(self, factor: float = 0.5):
        """Dim all foreground text colors in the overlay."""
        for k, (ch, fg, bg) in self.text_overlay.items():
            if fg is not None:
                dimmed_fg = (int(fg[0] * factor), int(fg[1] * factor), int(fg[2] * factor))
                self.text_overlay[k] = (ch, dimmed_fg, bg)

    def pixel(self, x: int, y: int, color: RGB):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y, x] = color

    def blit(self, x: int, y: int, source: np.ndarray, alpha: bool = True, clip: Optional[Tuple[int, int, int, int]] = None):
        """Blit a source array (RGBA or RGB) onto the buffer with clipping.
        clip: (cx, cy, cw, ch) in buffer coordinates.
        """
        h, w = source.shape[:2]
        
        # Clipping logic against buffer
        bx1, by1 = max(0, x), max(0, y)
        bx2, by2 = min(self.width, x + w), min(self.height, y + h)
        
        # Clipping against explicit clip rect
        if clip:
            cx, cy, cw, ch = clip
            bx1 = max(bx1, cx)
            by1 = max(by1, cy)
            bx2 = min(bx2, cx + cw)
            by2 = min(by2, cy + ch)
        
        if bx1 >= bx2 or by1 >= by2: return
        
        # Source coordinates
        sx1, sy1 = bx1 - x, by1 - y
        sx2, sy2 = sx1 + (bx2 - bx1), sy1 + (by2 - by1)
        
        src_chunk = source[sy1:sy2, sx1:sx2]
        if alpha and src_chunk.shape[2] == 4:
            # Alpha blending
            alpha_mask = src_chunk[:, :, 3:4] / 255.0
            dst_chunk = self.pixels[by1:by2, bx1:bx2]
            self.pixels[by1:by2, bx1:bx2] = (src_chunk[:, :, :3] * alpha_mask + dst_chunk * (1.0 - alpha_mask)).astype(np.uint8)
        else:
            self.pixels[by1:by2, bx1:bx2] = src_chunk[:, :, :3]

    def add_filter(self, f: FilterFunc):
        self.filters.append(f)

    def apply_filters(self, t: float = 0):
        # If filters are numpy-aware, we can pass the whole array
        for f in self.filters:
            if hasattr(f, "vectorized"):
                f.vectorized(self.pixels, t)
            else:
                # Fallback for simple functions (slow)
                for y in range(self.height):
                    for x in range(self.width):
                        self.pixels[y, x] = f(x, y, self.pixels[y, x])

    def circle(self, cx: float, cy: float, radius: float, color: RGB, filled: bool = True):
        if cx + radius < 0 or cx - radius > self.width or cy + radius*0.5 < 0 or cy - radius*0.5 > self.height:
            return
            
        rx, ry = radius, radius * 0.5
        if rx < 0.5: return 
        
        min_x, max_x = int(cx - rx), int(cx + rx)
        min_y, max_y = int(cy - ry), int(cy + ry)
        
        min_y = max(0, min_y); max_y = min(self.height - 1, max_y)
        min_x = max(0, min_x); max_x = min(self.width - 1, max_x)
        
        for y in range(min_y, max_y + 1):
            dy = (y - cy) / ry if ry > 0 else 0
            dy_sq = dy*dy
            if dy_sq > 1.0: continue
            
            # Optimized row fill using numpy slicing
            dx_max = math.sqrt(1.0 - dy_sq) * rx
            x_start = max(min_x, int(cx - dx_max))
            x_end = min(max_x, int(cx + dx_max))
            
            if filled:
                self.pixels[y, x_start:x_end+1] = color
            else:
                # Outline is harder to vectorize simply, keep for now
                for x in range(x_start, x_end + 1):
                    dx = (x - cx) / rx if rx > 0 else 0
                    d = dx*dx + dy_sq
                    if d >= 0.8: self.pixels[y, x] = color

    def line(self, x1: float, y1: float, x2: float, y2: float, color: RGB):
        if max(x1, x2) < 0 or min(x1, x2) > self.width or max(y1, y2) < 0 or min(y1, y2) > self.height:
            return
            
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        sx, sy = (1 if x1 < x2 else -1), (1 if y1 < y2 else -1)
        err = dx - dy
        while True:
            if 0 <= x1 < self.width and 0 <= y1 < self.height:
                self.pixels[y1, x1] = color
            if x1 == x2 and y1 == y2: break
            e2 = 2 * err
            if e2 > -dy: err -= dy; x1 += sx
            if e2 < dx: err += dx; y1 += sy

    def rect(self, x: float, y: float, w: float, h: float, color: RGB, filled: bool = True):
        if x + w < 0 or x > self.width or y + h < 0 or y > self.height:
            return
            
        ix, iy, iw, ih = int(x), int(y), int(w), int(h)
        x1, x2 = max(0, ix), min(self.width, ix + iw)
        y1, y2 = max(0, iy), min(self.height, iy + ih)
        
        if x1 >= x2 or y1 >= y2: return

        if filled:
            self.pixels[y1:y2, x1:x2] = color
        else:
            self.line(ix, iy, ix + iw, iy, color)
            self.line(ix + iw, iy, ix + iw, iy + ih, color)
            self.line(ix + iw, iy + ih, ix, iy + ih, color)
            self.line(ix, iy + ih, ix, iy, color)

    def rect_gradient(self, x: float, y: float, w: float, h: float, c1: RGB, c2: RGB, direction: str = "vertical"):
        if x + w < 0 or x > self.width or y + h < 0 or y > self.height:
            return
            
        ix, iy, iw, ih = int(x), int(y), int(w), int(h)
        x1, x2 = max(0, ix), min(self.width, ix + iw)
        y1, y2 = max(0, iy), min(self.height, iy + ih)
        
        if x1 >= x2 or y1 >= y2: return

        # Vectorized Gradient Calculation
        if direction == "vertical":
            # Map pixels in [y1, y2) to [0, 1] relative to the original rect [iy, iy+ih)
            t = (np.arange(y1, y2) - iy) / max(1, ih - 1)
            t = np.clip(t, 0, 1)
            # Reshape for broadcasting: (H_vis, 1, 1)
            t = t[:, np.newaxis, np.newaxis]
            
            c1_arr = np.array(c1, dtype=np.float32)
            c2_arr = np.array(c2, dtype=np.float32)
            
            # Interpolate: (H_vis, 1, 3)
            row_colors = (c1_arr + (c2_arr - c1_arr) * t).astype(np.uint8)
            # Broadcast to fill the width
            self.pixels[y1:y2, x1:x2] = row_colors
        else: # horizontal
            t = (np.arange(x1, x2) - ix) / max(1, iw - 1)
            t = np.clip(t, 0, 1)
            # Reshape for broadcasting: (1, W_vis, 1)
            t = t[np.newaxis, :, np.newaxis]
            
            c1_arr = np.array(c1, dtype=np.float32)
            c2_arr = np.array(c2, dtype=np.float32)
            
            # Interpolate: (1, W_vis, 3)
            col_colors = (c1_arr + (c2_arr - c1_arr) * t).astype(np.uint8)
            # Broadcast to fill the height
            self.pixels[y1:y2, x1:x2] = col_colors

    def body(self, b: Body, color: RGB, skip_sleeping: bool = False):
        if skip_sleeping and b.is_sleeping: return
        if b.type == "circle": self.circle(b.position[0], b.position[1], b.radius, color)
        else: self.rect(b.position[0], b.position[1], b.w, b.h, color)

    def constraint(self, c: Constraint, color: RGB):
        self.line(c.body_a.position[0], c.body_a.position[1], c.body_b.position[0], c.body_b.position[1], color)

    def gradient_circle(self, cx: float, cy: float, radius: float, center_color: RGB, edge_color: RGB):
        if cx + radius < 0 or cx - radius > self.width or cy + radius*0.5 < 0 or cy - radius*0.5 > self.height:
            return
            
        rx, ry = radius, radius * 0.5
        min_x, max_x = int(cx - rx), int(cx + rx)
        min_y, max_y = int(cy - ry), int(cy + ry)
        
        min_y = max(0, min_y); max_y = min(self.height - 1, max_y)
        min_x = max(0, min_x); max_x = min(self.width - 1, max_x)
        
        for y in range(min_y, max_y + 1):
            dy = (y - cy) / ry if ry > 0 else 0
            dy_sq = dy*dy
            if dy_sq > 1.0: continue
            
            for x in range(min_x, max_x + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                d = dx*dx + dy_sq
                if d <= 1.0:
                    t = math.sqrt(d)
                    r = int(center_color[0] * (1 - t) + edge_color[0] * t)
                    g = int(center_color[1] * (1 - t) + edge_color[1] * t)
                    b = int(center_color[2] * (1 - t) + edge_color[2] * t)
                    self.pixels[y, x] = (r, g, b)

    def trail(self, positions: List[Tuple[float, float]], color_start: RGB, color_end: RGB):
        if len(positions) < 2: return
        for i in range(len(positions) - 1):
            t = i / (len(positions) - 1)
            r = int(color_start[0] * (1 - t) + color_end[0] * t)
            g = int(color_start[1] * (1 - t) + color_end[1] * t)
            b = int(color_start[2] * (1 - t) + color_end[2] * t)
            self.line(positions[i][0], positions[i][1], positions[i+1][0], positions[i+1][1], (r, g, b))

    def to_list(self):
        """Warning: Slow! Use .pixels (numpy) whenever possible."""
        return self.pixels.tolist()
