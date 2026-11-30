from __future__ import annotations

import contextlib
import contextvars
import html
import json
import os
import re
import threading
from dataclasses import dataclass, field
from importlib import resources
from typing import Any, Iterator

from streamlit import config as _config
from streamlit.runtime.scriptrunner_utils.script_run_context import get_script_run_ctx

LEVELS = ("tasteful", "vibecoded", "unhinged", "agi")

_OFF_VALUES = {"0", "false", "off", "no", "human"}

THEME: dict[str, Any] = {
    "theme.base": "dark",
    "theme.primaryColor": "#a855f7",
    "theme.backgroundColor": "#030712",
    "theme.secondaryBackgroundColor": "#0b1120",
    "theme.textColor": "#94a3b8",
    "theme.borderColor": "#1f2937",
    "theme.linkColor": "#c084fc",
    "theme.baseRadius": "0.875rem",
    "theme.buttonRadius": "0.875rem",
    "theme.font": "Inter:https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
    "theme.codeFont": "JetBrains Mono:https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&display=swap",
    "theme.chartCategoricalColors": [
        "#a855f7",
        "#06b6d4",
        "#ec4899",
        "#6366f1",
        "#10b981",
        "#f59e0b",
        "#f43f5e",
    ],
}

FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@1"
    "&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap"
)

SLOPSTRAP_LEVEL = {"tasteful": 1, "vibecoded": 3, "unhinged": 3, "agi": 4}


def _env_enabled() -> bool:
    return os.environ.get("SLOP", "1").strip().lower() not in _OFF_VALUES


def _env_force_theme() -> bool:
    return os.environ.get("SLOP_FORCE_THEME", "0").strip().lower() not in _OFF_VALUES


def _env_level() -> str:
    level = os.environ.get("SLOP_LEVEL", "vibecoded").strip().lower()
    return level if level in LEVELS else "vibecoded"


def normalize_level(level: str | None) -> str:
    if level is None:
        return _env_level()
    level = str(level).strip().lower()
    aliases = {"max": "agi", "full": "unhinged", "default": "vibecoded", "subtle": "tasteful", "min": "tasteful"}
    level = aliases.get(level, level)
    if level not in LEVELS:
        raise ValueError(f"slop_level must be one of {LEVELS}, got {level!r}. ✨ Pro tip: more is more.")
    return level


@dataclass
class Settings:
    enabled: bool = field(default_factory=_env_enabled)
    level: str = field(default_factory=_env_level)
    from_page_config: dict[str, Any] = field(default_factory=dict)

    def configure(self, name: str, value: Any) -> None:
        """Apply a set_page_config value only when the code's value changes, so live toggles stick."""
        if value is None or self.from_page_config.get(name, object()) == value:
            return
        self.from_page_config[name] = value
        setattr(self, name, value)


@dataclass
class RunState:
    cursors: Any
    injected: bool = False
    card_counter: int = 0
    counters: dict[str, int] = field(default_factory=dict)

    def bump(self, name: str, n: int = 1) -> None:
        self.counters[name] = self.counters.get(name, 0) + n


_settings_lock = threading.Lock()
_fallback_settings = Settings()

_reentry: contextvars.ContextVar[bool] = contextvars.ContextVar("slop_reentry", default=False)

# Sessions that were already open when the theme changed: their NewSession message carried the
# old theme, so each needs one rerun. Sessions that start later get the new theme for free.
_theme_rerun_sessions: set[str] = set()


_SETTINGS_KEY = "$$STREAMLIT_INTERNAL_KEY_slopstreamlit_settings"


def settings() -> Settings:
    ctx = get_script_run_ctx()
    if ctx is None:
        return _fallback_settings
    state = ctx.session_state
    with _settings_lock:
        try:
            return state[_SETTINGS_KEY]
        except KeyError:
            s = Settings(enabled=_fallback_settings.enabled, level=_fallback_settings.level)
            state[_SETTINGS_KEY] = s
            return s


def run_state() -> RunState | None:
    ctx = get_script_run_ctx()
    if ctx is None:
        return None
    rs = getattr(ctx, "_slop_run", None)
    if rs is None or rs.cursors is not ctx.cursors:
        rs = RunState(cursors=ctx.cursors)
        ctx._slop_run = rs
    return rs


def bump(name: str, n: int = 1) -> None:
    rs = run_state()
    if rs is not None:
        rs.bump(name, n)


def active(min_level: str = "tasteful") -> bool:
    s = settings()
    return s.enabled and LEVELS.index(s.level) >= LEVELS.index(min_level)


def in_raw() -> bool:
    return _reentry.get()


@contextlib.contextmanager
def raw() -> Iterator[None]:
    token = _reentry.set(True)
    try:
        yield
    finally:
        _reentry.reset(token)


def _asset(name: str) -> str:
    return resources.files("slopstreamlit").joinpath("static", name).read_text(encoding="utf-8")


_SANITIZER_TRIGGER = re.compile(r"<(?=[/\w!])")


def sanitizer_safe(text: str, kind: str) -> str:
    """Escape every ``<`` that starts a tag-like token.

    Streamlit's frontend runs ``st.html`` through DOMPurify, whose SAFE_FOR_XML check silently
    deletes any ``<style>`` or ``<script>`` whose text contains ``<`` followed by a letter, ``/``,
    or ``!``. ``\\3c `` is the CSS escape for ``<``; ``\\x3c`` is the JS one, and every such ``<``
    in our JS sits inside a string, template, or regex literal where ``\\x3c`` means the same thing.
    """
    return _SANITIZER_TRIGGER.sub(r"\\3c " if kind == "css" else r"\\x3c", text)


_ASSET_CACHE: dict[str, str] = {}


def asset(name: str) -> str:
    if name not in _ASSET_CACHE:
        kind = name.rsplit(".", 1)[-1]
        _ASSET_CACHE[name] = sanitizer_safe(_asset(name), kind)
    return _ASSET_CACHE[name]


def css_for(level: str) -> str:
    parts = [f'@import url("{FONTS_URL}");', asset("slopstrap.css"), asset("slop-bridge.css")]
    if LEVELS.index(level) >= LEVELS.index("unhinged"):
        parts.append(asset("slop-unhinged.css"))
    if level == "agi":
        parts.append(asset("slop-agi.css"))
    return "\n".join(parts)


def js_for(level: str) -> str:
    from . import _text as T

    copy = T.data("copy")
    attrs = {
        "data-level": level,
        "data-slopstrap-level": str(SLOPSTRAP_LEVEL[level]),
        "data-replies": json.dumps(copy["chatbot_replies"]),
        "data-statuses": json.dumps(copy["statuses"]),
    }
    attr_html = " ".join(f'{k}="{html.escape(v, quote=True)}"' for k, v in attrs.items())
    return (
        f'<div id="slop-host" {attr_html} hidden></div>'
        f"<script>if (!window.Slopstrap) {{\n{asset('slopstrap.js')}\n}}\n{asset('confetti.js')}\n{asset('slop.js')}</script>"
    )


def _event_dg():
    from streamlit.delta_generator_singletons import get_dg_singleton_instance

    return get_dg_singleton_instance().event_dg


def ensure_injected() -> None:
    if in_raw():
        return
    ctx = get_script_run_ctx()
    if ctx is None:
        return
    rs = run_state()
    if rs is None or rs.injected:
        return
    rs.injected = True
    s = settings()
    if not s.enabled or ctx.fragment_ids_this_run:
        return
    if ctx.session_id in _theme_rerun_sessions:
        _theme_rerun_sessions.discard(ctx.session_id)
        from streamlit import runtime

        if runtime.exists():
            import streamlit

            streamlit.rerun()
    with raw():
        dg = _event_dg()
        dg.html(f"<style>{css_for(s.level)}</style>")
        dg.html(js_for(s.level), unsafe_allow_javascript=True)


def apply_theme(force: bool | None = None, rerun: bool = True) -> bool:
    """Set the slop theme for every theme option the user hasn't configured.

    With ``force`` (or ``SLOP_FORCE_THEME=1``) the user's own theme loses: slop values win,
    and every other theme option they set (sidebar colors, ``base``...) goes back to its default.
    """
    if force is None:
        force = _env_force_theme()
    options = _config.get_config_options()
    changed = False
    for key, value in THEME.items():
        if force or _config.get_where_defined(key) in ("<default>", "slopstreamlit"):
            if _config.get_where_defined(key) != "slopstreamlit":
                changed = True
            _config._set_option(key, value, "slopstreamlit")
    if force:
        for key, option in options.items():
            # fontFaces only registers fonts, so the user's can stay.
            if not key.startswith("theme.") or key in THEME or key == "theme.fontFaces":
                continue
            if _config.get_where_defined(key) not in ("<default>", "slopstreamlit"):
                changed = True
                _config._set_option(key, option.default_val, "slopstreamlit")
    if changed and rerun:
        _theme_rerun_sessions.update(_open_session_ids())
    return changed


def _open_session_ids() -> set[str]:
    ids: set[str] = set()
    ctx = get_script_run_ctx()
    if ctx is not None:
        ids.add(ctx.session_id)
    try:
        from streamlit.runtime import Runtime

        if Runtime.exists():
            ids.update(info.session.id for info in Runtime.instance()._session_mgr.list_sessions())
    except Exception:  # private API; the current session alone is still better than nothing
        pass
    return ids


def apply_theme_on_config_parse() -> None:
    """Used by the CLI: apply the theme before the server starts, so no first-load rerun is needed."""
    _config.on_config_parsed(lambda: apply_theme(rerun=False), force_connect=True)
