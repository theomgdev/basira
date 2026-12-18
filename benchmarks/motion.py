"""python -m benchmarks.motion — per-update costs, no desktop capture or models."""

from time import perf_counter

import numpy as np

from basira import Frame, MotionMap, Point

for w, h in [(640, 360), (1920, 1080), (3440, 1440)]:
    base = np.zeros((h, w, 4), dtype=np.uint8)
    moving = base.copy()
    moving[:128, :128, 0] = 255
    pair = [
        Frame(pixels, Point(0, 0), 0, i, "fixture")
        for i, pixels in enumerate((base, moving))
    ]
    for stride in (2, 4):
        m = MotionMap(stride=stride)
        start = perf_counter()
        m.update(pair[0])
        initial = (perf_counter() - start) * 1000
        times = []
        for i in range(41):
            start = perf_counter()
            focus = m.update(pair[(i + 1) % 2]).focus()
            times.append((perf_counter() - start) * 1000)
            assert focus == (0, 0, 128, 128)
        print(
            w,
            h,
            stride,
            "baseline/p50/p95 ms",
            np.round([initial, *np.percentile(times[1:], [50, 95])], 2),
        )
