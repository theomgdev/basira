"""Count avoided model calls after an animation stops."""

from basira import MotionMap
from ._scene import dashboard

m = MotionMap(tile=16)
calls = 0
for frame in dashboard(settle=40):
    crop = m.update(frame).focus(padding=8)
    if crop is not None:
        calls += 1  # In production, run your model on frame.crop(crop).
print(calls, "calls for", m.samples, "frames")
assert 0 < calls < m.samples and m.focus() is None
