# Troubleshooting

- **Import error** — Confirm Windows and run `python -m pip show basira` with the interpreter that starts your script. Avoid naming the script basira.py.
- **No model** — Install the relevant extra from the checkout. Check network access, available storage and the trusted cache location on first use. Run `python -m recipes.monitor` to verify the core separately.
- **Blank capture** — Inspect a visible region with `auto.grab(region)`. Minimized, protected or GPU-only surfaces may be unavailable. Check for another window covering it.
- **Wrong coordinates** — Use physical screen pixels. Check `auto.screen.virtual_rect`, DPI mode and the latest client rectangle. A cropped Frame retains absolute screen coordinates.
- **Everything is hot** — Hide overlays, increase tolerance and check for camera motion. Exclude fixed UI and reduce the watched area.
- **Nothing is hot** — Confirm the sample count, inspect `heat.max()` after sampling, try stride 1 or lower coverage, and vary the sample interval. A one-time change may be low rather than hot.
- **Too many detections** — Look for an unguarded None region. Scope the capture, increase confidence and inspect the candidate boxes before input.

Still stuck? Share a synthetic reproduction in [Q&A](https://github.com/theomgdev/basira/discussions/categories/q-a).
