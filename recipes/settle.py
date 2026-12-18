"""Bound the wait for a panel to stop changing."""

from basira import auto

stable = auto.wait_until_still(
    (50, 50, 320, 160), settle_frames=5, tolerance=6, timeout=1
)
print("Ready" if stable else "Still changing")
