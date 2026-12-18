# Changelog

## 0.2.0

- Added optional `auto.motion()` and `MotionMap` for visible windows, rectangles and replayed frames. Inspect the heatmap, rank candidates softly, exclude fixed areas or skip idle OCR and vision calls.
- Fixed cache collisions between independent frames that reused sequence numbers and between OCR confidence thresholds.
- Added 24 runnable recipes, six Windows Python configurations in CI, live fixtures, packaging checks and a motion benchmark.
- Added the MIT license, GitHub community resources, Wiki and interactive website. Aligned the RapidOCR minimum with the tested PP-OCRv6 API.

## 0.1.0

Initial development series with Win32 capture, input, windows, overlays, OCR and open-vocabulary vision.
