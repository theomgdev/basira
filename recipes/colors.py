"""Measure progress by filled pixels in a bounded strip."""

from basira import Frame, Point, Region
import numpy as np

image = np.zeros((24, 120, 4), np.uint8)
image[8:16, 10:74, 1] = 255
bar = Frame(image, Point(90, 20), 0, 1, "fixture").crop(Region(100, 28, 100, 8))
percent = bar.count("#00ff00") / (bar.width * bar.height)
assert percent == 0.64
print(f"{percent:.0%}", bar.bounds("#00ff00"))
