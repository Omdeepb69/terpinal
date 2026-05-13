from typing import Tuple, List, Optional
import numpy as np
from .fonts import PixelFont, FontStyle

class ExtrudedText:
    def __init__(
        self,
        font: PixelFont,
        depth: int = 4,
        direction: Tuple[int, int] = (1, 1),
        face_color: Tuple[int, int, int] = (255, 255, 255),
        extrude_color: Optional[Tuple[int, int, int]] = None,
        side_gradient: bool = True
    ):
        self.font = font
        self.depth = depth
        self.direction = direction
        self.face_color = face_color
        if extrude_color is None:
            self.extrude_color = tuple(int(c * 0.5) for c in face_color)
        else:
            self.extrude_color = extrude_color
        self.side_gradient = side_gradient

    def render(self, text: str, tracking: int = 1) -> np.ndarray:
        face_buffer = self.font.render_text(text, self.face_color, tracking)
        fh, fw = face_buffer.shape[:2]
        
        offset_x = self.direction[0] * self.depth
        offset_y = self.direction[1] * self.depth
        
        max_w = fw + abs(offset_x)
        max_h = fh + abs(offset_y)
        
        canvas = np.zeros((max_h, max_w, 4), dtype=np.uint8)
        start_x = max(0, -offset_x)
        start_y = max(0, -offset_y)
        
        # Get mask of active pixels in face
        mask = face_buffer[:, :, 3] > 0
        
        # 1. Render extrusion back-to-front using vectorized masking
        for d in range(self.depth, 0, -1):
            cur_dx = self.direction[0] * d
            cur_dy = self.direction[1] * d
            
            x, y = start_x + cur_dx, start_y + cur_dy
            
            if self.side_gradient:
                t = d / self.depth
                factor = 0.3 + (0.4 * (1.0 - t))
                layer_color = (*[int(c * factor) for c in self.face_color], 255)
            else:
                layer_color = (*self.extrude_color, 255)
            
            # Efficiently blit the layer
            canvas[y:y+fh, x:x+fw][mask] = layer_color

        # 2. Render face
        canvas[start_y:start_y+fh, start_x:start_x+fw][mask] = face_buffer[mask]
        return canvas

class PerspectiveText(ExtrudedText):
    def __init__(self, font, vp: Tuple[int, int], depth: int = 10, face_color=(255,255,255)):
        super().__init__(font, depth=depth, face_color=face_color)
        self.vp = vp 

    def render(self, text: str, tracking: int = 1) -> np.ndarray:
        face_buffer = self.font.render_text(text, self.face_color, tracking)
        fh, fw = face_buffer.shape[:2]
        
        canvas = np.zeros((fh + self.depth*2, fw + self.depth*2, 4), dtype=np.uint8)
        cx, cy = self.depth, self.depth 
        vpx, vpy = self.vp[0] + cx, self.vp[1] + cy
        
        mask = face_buffer[:, :, 3] > 0
        r_coords, c_coords = np.where(mask)
        
        # Draw extrusion lines using vectorized approach
        for d in range(1, self.depth + 1):
            t = d / self.depth
            factor = 0.5 * (1.0 - t)
            color = (*[int(c * factor) for c in self.face_color], 255)
            
            # Target coords for this depth
            # ex = int(px + (vpx - px) * t * 0.5)
            ex = (cx + c_coords + (vpx - (cx + c_coords)) * t * 0.5).astype(int)
            ey = (cy + r_coords + (vpy - (cy + r_coords)) * t * 0.5).astype(int)
            
            # Clip
            valid = (ex >= 0) & (ex < canvas.shape[1]) & (ey >= 0) & (ey < canvas.shape[0])
            # Only draw if not occupied (back-to-frontish)
            # Actually easier to draw depth front-to-back then draw face on top
            # Or back-to-front. Let's do back-to-front.
            canvas[ey[valid], ex[valid]] = color
                    
        # Draw face on top
        canvas[cy:cy+fh, cx:cx+fw][mask] = face_buffer[mask]
        return canvas
