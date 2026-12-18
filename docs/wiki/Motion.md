# Motion maps

An opt-in grid learns where pixels change. It needs only NumPy. No capture runs in the background. Call `update()` once per observation, or collect a burst with `sample(frames=12, interval=0.08)`. The interval is a sleep between captures, in seconds.

```python
from basira import auto

watch = auto.motion((0, 0, 960, 540)).sample()
print(watch.regions("hot"))
print(watch.score((320, 140)))
print(watch.heat.shape)  # rows, columns
```

Use a visible Window, a screen rectangle or no argument for the virtual desktop. A moved or resized window starts a new baseline. Minimized or unavailable windows raise. Covered pixels belong to the covering window. For offline analysis feed `MotionMap().update(frame)` with Basira Frames. Call `reset()` on scene changes.

## Choose the decision rule

**Soft preference** keeps quiet detections in play. Use it if an object can stop moving. The original confidences stay intact. Ranking uses `confidence × (1 − bias + bias × heat)`, with a default bias of 0.7.

```python
m = auto.motion((0, 0, 960, 540)).sample()
hits = auto.vision.detect(m.frame, ["parcel"])
preferred = m.rank(hits, bias=0.55)
```

**Focused inference** runs at most one model call on the bounding crop of the selected tiles, padded by 32 pixels by default. Empty selection returns an empty list without loading a model. Hit centres are checked against the mask after OCR substring slicing or detection. Results are ranked lists.

```python
m = auto.motion((0, 0, 960, 540), exclude=[(400, 320, 160, 220)])
for _ in range(20):
    m.update()
    print(m.read("Ready", padding=48))   # OCR extra
    print(m.look("parcel", kind="hot"))  # vision extra
    auto.wait(.08)
```

**Exact regions** let your own processor visit only selected rectangles. `regions(kind)` merges adjacent runs without bridging holes. `focus(kind)` returns a single box or None. Never pass a missing crop into an API where None selects the full desktop.

```python
for area in m.regions("active"):
    part = m.frame.crop(area)
    print(area, part.count("#00ff00"))
```

## Controls

| Option | Default | How to tune |
|---|---|---|
| tile | 32 px | Smaller isolates nearby controls. |
| stride | 2 px | Must divide tile. Use 1 for tiny indicators or 4 to reduce work. |
| tolerance | 12 | A sampled pixel changes if any RGB channel changes by more than this. Alpha is ignored. |
| coverage | 0.25 | Fraction of changed samples that saturates a tile for this update. Lower for thin text. |
| alpha | 0.2 | Fraction of the newest observation blended in per update. Higher reacts and fades faster. |
| quiet / hot | 0.04 / 0.35 | Static below quiet, low from quiet up to hot, hot at or above hot. Active combines low and hot. |
| exclude | empty | Absolute screen rectangles. Every intersecting tile is excluded, even from static results. |
| exclude_relative | empty | Fractions of the watched area, in left, top, width, height order. These follow a moving or resized window. |

For instance, `auto.motion(window, exclude_relative=[(.4, .6, .2, .4)])` reserves the bottom centre of a visible window. This covers the central 20% of its width over the bottom 40% of its height. Use smaller tiles for tighter edges.

Each tile uses `min(1, changed_fraction / coverage)`, smoothed from zero. The first frame establishes a baseline. Before two samples every mask is empty. `heat` returns a copy. Use `mask(kind)` to distinguish excluded tiles from quiet ones. `show(seconds=2)` tints static blue, low amber and hot red. Hide it before sampling again.

## What can go wrong

Motion cannot identify a character, HUD or intent. Camera pans, occlusion and flicker can light up an entire scene. Quiet targets fade, and regular sampling can miss a periodic blink. Consider a [periodic full scan](https://github.com/theomgdev/basira/blob/main/recipes/fallback.py). A wide crop may contain excluded pixels or gaps. This is a selection rule, never a privacy filter. Check `allows(candidate)` and the current window before acting. The library does not intercept unrelated clicks.

## Measurement

Run `python -m benchmarks.motion` from the checkout. A local Windows 11 Python 3.13 run on synthetic 1920×1080 frames measured 1.77 ms for baseline and 5.09 / 5.52 ms warmed p50 / p95 at stride 2. Stride 4 measured 0.54 and 1.28 / 1.39 ms. Every iteration checked the same 128×128 changed area. These numbers exclude capture and inference. Sparse sampling can miss small details.
