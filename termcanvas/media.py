import math
import os
import subprocess
from enum import Enum
from typing import List, Tuple, Optional
from PIL import Image, ImageSequence

from textual.widget import Widget
from textual.strip import Strip
from rich.segment import Segment
from rich.style import Style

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
    def __init__(self, width: int, height: int, resize_mode=ResizeMode.FIT, aspect_mode=AspectMode.PRESERVE, pixel_aspect=0.5):
        self.width = width
        self.height = height
        self.resize_mode = resize_mode
        self.aspect_mode = aspect_mode
        self.pixel_aspect = pixel_aspect # Terminal cells are ~2x taller than wide

class MediaLoader:
    """Universal media importer supporting PNG, GIF, Video."""

    @staticmethod
    def _correct_aspect(img: Image.Image, res: Resolution) -> Image.Image:
        w, h = img.size
        # Correct for terminal font aspect ratio
        target_h = int(h * res.pixel_aspect)
        if res.resize_mode == ResizeMode.STRETCH:
            return img.resize((res.width, res.height), Image.LANCZOS)
        # NATIVE ignores sizing but corrects aspect mapping
        return img.resize((w, target_h), Image.LANCZOS)

    @classmethod
    def from_gif(cls, filepath: str, res: Resolution = None) -> List[List[List[Tuple[int,int,int]]]]:
        img = Image.open(filepath)
        frames = []
        for frame in ImageSequence.Iterator(img):
            f = frame.convert("RGB")
            if res: f = cls._correct_aspect(f, res)
            w, h = f.size
            px = list(f.getdata())
            frames.append([px[i*w:(i+1)*w] for i in range(h)])
        return frames

    @classmethod
    def from_video(cls, filepath: str, fps: int = 15, backend="ffmpeg") -> List[List[List[Tuple[int,int,int]]]]:
        # FFMPEG stub. Extracts to /tmp and reads.
        tmp_dir = "/tmp/termcanvas_vid_frames"
        os.makedirs(tmp_dir, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-i", filepath, "-r", str(fps), f"{tmp_dir}/f_%04d.png"], capture_output=True)
        files = sorted([f for f in os.listdir(tmp_dir) if f.endswith('.png')])
        frames = []
        for file in files:
            img = Image.open(os.path.join(tmp_dir, file)).convert("RGB")
            # Downsample automatically to a safe terminal max
            img.thumbnail((300, 300))
            w, h = img.size
            px = list(img.getdata())
            frames.append([px[i*w:(i+1)*w] for i in range(h)])
        return frames

class ColorGrade:
    pass

class MediaPlayer(Widget):
    """General purpose playback engine connected to Textual's event loop."""
    DEFAULT_CSS = "MediaPlayer { height: 1fr; width: 1fr; }"
    
    def __init__(self, source: List[List[List[Tuple[int,int,int]]]], fps=15, **kwargs):
        super().__init__(**kwargs)
        self.source = source
        self.fps = fps
        self.idx = 0

    def on_mount(self):
        self._timer = self.set_interval(1.0/self.fps, self.tick)

    def tick(self):
        self.idx = (self.idx + 1) % len(self.source)
        self.refresh()
        
    def render_line(self, y: int) -> Strip:
        if not self.source: return Strip([])
        frame = self.source[self.idx]
        sh = len(frame)
        if sh == 0: return Strip([])
        sw = len(frame[0])
        
        # Subcell mapping 
        th = self.size.height * 2
        tw = self.size.width
        if tw == 0 or th == 0: return Strip([])
        
        py1 = int(min(sh-1, (y * 2 / th) * sh))
        py2 = int(min(sh-1, ((y*2 + 1) / th) * sh))
        s1 = frame[py1]
        s2 = frame[py2]
        
        segments = []
        for x in range(tw):
            px = int((x / tw) * sw)
            px = min(px, sw-1)
            c1, c2 = s1[px], s2[px]
            
            # Anti-aliasing pass
            if abs(sum(c1) - sum(c2)) < 60:
                c_avg = ((c1[0]+c2[0])//2, (c1[1]+c2[1])//2, (c1[2]+c2[2])//2)
                c1 = (int(c1[0]*0.8 + c_avg[0]*0.2), int(c1[1]*0.8 + c_avg[1]*0.2), int(c1[2]*0.8 + c_avg[2]*0.2))
                c2 = (int(c2[0]*0.8 + c_avg[0]*0.2), int(c2[1]*0.8 + c_avg[1]*0.2), int(c2[2]*0.8 + c_avg[2]*0.2))
                
            segments.append(Segment("▀", Style.parse(f"#{c1[0]:02x}{c1[1]:02x}{c1[2]:02x} on #{c2[0]:02x}{c2[1]:02x}{c2[2]:02x}")))
        return Strip(segments)
