"""Preview OCR targets without clicking."""

from basira import auto

panel = (0, 0, 800, 480)
matches = auto.find_all_text("OK", within=panel, exact=True, fresh=True)
if matches:
    auto.flash(matches, seconds=1)
print(len(matches), "matches")
