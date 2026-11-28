"""Version normalization and comparison helpers for Anki release tags."""

import re
from typing import Optional, Tuple

_VERSION = re.compile(
    r"v?(\d+(?:\.\d+)*)(?:[.-]?(alpha|a|beta|b|rc)[.-]?(\d*))?(?:\+[\w.-]+)?",
    re.IGNORECASE,
)
_STAGE = {"alpha": 0, "a": 0, "beta": 1, "b": 1, "rc": 2}
VersionKey = Tuple[Tuple[int, ...], int, int]


def version_key(value: str) -> Optional[VersionKey]:
    """Order numeric versions and prereleases, ignoring local build metadata."""
    match = _VERSION.fullmatch(str(value).strip())
    if not match:
        return None
    numbers, stage, number = match.groups()
    try:
        parts = [int(item) for item in numbers.split(".")]
        while len(parts) > 1 and parts[-1] == 0:
            parts.pop()
        return tuple(parts), _STAGE[stage.lower()] if stage else 3, int(number or 0)
    except ValueError:
        return None


def stable_release_tag(value: str) -> Optional[str]:
    tag = str(value).strip()
    key = version_key(tag)
    if key is None or key[1] != 3 or "+" in tag or "." not in tag:
        return None
    return tag[1:] if tag[:1].lower() == "v" else tag


def compare_versions(left: str, right: str) -> int:
    left_key, right_key = version_key(left), version_key(right)
    if left_key is None or right_key is None:
        raise ValueError("Unrecognized Anki version.")
    return (left_key > right_key) - (left_key < right_key)


def is_newer(latest: str, current: str) -> bool:
    return compare_versions(latest, current) > 0
