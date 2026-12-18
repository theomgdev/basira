"""Recover a one-pixel status light with stride one."""

from basira import MotionMap
from ._scene import dashboard

a, b = list(dashboard())[:2]
b.bgra[1, 1, 0] = 255
m = MotionMap(tile=4, stride=1, coverage=0.05)
m.update(a).update(b)
assert m.allows((1, 1))
print(m.score((1, 1)))
