"""Group visible windows by process without logging titles."""

from collections import Counter
from basira import auto

print(
    Counter(
        w.process_name for w in auto.windows() if w.visible and not w.minimized
    ).most_common(5)
)
