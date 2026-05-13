import os, math
from typing import List, Tuple, Optional
from enum import Enum
from PIL import Image, ImageSequence
import numpy as np

from termcanvas.core.color import RGB, clamp_rgb
from .pixel_canvas import PixelCanvas

class ResizeMode(Enum):
    FIT = "fit"
    FILL = "fill"
    STRETCH = "stretch"
    CROP = "crop"
    NATIVE = "native"

class AspectMode(Enum):
    PRESERVE = "preserve"
    IGNORE = "ignore"
    LETTERBOX = "letterbox"

class Resolution:
    FULLSCREEN = "fullscreen"
    HALF_SCREEN = "half"
    THUMBNAIL = (20, 10)
    
    def __init__(self, width: int, height: int, resize_mode=ResizeMode.FIT, aspect_mode=AspectMode.PRESERVE, pixel_aspect=0.5):
        self.width = width
        self.height = height # in terms of terminal cells
        self.resize_mode = resize_mode
        self.aspect_mode = aspect_mode
        self.pixel_aspect = pixel_aspect

class MediaLoader:
    @staticmethod
    def _to_pixel_buffer(img: Image.Image) -> List[List[RGB]]:
        img = img.convert("RGB")
        w, h = img.size
        # Correct for terminal cell aspect ratio if needed here?
        # No, usually we do it during resize.
        data = list(img.getdata())
        return [data[i*w:(i+1)*w] for i in range(h)]

    @staticmethod
    def from_image(path: str, resolution: Optional[Resolution] = None) -> List[List[List[RGB]]]:
        if not os.path.exists(path): return []
        img = Image.open(path)
        if resolution:
            # Resize logic
            target_w = resolution.width
            target_h = int(resolution.height / resolution.pixel_aspect) # effective pixels
            img = img.resize((target_w, target_h), Image.LANCZOS)
        return [MediaLoader._to_pixel_buffer(img)]

    @staticmethod
    def from_gif(path: str, fps: Optional[float] = None) -> List[List[List[RGB]]]:
        if not os.path.exists(path): return []
        img = Image.open(path)
        frames = []
        for frame in ImageSequence.Iterator(img):
            frames.append(MediaLoader._to_pixel_buffer(frame.copy()))
        return frames

    @staticmethod
    def from_folder(folder: str, pattern: str = "*.png", fps: float = 12) -> List[List[List[RGB]]]:
        import glob
        files = sorted(glob.glob(os.path.join(folder, pattern)))
        frames = []
        for f in files:
            img = Image.open(f)
            frames.append(MediaLoader._to_pixel_buffer(img))
        return frames

    @staticmethod
    def from_video(path: str, fps: float = 24) -> List[List[List[RGB]]]:
        # Requires cv2
        try:
            import cv2
            cap = cv2.VideoCapture(path)
            frames = []
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret: break
                # cv2 is BGR
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # Convert numpy array to list of lists
                frames.append(frame.tolist()) 
            cap.release()
            return frames
        except ImportError:
            # Fallback to a placeholder or error
            return []

class MediaPlayer(PixelCanvas):
    def __init__(self, source: List[List[List[RGB]]], loop=True, **kwargs):
        super().__init__(frames=source, **kwargs)
        self.loop = loop
        
    def _tick(self):
        self.time_t += 1.0 / self.fps
        if self.frames:
            if self.loop:
                self._current_frame_idx = (self._current_frame_idx + 1) % len(self.frames)
            else:
                self._current_frame_idx = min(self._current_frame_idx + 1, len(self.frames) - 1)
        self.refresh()
