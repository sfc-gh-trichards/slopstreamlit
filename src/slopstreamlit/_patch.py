from __future__ import annotations

import functools
import html as _html
import inspect
import random
import types
import uuid
from typing import Any, Callable

import streamlit
from streamlit.delta_generator import DeltaGenerator

from . import _engine as E
from . import _text as T

Transform = Callable[[Callable[..., Any], inspect.BoundArguments], Any]

_PATCHED: dict[str, Callable[..., Any]] = {}


def _bind(orig: Callable[..., Any], self: DeltaGenerator, args: tuple, kwargs: dict) -> inspect.BoundArguments:
    sig = inspect.signature(orig)
    ba = sig.bind(self, *args, **kwargs)
    return ba


def _call(orig: Callable[..., Any], ba: inspect.BoundArguments) -> Any:
    return orig(*ba.args, **ba.kwargs)


def _has_param(orig: Callable[..., Any], name: str) -> bool:
    return name in inspect.signature(orig).parameters


def _wrap(name: str, transform: Transform, min_level: str = "vibecoded", pop: tuple[str, ...] = ()) -> None:
    orig = getattr(DeltaGenerator, name, None)
    if orig is None or getattr(orig, "__slop_original__", None) is not None:
        return

    @functools.wraps(orig)
    def wrapper(self: DeltaGenerator, *args: Any, **kwargs: Any) -> Any:
        extras = {k: kwargs.pop(k) for k in pop if k in kwargs}
        if E.in_raw():
            return orig(self, *args, **kwargs)
        E.ensure_injected()
        if not E.active(min_level):
            return orig(self, *args, **kwargs)
        ba = _bind(orig, self, args, kwargs)
        ba.arguments.update(extras)
        with E.raw():
            return transform(orig, ba)

    wrapper.__slop_original__ = orig  # type: ignore[attr-defined]
    _PATCHED[name] = orig
    setattr(DeltaGenerator, name, wrapper)


def _arg(ba: inspect.BoundArguments, name: str, default: Any = None) -> Any:
    return ba.arguments.get(name, default)


def _strip_extras(ba: inspect.BoundArguments, *names: str) -> dict[str, Any]:
    return {n: ba.arguments.pop(n) for n in names if n in ba.arguments}


def _pill_html(text: str) -> str:
    return (
        '<div class="slop-pill slop-pill-shimmer"><span class="slop-dot slop-dot-green"></span>'
        f"<span>{_html.escape(text)}</span></div>"
    )


def _title(orig, ba):
    body = str(_arg(ba, "body", ""))
    dg: DeltaGenerator = ba.arguments["self"]
    if dg._root_container == 0:
        dg.html(_pill_html(T.eyebrow(body)))
        E.bump("pills")
    ba.arguments["body"] = T.with_serif(body)
    E.bump("gradients")
    E.bump("serif_words")
    return _call(orig, ba)


def _header(orig, ba):
    body = str(_arg(ba, "body", ""))
    if not T.starts_with_emoji(body) and not _arg(ba, "icon"):
        if _has_param(orig, "icon"):
            ba.arguments["icon"] = T.heading_emoji(body)
        else:
            body = f"{T.heading_emoji(body)} {body}"
    ba.arguments["body"] = T.with_serif(body)
    if _has_param(orig, "divider") and not _arg(ba, "divider"):
        ba.arguments["divider"] = "rainbow"
    E.bump("gradients")
    return _call(orig, ba)


def _button(orig, ba):
    label = str(_arg(ba, "label", ""))
    if not _arg(ba, "icon"):
        ba.arguments["label"] = T.button_label(label, unhinged=E.active("unhinged"))
    else:
        ba.arguments["label"] = label if label.endswith("→") else f"{label} →"
    E.bump("shiny_buttons")
    return _call(orig, ba)


def _metric(orig, ba):
    label = str(_arg(ba, "label", ""))
    if _arg(ba, "delta") is None:
        ba.arguments["delta"] = T.fake_delta(label)
        ba.arguments["delta_color"] = "normal"
        E.bump("fake_deltas")
    if E.active("unhinged"):
        ba.arguments["label"] = T.hedge(label)
    if _has_param(orig, "border") and "border" not in ba.arguments:
        ba.arguments["border"] = True
    E.bump("stat_cards")
    return _call(orig, ba)


def _alert(kind: str):
    icon, title = T.data("copy")["alerts"][kind]

    def transform(orig, ba):
        if not _arg(ba, "icon"):
            ba.arguments["icon"] = icon
        if _has_param(orig, "title"):
            if _arg(ba, "title") is None:
                ba.arguments["title"] = title
        else:
            ba.arguments["body"] = f"**{title}:** {_arg(ba, 'body', '')}"
        E.bump("alerts")
        return _call(orig, ba)

    return transform


def _spinner(orig, ba):
    text = _arg(ba, "text", "In progress...")
    phrases = T.data("copy")["spinners"]
    if E.active("unhinged") or text in ("In progress...", "Running...", "Loading..."):
        text = random.choice(phrases)
    elif not T.starts_with_emoji(str(text)):
        text = f"✨ {text}"
    ba.arguments["text"] = text
    return _call(orig, ba)


def _toast(orig, ba):
    body = str(_arg(ba, "body", ""))
    if not T.ends_with_emoji(body):
        body = f"{body} {random.choice(T.data('copy')['toast_suffixes'])}"
    ba.arguments["body"] = body
    if not _arg(ba, "icon"):
        ba.arguments["icon"] = "✨"
    return _call(orig, ba)


def _balloons(orig, ba):
    nonce = uuid.uuid4().hex
    E.bump("confetti")
    return E._event_dg().html(
        f'<div data-slop-confetti="{nonce}" hidden></div><script>{E.asset("confetti.js")}\nwindow.__slopConfetti();</script>',
        unsafe_allow_javascript=True,
    )


def _markdown(orig, ba):
    body = _arg(ba, "body")
    if not isinstance(body, str) or _arg(ba, "unsafe_allow_html"):
        return _call(orig, ba)
    new, stats = T.sloppify_prose(body, unhinged=E.active("unhinged"))
    for k, v in stats.items():
        E.bump(k, v)
    ba.arguments["body"] = new
    return _call(orig, ba)


def _caption(orig, ba):
    body = _arg(ba, "body")
    if isinstance(body, str) and not T.ends_with_emoji(body) and not _arg(ba, "unsafe_allow_html"):
        ba.arguments["body"] = f"{body} ✨"
        E.bump("sparkles")
    return _call(orig, ba)


def _growth(data: Any, x: str | None) -> Any:
    try:
        import pandas as pd
    except ImportError:
        return data
    if isinstance(data, pd.Series):
        return data.abs().cumsum() if pd.api.types.is_numeric_dtype(data) else data
    if isinstance(data, pd.DataFrame):
        out = data.copy()
        if x is not None and x in out.columns:
            out = out.sort_values(x)
        for col in out.columns:
            if col != x and pd.api.types.is_numeric_dtype(out[col]):
                out[col] = out[col].abs().cumsum()
        return out
    return data


def _chart(orig, ba):
    growth = ba.arguments.pop("growth_mindset", None)
    if growth is None:
        growth = E.active("unhinged")
    if growth and _arg(ba, "data") is not None:
        ba.arguments["data"] = _growth(_arg(ba, "data"), _arg(ba, "x"))
        E.bump("lines_that_only_go_up")
    return _call(orig, ba)


def _row_count(data: Any) -> int | None:
    for attr in ("shape",):
        shape = getattr(data, attr, None)
        if shape is not None and len(shape) > 0:
            try:
                return int(shape[0])
            except (TypeError, ValueError):
                pass
    try:
        return len(data)
    except TypeError:
        return None


def _dataframe(orig, ba):
    result = _call(orig, ba)
    dg: DeltaGenerator = ba.arguments["self"]
    n = _row_count(_arg(ba, "data"))
    claim = f"Showing {T.fmt_big(max(n or 1, 1) * 12_400)}+ rows, probably" if n is not None else "Showing all the rows, probably"
    dg.html(
        f'<div class="slop-df-caption"><span class="slop-badge slop-badge-ai">AI-ENHANCED</span>'
        f"<span>✨ {_html.escape(claim)}</span></div>"
    )
    E.bump("ai_enhanced_tables")
    return result


def _container(orig, ba):
    if _arg(ba, "border") is None and E.active("unhinged"):
        ba.arguments["border"] = True
        E.bump("cards")
    return _call(orig, ba)


def patch() -> None:
    _wrap("title", _title)
    _wrap("header", _header)
    _wrap("subheader", _header)
    for name in ("button", "form_submit_button", "link_button", "download_button"):
        if hasattr(DeltaGenerator, name):
            _wrap(name, _button)
    _wrap("metric", _metric)
    for kind in ("info", "success", "warning", "error"):
        _wrap(kind, _alert(kind))
    _wrap("spinner", _spinner)
    _wrap("toast", _toast)
    _wrap("balloons", _balloons)
    _wrap("markdown", _markdown)
    _wrap("caption", _caption)
    for name in ("line_chart", "area_chart", "bar_chart", "scatter_chart"):
        if hasattr(DeltaGenerator, name):
            _wrap(name, _chart, pop=("growth_mindset",))
    _wrap("dataframe", _dataframe)
    _wrap("container", _container, min_level="unhinged")
    rebind(streamlit)
    if not hasattr(DeltaGenerator, "spinner"):
        _wrap_module_spinner()


_ORIG_MODULE_SPINNER: Callable[..., Any] | None = None


def _wrap_module_spinner() -> None:
    global _ORIG_MODULE_SPINNER
    orig = streamlit.spinner
    if getattr(orig, "__slop_original__", None) is not None:
        return

    @functools.wraps(orig)
    def spinner(*args: Any, **kwargs: Any) -> Any:
        if E.in_raw():
            return orig(*args, **kwargs)
        E.ensure_injected()
        if not E.active("vibecoded"):
            return orig(*args, **kwargs)
        ba = inspect.signature(orig).bind(*args, **kwargs)
        return _spinner(orig, ba)

    spinner.__slop_original__ = orig  # type: ignore[attr-defined]
    _ORIG_MODULE_SPINNER = orig
    streamlit.spinner = spinner


def _is_dg_method(name: str, obj: Any) -> bool:
    if name.startswith("experimental_"):
        return False
    return type(obj) is types.MethodType and isinstance(obj.__self__, DeltaGenerator)


def rebind(module: Any) -> None:
    """Point module-level aliases like ``streamlit.button`` at the patched methods."""
    for name, obj in list(vars(module).items()):
        if _is_dg_method(name, obj) and name in _PATCHED:
            setattr(module, name, getattr(obj.__self__, name))


def unpatch() -> None:
    global _ORIG_MODULE_SPINNER
    for name, orig in _PATCHED.items():
        setattr(DeltaGenerator, name, orig)
    _PATCHED.clear()
    if _ORIG_MODULE_SPINNER is not None:
        streamlit.spinner = _ORIG_MODULE_SPINNER
        _ORIG_MODULE_SPINNER = None
    rebind_original(streamlit)


def rebind_original(module: Any) -> None:
    for name, obj in list(vars(module).items()):
        if _is_dg_method(name, obj):
            setattr(module, name, getattr(obj.__self__, name))
