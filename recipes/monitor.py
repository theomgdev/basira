"""Inspect display geometry and DPI mode."""

from basira import auto

info = auto.describe_environment()
for key in ("primary_size", "virtual_rect", "dpi_mode", "refresh_ms"):
    print(key, info[key])
