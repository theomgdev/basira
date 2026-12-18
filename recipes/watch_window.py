"""Follow the foreground window and summarize activity."""

from basira import auto

window = auto.active
if window:
    motion = auto.motion(window).sample(10)
    print("Hot tiles", int(motion.mask("hot").sum()), "focus", motion.focus())
