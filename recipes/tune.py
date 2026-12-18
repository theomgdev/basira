"""Compare fast and slow fading after one pulse."""

from basira import MotionMap
from ._scene import dashboard

before, pulse = list(dashboard())[:2]
for alpha in (0.1, 0.3, 0.7):
    m = MotionMap(tile=16, alpha=alpha).update(before)
    print(alpha, [round(m.update(pulse).score((88, 8)), 3) for _ in range(8)])
