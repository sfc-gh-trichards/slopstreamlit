"""Streamlit, but it looks like an LLM made it. ✨

    import slopstreamlit as st

    st.set_page_config(page_title="My App", slop_level="unhinged")
    st.title("Build the future of dashboards")
"""

from __future__ import annotations

import sys as _sys
from typing import Any

import streamlit as _st

globals().update({k: v for k, v in vars(_st).items() if not k.startswith("_") and not k.startswith("experimental_")})

from . import _engine, _patch  # noqa: E402
from ._engine import LEVELS  # noqa: E402

__version__ = "4.2.0-ai"

_orig_set_page_config = _st.set_page_config


def set_page_config(*args: Any, slop: bool | None = None, slop_level: str | None = None, **kwargs: Any) -> None:
    """``st.set_page_config`` plus two extra knobs.

    slop: turn the slop on or off for this session. Defaults to on (or the ``SLOP`` env var).
    slop_level: "tasteful", "vibecoded" (default), "unhinged", or "agi".
    """
    s = _engine.settings()
    s.configure("enabled", None if slop is None else bool(slop))
    s.configure("level", None if slop_level is None else _engine.normalize_level(slop_level))
    _engine.ensure_injected()
    if _engine.active("vibecoded"):
        if kwargs.get("page_icon") is None and (len(args) < 2 or args[1] is None):
            kwargs["page_icon"] = "✨"
        title = kwargs.get("page_title")
        if isinstance(title, str) and not title.startswith("✨"):
            kwargs["page_title"] = f"✨ {title} | AI-Powered"
    _orig_set_page_config(*args, **kwargs)


def enable(level: str | None = None) -> None:
    """Turn slop on for the current session (or the whole process outside a script run)."""
    s = _engine.settings()
    s.enabled = True
    if level is not None:
        s.level = _engine.normalize_level(level)


def disable() -> None:
    """Turn slop off for the current session. Why would you do this."""
    _engine.settings().enabled = False


def force_theme() -> None:
    """Override the app's own ``[theme]`` config with the slop theme (same as ``SLOP_FORCE_THEME=1``).

    Normally slopstreamlit only fills in theme options you haven't set. Call this once, at the
    top of the main script, when an existing app's ``.streamlit/config.toml`` theme is in the way.
    """
    _engine.apply_theme(force=True)


def patch() -> None:
    _patch.patch()
    _st.set_page_config = set_page_config


def unpatch() -> None:
    _patch.unpatch()
    _st.set_page_config = _orig_set_page_config


patch()
_patch.rebind(_sys.modules[__name__])
spinner = _st.spinner

if _engine._fallback_settings.enabled:
    _engine.apply_theme()

from . import slop  # noqa: E402


def __getattr__(name: str) -> Any:
    return getattr(_st, name)
