# -*- coding: utf-8 -*-
"""Anki launcher integration and version detection helpers."""

import unicodedata
from pathlib import Path
from typing import Any, Iterable


def current_anki_version_str(mw: Any) -> str:
    """Best-effort version lookup in compatibility order."""
    try:
        from anki import buildinfo  # type: ignore

        value = getattr(buildinfo, "version", None)
        if value:
            return str(value)
    except Exception:
        pass

    try:
        from aqt import appVersion  # type: ignore

        if appVersion:
            return str(appVersion)
    except Exception:
        pass

    try:
        value = getattr(mw, "appVersion", None)
        if value:
            return str(value)
    except Exception:
        pass

    try:
        import anki as anki_pkg  # type: ignore

        value = getattr(anki_pkg, "__version__", None)
        if value:
            return str(value)
    except Exception:
        pass

    return ""


def clean_label(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).replace("&", "")
    try:
        text = unicodedata.normalize("NFKD", text)
        text = text.encode("ascii", "ignore").decode("ascii")
    except Exception:
        pass
    return text.lower().strip()


def is_upgrade_downgrade_action(action: Any) -> bool:
    try:
        name = clean_label(action.objectName())
    except Exception:
        name = ""
    try:
        text = clean_label(action.text())
    except Exception:
        text = ""
    combined = "%s %s" % (name, text)
    return "upgrade" in combined and "downgrade" in combined


def _iter_action_tree(menu_like: Any) -> Iterable[Any]:
    actions = []
    try:
        actions = list(menu_like.actions())
    except Exception:
        return

    for action in actions:
        yield action
        try:
            submenu = action.menu()
        except Exception:
            submenu = None
        if submenu:
            for nested in _iter_action_tree(submenu):
                yield nested


def _action_is_triggerable(action: Any) -> bool:
    try:
        if hasattr(action, "isVisible") and not action.isVisible():
            return False
    except Exception:
        return False

    try:
        if hasattr(action, "isEnabled") and not action.isEnabled():
            return False
    except Exception:
        return False

    return True


def launcher_executable_available() -> bool:
    try:
        from aqt.package import launcher_executable  # type: ignore

        executable = launcher_executable()
        return bool(executable and Path(executable).is_file())
    except Exception:
        return False


def _callable_upgrade_handler(mw: Any):
    for attr in ("on_upgrade_downgrade", "onUpgradeDowngrade"):
        fn = getattr(mw, attr, None)
        if callable(fn):
            return fn
    return None


def _resolve_native_launcher(mw: Any):
    if not launcher_executable_available():
        return None
    handler = _callable_upgrade_handler(mw)
    if handler is not None:
        return handler
    form = getattr(mw, "form", None)
    for menu_name in ("menuTools", "menubar"):
        menu = getattr(form, menu_name, None)
        for action in _iter_action_tree(menu):
            if is_upgrade_downgrade_action(action) and _action_is_triggerable(action):
                return action.trigger
    return None


def native_launcher_available(mw: Any) -> bool:
    """Check the same prerequisites that are required for invocation."""
    return _resolve_native_launcher(mw) is not None


def try_run_native_launcher(mw: Any) -> bool:
    """Hand off to Anki's native launcher flow if it is still available."""
    handler = _resolve_native_launcher(mw)
    if handler is None:
        return False
    try:
        handler()
    except Exception:
        return False
    return True
