"""Read a changing status label without a second capture."""

from basira import auto

m = auto.motion((0, 0, 800, 400), tile=16, stride=1, coverage=0.08)
for _ in range(10):
    hits = m.update().read("Ready", padding=48)
    if hits:
        print(hits[0].center)
        break
    auto.wait(0.1)
