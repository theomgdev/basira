"""Emit an event only on the leading edge of activity."""

from basira import auto

m = auto.motion((0, 0, 640, 360), alpha=0.5)
active = False
for tick in range(24):
    now = m.update().focus() is not None
    if now and not active:
        print("Activity started", tick, m.focus())
    active = now
    auto.wait(0.05)
print("Done")
