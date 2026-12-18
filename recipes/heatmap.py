"""See three activity levels in a simulated dashboard."""

from basira import MotionMap
from ._scene import dashboard

m = MotionMap(tile=16)
for frame in dashboard():
    m.update(frame)
print("".join(" .#"[int(v >= m.quiet) + int(v >= m.hot)] for v in m.heat[0]))
for band in ("static", "low", "hot"):
    print(band, m.regions(band))
assert all(m.regions(k) for k in ("static", "low", "hot"))
