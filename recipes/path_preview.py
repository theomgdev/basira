"""Inspect a repeatable pointer path without moving the mouse."""

from basira import CAREFUL
from math import hypot

points = CAREFUL.seeded(7).path(20, 20, 400, 240)
length = sum(hypot(x - u, y - v) for (x, y), (u, v) in zip(points, points[1:]))
assert points[-1] == (400, 240)
print(len(points), "points,", round(length), "pixels")
