"""Optional real model check using a generated sign and Ultralytics' local fixture."""

from pathlib import Path
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ultralytics

from basira import Frame, Point, auto


def scene(image):
    array = np.array(image.convert("RGBA"))[:, :, [2, 1, 0, 3]].copy()
    array = np.pad(array, ((0, 0), (320, 0), (0, 0)))
    watch = auto.motion(alpha=1, quiet=0.01, stride=1)
    for pixels in (np.zeros_like(array), array):
        watch.update(Frame(pixels, Point(60, 20), time.perf_counter(), 1, "fixture"))
    return watch


sign = Image.new("RGB", (440, 128), "white")
ImageDraw.Draw(sign).text(
    (30, 18), "READY", font=ImageFont.truetype("arial.ttf", 70), fill="black"
)
t = time.perf_counter()
words = scene(sign).read("READY")
assert words and words[0].center.x > 380, words
print("Focused OCR", words, time.perf_counter() - t)
with Image.open(Path(ultralytics.__file__).parent / "assets" / "bus.jpg") as photo:
    t = time.perf_counter()
    view = scene(photo)
    buses = view.look("bus")
    assert buses and buses[0].label == "bus" and buses[0].center.x > 380, buses
    print("Focused vision", buses, time.perf_counter() - t)
    print(auto.vision.status())
