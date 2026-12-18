"""Split grouped OCR letters and order their boxes."""

from basira import Region, TextHit, TextSet

hits = TextSet(
    [
        TextHit("Z B", 0.9, Region(0, 0, 90, 16)),
        TextHit("A", 0.8, Region(160, 0, 30, 16)),
    ],
    1,
    "en",
    0,
)
ordered = hits.alphabetical(single_chars_only=True)
assert [h.text for h in ordered] == ["A", "B", "Z"]
print([h.center for h in ordered])
