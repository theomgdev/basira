# Windows and input

A Window is a live handle. A Region is a snapshot in absolute physical pixels, including negative coordinates on monitors left of the primary display.

```python
from basira import auto

window = auto.find("Notepad")
if window and window.visible and not window.minimized:
    panel = window.client_rect
    print(panel, window.to_client(*panel.center))
    auto.flash(panel, seconds=1)
```

A window title can match multiple apps. Narrow it using `auto.find_all(process="notepad.exe")`. A visible window can still be covered. Recheck the active handle and geometry before sending input.

## Rehearse, then act

This example previews a target. Only set the flag in a disposable test app where you have verified the action.

```python
from basira import auto

execute = False
window = auto.find("My test form", exact=True)
if window and window.active:
    panel = window.client_rect
    hits = auto.find_all_text("Next", within=panel, exact=True, fresh=True)
    if len(hits) == 1:
        if execute and window.active and window.client_rect == panel:
            auto.click(hits[0])
        else:
            auto.flash(hits, seconds=1)
```

Use `auto.press("ctrl+s")` for shortcuts, `auto.type("İstanbul")` for Unicode and `with auto.hold("shift"):` for a held modifier. Clipboard calls affect the real desktop. Keep waits bounded. A missing named click raises NotFound, while `auto.see` returns None. Never forward None as a click target because a bare click uses the current cursor.
