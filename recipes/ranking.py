"""Prefer a moving candidate without removing quiet ones."""

from basira import Detection, MotionMap, Region
from ._scene import dashboard

m = MotionMap(tile=16)
for frame in dashboard():
    m.update(frame)
boxes = [
    Detection("parcel", 0.98, Region(0, 0, 16, 16)),
    Detection("parcel", 0.81, Region(80, 0, 16, 16)),
]
for bias in (0, 0.4, 1):
    print(bias, m.rank(boxes, bias=bias))
assert m.rank(boxes)[0] == boxes[1]
