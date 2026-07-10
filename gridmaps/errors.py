"""Exception hierarchy for gridmaps."""
from __future__ import annotations


class GridMapsError(Exception):
    """Base class for all gridmaps errors."""


class ConfigError(GridMapsError):
    """Raised when a job config / CLI combination is invalid."""


class Blocked(GridMapsError):
    """Google block/CAPTCHA detected."""
