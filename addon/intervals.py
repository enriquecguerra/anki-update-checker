"""Interval parsing and scheduling utilities."""

import math
import re
from typing import Any, Mapping, Optional

_UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def normalize_interval(value: Any) -> Any:
    """Return a canonical setting, or None for invalid input."""
    lowered = str(value).strip().lower()
    if lowered in ("startup", "always", "each startup", "every startup", "eachstartup", "everystartup"):
        return "startup"
    if lowered in ("never", "off", "disabled"):
        return "never"
    match = re.fullmatch(r"(\d+)\s*([smhd])", lowered)
    if match:
        try:
            count = int(match[1])
        except ValueError:
            return None
        return f"{count}{match[2]}" if count else "startup"
    try:
        days = float(lowered)
    except ValueError:
        return None
    if not math.isfinite(days * 86400) or days < 0:
        return None
    if not days:
        return "startup"
    return int(days) if days.is_integer() else days


def interval_seconds_from_config(cfg: Mapping[str, Any]) -> Optional[int]:
    """Return seconds, zero for every startup, or None for disabled checks."""
    interval = normalize_interval(cfg.get("check_interval"))
    if interval is None or interval == "startup":
        return 0
    if interval == "never":
        return None
    if isinstance(interval, str):
        return int(interval[:-1]) * _UNITS[interval[-1]]
    return int(interval * 86400)


def should_run_now(last_check_ts: int, now_ts: int, interval_seconds: Optional[int]) -> bool:
    """Return whether a check should run now."""
    if interval_seconds is None:
        return False
    return last_check_ts <= 0 or last_check_ts > now_ts or now_ts - last_check_ts >= interval_seconds
