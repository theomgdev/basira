"""Recheck the whole panel periodically for stationary objects."""

from basira import auto

m = auto.motion((0, 0, 640, 480))
for i in range(12):
    m.update()
    if i % 6 == 0:
        hits = auto.vision.detect(m.frame, ["cup"])
    else:
        hits = m.look("cup")
    print(i, len(hits))
    auto.wait(0.1)
