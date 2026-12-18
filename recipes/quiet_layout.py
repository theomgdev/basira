"""Find space to place a non-obstructing annotation."""

from basira import MotionMap
from ._scene import dashboard

m = MotionMap(tile=16)
for frame in dashboard():
    m.update(frame)
free = [r for r in m.regions("static") if r.width >= 24 and r.height >= 12]
print(
    "Label anchor", max(free, key=lambda r: r.width * r.height).center if free else None
)
