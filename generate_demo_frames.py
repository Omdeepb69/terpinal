#!/usr/bin/env python3
"""
Generate 12 demo PNG frames for TermCanvas animation testing.
Requires: pip install Pillow

Creates plasma-style frames in ./demo_frames/
"""
import math
import sys
import colorsys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("Pillow required: pip install Pillow")
    sys.exit(1)

OUTPUT_DIR = Path("demo_frames")
NUM_FRAMES = 12
WIDTH = 320
HEIGHT = 200


def make_frame(f: int) -> Image.Image:
    t = f / NUM_FRAMES
    img = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = img.load()
    for row in range(HEIGHT):
        for col in range(WIDTH):
            nx, ny = col / WIDTH, row / HEIGHT
            v = (
                math.sin(nx * 8 + t * 2 * math.pi) +
                math.sin(ny * 6 + t * 2 * math.pi * 0.7) +
                math.sin((nx + ny) * 5 + t * 2 * math.pi * 0.5) +
                math.sin(math.sqrt((nx - 0.5)**2 + (ny - 0.5)**2) * 10 + t * 2 * math.pi)
            ) / 4.0
            hue = ((v + 1) / 2 + t * 0.3) % 1.0
            r, g, b = colorsys.hsv_to_rgb(hue, 0.9, 0.95)
            pixels[col, row] = (int(r * 255), int(g * 255), int(b * 255))
    draw = ImageDraw.Draw(img)
    label = f"Frame {f + 1:02d}/{NUM_FRAMES}"
    draw.rectangle([4, 4, 4 + len(label) * 7, 20], fill=(0, 0, 0))
    draw.text((6, 5), label, fill=(255, 255, 255))
    return img


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"Generating {NUM_FRAMES} demo frames → ./{OUTPUT_DIR}/")
    for f in range(NUM_FRAMES):
        img = make_frame(f)
        path = OUTPUT_DIR / f"frame_{f + 1:03d}.png"
        img.save(path)
        print(f"  {path}")
    print(f"\nDone. Now run:\n  python demo.py --frames ./{OUTPUT_DIR}/")

if __name__ == "__main__":
    main()
