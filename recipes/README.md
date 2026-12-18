# Basira cookbook

Run from the repository root after `python -m pip install -e .`. Each file is a complete module. None sends input or saves screen pixels. For example, run `python -m recipes.heatmap`.

Offline uses in-memory fixtures. Live reads the visible desktop or window state. AI uses `.[ocr]` or `.[vision]` and can download models. Adjust the example rectangles for your display. Keep sensitive content out of the test area.

## Offline

- [See three activity levels in a simulated dashboard](heatmap.py) · `python -m recipes.heatmap`
- [Ignore persistent UI even when it flashes](hud.py) · `python -m recipes.hud`
- [Prefer a moving candidate without removing quiet ones](ranking.py) · `python -m recipes.ranking`
- [Count avoided model calls after an animation stops](idle_gate.py) · `python -m recipes.idle_gate`
- [Compare fast and slow fading after one pulse](tune.py) · `python -m recipes.tune`
- [Find space to place a non-obstructing annotation](quiet_layout.py) · `python -m recipes.quiet_layout`
- [Recover a one-pixel status light with stride one](tiny_signal.py) · `python -m recipes.tiny_signal`
- [Measure progress by filled pixels in a bounded strip](colors.py) · `python -m recipes.colors`
- [Locate a word within a merged OCR line](line_items.py) · `python -m recipes.line_items`
- [Split grouped OCR letters and order their boxes](letter_sort.py) · `python -m recipes.letter_sort`
- [Disambiguate a thumbnail and a full preview](candidates.py) · `python -m recipes.candidates`
- [Inspect a repeatable pointer path without moving the mouse](path_preview.py) · `python -m recipes.path_preview`

## Live

- [Inspect display geometry and DPI mode](monitor.py) · `python -m recipes.monitor`
- [Sample a colour at the pointer and count nearby matches](palette.py) · `python -m recipes.palette`
- [Group visible windows by process without logging titles](window_grid.py) · `python -m recipes.window_grid`
- [Round-trip a client point on a scaled display](coordinate_check.py) · `python -m recipes.coordinate_check`
- [Bound the wait for a panel to stop changing](settle.py) · `python -m recipes.settle`
- [Follow the foreground window and summarize activity](watch_window.py) · `python -m recipes.watch_window`
- [Show a temporary heatmap over the top left of the desktop](overlay.py) · `python -m recipes.overlay`
- [Emit an event only on the leading edge of activity](change_log.py) · `python -m recipes.change_log`

## AI

- [Read a changing status label without a second capture](status_ocr.py) · `python -m recipes.status_ocr`
- [Find a moving object with one padded crop per update](vision_focus.py) · `python -m recipes.vision_focus`
- [Recheck the whole panel periodically for stationary objects](fallback.py) · `python -m recipes.fallback`
- [Preview OCR targets without clicking](review.py) · `python -m recipes.review`
