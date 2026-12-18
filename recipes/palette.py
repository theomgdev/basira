"""Sample a colour at the pointer and count nearby matches."""

from basira import auto

p = auto.cursor
frame = auto.grab()
color = frame.pixel(*p)
print(f"#{color:06x}", frame.count(color, tolerance=4), "matching pixels")
