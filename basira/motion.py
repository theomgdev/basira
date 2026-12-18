"""Opt-in temporal attention for live screens and recorded BGRA frames."""

from __future__ import annotations

import math
import time
from typing import TYPE_CHECKING, Iterable

import numpy as np

from .screen import Frame, Region
from .window import Window

if TYPE_CHECKING:
    from . import Auto, Detection, TextHit


def _rect(value):
    r = Region(*value)
    if not all(isinstance(v, int) for v in r) or min(r.width, r.height) <= 0:
        raise ValueError("regions need integer coordinates and positive dimensions")
    return r


class MotionMap:
    """Track a grid of recent change scores. No threads or background capture.

    Use auto.motion(region) for live capture, or MotionMap().update(frame) for
    replay. Coordinates are absolute pixels except for exclude_relative.
    History resets on a geometry change. Time is measured in updates.
    """

    def __init__(
        self,
        within=None,
        *,
        tile: int = 32,
        stride: int = 2,
        tolerance: int = 12,
        alpha: float = 0.2,
        coverage: float = 0.25,
        quiet: float = 0.04,
        hot: float = 0.35,
        exclude: Iterable[Region] = (),
        exclude_relative: Iterable[tuple[float, float, float, float]] = (),
        source: Auto | None = None,
    ):
        if not (
            isinstance(tile, int)
            and isinstance(stride, int)
            and 1 <= stride <= tile
            and tile % stride == 0
        ):
            raise ValueError("stride must be positive and divide tile evenly")
        if not isinstance(tolerance, int) or not 0 <= tolerance <= 255:
            raise ValueError("tolerance must be an integer in [0, 255]")
        if not (0 < alpha <= 1 and 0 < coverage <= 1 and 0 < quiet < hot <= 1):
            raise ValueError("need 0 < alpha, coverage <= 1 and 0 < quiet < hot <= 1")
        self.within = (
            within if within is None or isinstance(within, Window) else _rect(within)
        )
        self.tile, self.stride, self.tolerance = tile, stride, tolerance
        self.alpha, self.coverage = alpha, coverage
        self.quiet, self.hot = quiet, hot
        self.exclude = tuple(map(_rect, exclude))
        self.exclude_relative = tuple(tuple(r) for r in exclude_relative)
        for x, y, w, h in self.exclude_relative:
            if not (0 <= x < x + w <= 1 and 0 <= y < y + h <= 1):
                raise ValueError(
                    "relative rectangles must fit in [0, 1] with positive size"
                )
        self._source = source
        self.reset()

    def reset(self):
        """Forget the previous sample, heat and captured pixels."""
        self.frame = self.bounds = self._previous = None
        self._heat = np.zeros((0, 0), dtype=np.float32)
        self._valid = np.zeros((0, 0), dtype=bool)
        self.samples = 0

    @property
    def heat(self) -> np.ndarray:
        """Snapshot of scores in [0, 1], indexed by tile row and column."""
        return self._heat.copy()

    @property
    def ready(self) -> bool:
        return self.samples >= 2

    def _live(self):
        if self._source is None:
            raise RuntimeError("use auto.motion() for capture, OCR or vision")
        return self._source

    def _exclusions(self, bounds):
        yield from self.exclude
        for x, y, w, h in self.exclude_relative:
            # Round outwards, compensating for e.g. (0.1 + 0.2) * 100.
            left = math.floor(round(x * bounds.width, 9))
            top = math.floor(round(y * bounds.height, 9))
            right = math.ceil(round((x + w) * bounds.width, 9))
            bottom = math.ceil(round((y + h) * bounds.height, 9))
            yield Region(bounds.x + left, bounds.y + top, right - left, bottom - top)

    def update(self, frame: Frame | None = None) -> MotionMap:
        """Capture once or consume a supplied frame, returning this map."""
        scope = self.within
        if isinstance(scope, Window):
            if not scope.exists or not scope.visible or scope.minimized:
                self.reset()
                raise RuntimeError("watched window is unavailable")
            scope = _rect(scope.client_rect)
        if frame is None:
            frame = self._live().grab(scope)
        bounds = _rect((*frame.origin, frame.width, frame.height))
        if scope is not None and scope != bounds:
            x, y = scope.x - bounds.x, scope.y - bounds.y
            if (
                min(x, y) < 0
                or x + scope.width > bounds.width
                or y + scope.height > bounds.height
            ):
                raise ValueError("frame does not contain the entire watched region")
            frame, bounds = frame.crop(scope), scope

        step = self.stride
        pixels = frame.bgra[::step, ::step, :3].astype(np.int16)
        if bounds != self.bounds:
            self.reset()
            self.bounds = bounds
            t = self.tile
            xs = np.arange(0, bounds.width, t) + bounds.x
            ys = np.arange(0, bounds.height, t)[:, None] + bounds.y
            self._valid = np.ones((len(ys), len(xs)), dtype=bool)
            for r in self._exclusions(bounds):
                # A clipped edge tile must not extend beyond the frame.
                self._valid &= ~(
                    (xs < r.x + r.width)
                    & (np.minimum(xs + t, bounds.x + bounds.width) > r.x)
                    & (ys < r.y + r.height)
                    & (np.minimum(ys + t, bounds.y + bounds.height) > r.y)
                )
            self._heat = np.zeros(self._valid.shape, dtype=np.float32)
            h, w = pixels.shape[:2]
            self._rows = np.arange(0, h, t // step)
            self._cols = np.arange(0, w, t // step)
            counts = np.outer(
                np.diff(self._rows, append=h), np.diff(self._cols, append=w)
            )
            self._scale = 1.0 / (counts * self.coverage)
        else:
            # Ignore GDI's undefined alpha and avoid uint8 subtraction wrap.
            delta = np.abs(pixels - self._previous)
            changed = (
                np.maximum(np.maximum(delta[..., 0], delta[..., 1]), delta[..., 2])
                > self.tolerance
            )
            sums = np.add.reduceat(changed, self._rows, axis=0)
            counts = np.add.reduceat(sums, self._cols, axis=1)
            activity = np.minimum(1.0, counts * self._scale)
            self._heat += self.alpha * (activity - self._heat)
            self._heat[~self._valid] = 0
        self._previous, self.frame = pixels, frame
        self.samples += 1
        return self

    def sample(self, frames: int = 12, interval: float = 0.08) -> MotionMap:
        """Collect a bounded burst of live frames, sleeping between captures."""
        if not isinstance(frames, int) or frames < 1 or interval < 0:
            raise ValueError("frames must be positive and interval non-negative")
        for i in range(frames):
            if i:
                time.sleep(interval)
            self.update()
        return self

    def mask(self, kind: str = "active") -> np.ndarray:
        """Boolean tile mask. A baseline alone is neither static nor active."""
        h = self._heat
        if kind == "static":
            selected = h < self.quiet
        elif kind == "low":
            selected = (h >= self.quiet) & (h < self.hot)
        elif kind == "hot":
            selected = h >= self.hot
        elif kind == "active":
            selected = h >= self.quiet
        else:
            raise ValueError("kind must be static, low, hot or active")
        return selected & self._valid & self.ready

    def _box(self, left, top, right, bottom, pad=0):
        r, t = self.bounds, self.tile
        x, y = max(0, left * t - pad), max(0, top * t - pad)
        return Region(
            r.x + x,
            r.y + y,
            min(r.width, right * t + pad) - x,
            min(r.height, bottom * t + pad) - y,
        )

    def regions(self, kind: str = "active") -> list[Region]:
        """Exact non-overlapping rectangles, merging equal runs vertically."""
        result, previous = [], {}
        for y, row in enumerate(self.mask(kind)):
            edges = np.flatnonzero(np.diff(row, prepend=False, append=False))
            current = {}
            for left, right in edges.reshape(-1, 2).tolist():
                index, top = previous.get((left, right), (len(result), y))
                if index == len(result):
                    result.append(None)
                result[index] = self._box(left, top, right, y + 1)
                current[left, right] = index, top
            previous = current
        return result

    def focus(self, kind: str = "active", *, padding: int = 0) -> Region | None:
        """Single bounding crop, possibly spanning gaps. None means skip."""
        if not isinstance(padding, int) or padding < 0:
            raise ValueError("padding must be a non-negative integer")
        ys, xs = np.nonzero(self.mask(kind))
        if not len(xs):
            return None
        return self._box(
            int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1, padding
        )

    def _index(self, target):
        x, y = getattr(target, "center", target)
        r = self.bounds
        if self.ready and r.x <= x < r.x + r.width and r.y <= y < r.y + r.height:
            i = (y - r.y) // self.tile, (x - r.x) // self.tile
            if self._valid[i]:
                return i
        return None

    def score(self, target) -> float:
        """Heat at an absolute point or the centre of a region or hit."""
        i = self._index(target)
        return 0.0 if i is None else float(self._heat[i])

    def allows(self, target, kind: str = "active") -> bool:
        """Check a candidate centre against the selected mask."""
        i = self._index(target)
        return i is not None and bool(self.mask(kind)[i])

    def rank(self, hits, *, bias: float = 0.7, kind: str | None = None):
        """Blend confidence with motion, keeping original hits and scores."""
        if not 0 <= bias <= 1:
            raise ValueError("bias must be in [0, 1]")
        mask = self.mask(kind) if kind is not None else self._valid
        candidates = []
        for hit in hits:
            i = self._index(hit)
            if i is not None and mask[i]:
                weight = 1 - bias + bias * float(self._heat[i])
                candidates.append((hit.confidence * weight, hit))
        return [
            hit for _, hit in sorted(candidates, key=lambda pair: pair[0], reverse=True)
        ]

    def look(
        self,
        prompts: Iterable[str] | str | None = None,
        *,
        kind="active",
        padding=32,
        bias=0.7,
        confidence=None,
    ) -> list[Detection]:
        """Run one focused detection on the latest sample, or none when idle."""
        crop = self.focus(kind, padding=padding)
        if crop is None:
            return []
        if isinstance(prompts, str):
            prompts = [prompts]
        hits = self._live().vision.detect(
            self.frame, prompts, region=crop, confidence=confidence
        )
        return self.rank(hits, kind=kind, bias=bias)

    def read(
        self, query: str | None = None, *, kind="active", padding=32, bias=0.7, **kwargs
    ) -> list[TextHit]:
        """Read the latest sample, checking centres after substring slicing."""
        crop = self.focus(kind, padding=padding)
        if crop is None:
            return []
        spans = self._live().ocr.read(self.frame, region=crop, **kwargs)
        return self.rank(spans.all(query), kind=kind, bias=bias)

    def show(self, seconds: float = 2.0):
        """Tint static, low and hot tiles blue, amber and red on the desktop."""
        from .overlay import overlay

        ov = overlay()
        ov.clear()
        for kind, color in (
            ("static", "#3186ff"),
            ("low", "#ffb627"),
            ("hot", "#ff334f"),
        ):
            for region in self.regions(kind):
                ov.rect(region, color=color, alpha=110, fill_alpha=75)
        ov.present()
        ov.expire_in(seconds)
        return ov
