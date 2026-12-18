"""Show a temporary heatmap over the top left of the desktop."""

from basira import auto

watch = auto.motion((0, 0, 800, 480)).sample(20)
watch.show(seconds=1.5)
auto.wait(1.6)  # Keep this process alive while the overlay is visible.
