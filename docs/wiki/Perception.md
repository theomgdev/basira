# Choosing a sensor

| Signal | Use | Extra |
|---|---|---|
| Stable swatch or progress bar | `frame.count("#00ff00", tolerance=6)` | core |
| Activity across time | `auto.motion(panel).sample()` | core |
| Printed word or number | `auto.find_text("Ready", within=panel)` | ocr |
| Object by appearance | `auto.see("bicycle", within=panel)` | vision |

## One capture, several questions

```python
from basira import auto

frame = auto.grab((0, 0, 800, 480))
print(frame.bounds("#ff8800", tolerance=6))
print(auto.ocr.read(frame).texts())
objects = auto.vision.detect(frame, ["car", "bus"])
print(objects.labels(), objects.best("bus"))
```

This example needs both extras. Try `auto.look(panel).labels()` to explore the prompt-free vocabulary. Switch to a small stable list of prompts for repeated work. Switching modes may load a different checkpoint.

Text results include boxes in screen coordinates. A substring inside a line is estimated proportionally. For important actions prefer `exact=True`, check for ambiguity with `find_all_text` and preview the result. OCR and vision confidence reflect model output, not a guarantee.

```python
found = auto.find_all_text("Save", within=(0, 0, 800, 480), exact=True)
if len(found) == 1:
    auto.flash(found, seconds=1)
```

The first model call may download weights. `BASIRA_CACHE` controls the working cache used during model setup. Some third-party engines also have their own caches. Check `auto.vision.status()` and `auto.ocr.status()` for local timings.
