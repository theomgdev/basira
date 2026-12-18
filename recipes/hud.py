"""Ignore persistent UI even when it flashes."""

from basira import MotionMap, Region
from ._scene import dashboard

hud = Region(80, 0, 16, 32)
m = MotionMap(tile=16, exclude=[hud])
for frame in dashboard():
    m.update(frame)
assert not m.allows(hud) and not m.allows(hud, "static")
print("Remaining activity", m.regions())
