"""Find a moving object with one padded crop per update."""

from basira import auto

m = auto.motion((0, 0, 960, 540)).sample()
for hit in m.look(["car", "bus"], padding=96, confidence=0.3):
    print(hit.label, hit.center, m.score(hit))
