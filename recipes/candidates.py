"""Disambiguate a thumbnail and a full preview."""

from basira import Detection, DetectionSet, Region

items = [
    Detection("bicycle", 0.95, Region(10, 10, 30, 30)),
    Detection("bicycle", 0.84, Region(80, 10, 300, 300)),
]
seen = DetectionSet(items, 1, ("bicycle",), 0)
assert seen.largest("bicycle") != seen.best("bicycle")
print(seen.inside(Region(70, 0, 400, 400)).best())
