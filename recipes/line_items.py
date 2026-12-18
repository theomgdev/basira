"""Locate a word within a merged OCR line."""

from basira import Region, TextHit, TextSet

row = TextHit("Open Save Cancel", 0.97, Region(400, 80, 320, 20))
hits = TextSet([row], 1, "en", 0)
save = hits.best("Save")
assert save and save.box.width < row.box.width
print("Estimated target", save.center)
