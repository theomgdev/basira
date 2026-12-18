"""A dark panel, an occasional update and a fast blinking indicator."""

import numpy as np

from basira import Frame, Point


def dashboard(settle=0):
    for i in range(20 + settle):
        n = min(i, 19)
        image = np.zeros((32, 96, 4), dtype=np.uint8)
        image[:, 32:48, 0] = 220 * ((n // 9) % 2)
        image[:, 80:, 2] = 255 * (n % 2)
        yield Frame(image, Point(0, 0), i / 10, i, "dashboard")
