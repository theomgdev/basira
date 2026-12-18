# Contributing to Basira

Start with a task you actually want to automate. A ten-line replay of a missed change, a clearer install step or a smaller example is a useful contribution. English and Turkish questions are welcome in [Discussions](https://github.com/theomgdev/basira/discussions).

## First change

1. Search [issues](https://github.com/theomgdev/basira/issues) for the symptom. For a broad API proposal, start in [Ideas](https://github.com/theomgdev/basira/discussions/categories/ideas) with the simplest call you would like to write.
2. Fork the repository and branch from `main`. Use a Windows desktop with Python 3.9+ for core development. For optional models use a Python version supported by their dependencies.
3. In PowerShell, from the checkout, run

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -e . ruff build
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\ruff check --select E9,F63,F7,F82 basira tests tests_live recipes benchmarks
.\.venv\Scripts\python -m build
```

4. Make one focused change. Include a minimal regression test and update the nearest example or guide. Open a pull request against `main` and report what you ran, including anything you could not test.

## Good places to start

- Adapt [the dashboard fixture](recipes/_scene.py) to reproduce a tricky animation. Add an assertion under `tests/`.
- Write a small, bounded [recipe](recipes/) with a clear expected outcome. Label live capture, optional downloads and input effects.
- Improve a [Wiki source page](docs/wiki/). The published Wiki mirrors these files. Edit the site in `site/`, not the generated `web` branch.

## Review checklist

- Keep capture and input available with NumPy alone. Import optional models lazily.
- State coordinate space, time units and missing-target behavior. Preserve existing defaults.
- Never send real input in CI. Use generated frames instead of personal screenshots. Do not upload model weights, recordings, tokens or unredacted logs.
- For timing claims include startup, warmed p50/p95, hardware, resolution, sampling options and an accuracy check. Run `python -m benchmarks.motion` for a reproducible starting point.
- Use [private reporting](SECURITY.md) for vulnerabilities and follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Interactive checks

`python -m tests_live.motion_window` opens and moves its own small fixture. `python -m tests_live.motion_ai` uses optional dependencies, Pillow and local test images, and may fetch model weights. Other scripts under `tests_live/`, `examples.py` and `verify*.py` may send actual clicks and keystrokes or modify the clipboard. Read them first and use an isolated session.

Contributions are submitted under the [MIT license](LICENSE). Please include provenance and terms for third-party materials.
