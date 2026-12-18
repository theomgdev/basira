# Your first automation

Use a Windows desktop with Python 3.9+ and Git. Python 3.11 or 3.13 is a good starting point. In PowerShell run

```powershell
git clone https://github.com/theomgdev/basira.git
cd basira
py -m venv .venv
.\.venv\Scripts\python -m pip install -e .
.\.venv\Scripts\python -m recipes.heatmap
```

You should see static, low and hot regions. That recipe generates its own dashboard. No screen content or model is needed.

## Watch a real panel

Save the following as `watch.py`. Run `.\.venv\Scripts\python watch.py` and scroll a page in the upper left corner. The overlay lasts two seconds.

```python
from basira import auto

panel = auto.motion((0, 0, 800, 480)).sample(frames=24)
print(panel.regions("hot"))
panel.show()
auto.wait(2.1)
```

The rectangle is left, top, width and height in physical screen pixels. For a visible window use `auto.motion(window)` after checking that `window = auto.find("Notepad")` returned a window. Passing `None` selects the desktop.

## Choose your extras

```powershell
.\.venv\Scripts\python -m pip install -e ".[ocr]"
.\.venv\Scripts\python -m pip install -e ".[vision]"
```

Install either, or use `.[all]` for both. Dependencies and model weights have their own licenses and platform support. Models may download at first use. See [Perception](https://github.com/theomgdev/basira/wiki/Perception).
