"""Bonus components, rendered with Slopstrap's own markup so they look exactly like the real thing.

    import slopstreamlit as st

    if st.slop.hero("Make your app look hastily vibecoded", brand="SlopStreamlit"):
        st.balloons()
    st.slop.marquee()
    st.slop.testimonials(3)
"""

from __future__ import annotations

import functools
import html as _html
import re
import uuid
from typing import Any, Callable, Iterable, Sequence, TypeVar

import streamlit as _st

from . import _engine as E
from . import _text as T

F = TypeVar("F", bound=Callable[..., Any])

ACCENTS = ("purple", "cyan", "emerald", "amber", "pink", "indigo")
ICON_VARIANTS = ("", "slop-icon-cyan", "slop-icon-emerald", "slop-icon-amber", "slop-icon-pink", "slop-icon-indigo")
DOTS = ("green", "purple", "cyan", "amber", "pink", "red", "indigo", "rainbow")
SLOPSTRAP_INDUSTRIES = {"saas", "ai", "fintech", "robotics", "devices", "defense"}
EYEBROWS = ("🧩 Production-Ready", "✨ Features", "🚀 Why teams switch", "⚡ Built different", "🤖 AI-Native", "📈 By the numbers")


def _component(fn: F) -> F:
    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        E.ensure_injected()
        E.bump("components")
        with E.raw():
            return fn(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def _esc(text: Any) -> str:
    return _html.escape(str(text))


def _html_out(body: str) -> None:
    _st.html(body)


def _uid(*parts: Any) -> str:
    return "slop-" + uuid.uuid5(uuid.NAMESPACE_OID, "\x1f".join(map(str, parts))).hex[:10]


def _ul_class(style: str | None = None, color: str | None = None, animated: bool = True) -> str:
    cls = ["slop-underline"]
    if style in ("double", "squiggle"):
        cls.append(f"slop-underline-{style}")
    if color in ("cyan", "amber", "emerald", "pink", "rainbow"):
        cls.append(f"slop-underline-{color}")
    if animated:
        cls.append("slop-underline-animated")
    return " ".join(cls)


_WORD = re.compile(r"^([\"'“(]*)([A-Za-z][A-Za-z'’-]*)([^A-Za-z]*)$")


def headline(
    text: str,
    *,
    serif: str | None = None,
    underline: str | None = None,
    gradient: str | None = None,
    underline_style: str | None = None,
    underline_color: str | None = None,
    auto: bool = True,
) -> str:
    """HTML for a Slopstrap headline: one underlined word, one gradient phrase, one italic serif word."""
    tokens = re.split(r"(\s+)", text)
    words = [(i, m) for i, tok in enumerate(tokens) if (m := _WORD.match(tok))]
    lowered = {i: m.group(2).lower() for i, m in words}
    content = [i for i, _ in words if lowered[i] not in T._STOPWORDS]

    def find(word: str | None) -> int | None:
        if not word:
            return None
        return next((i for i, m in words if m.group(2).lower() == word.lower()), None)

    serif_i = find(serif or (T.serif_word(text) if auto else None))
    ul_i = find(underline)
    if ul_i is None and auto:
        after_your = [i for i, m in words if i >= 2 and lowered.get(i - 2) == "your"]
        pool = [i for i in (after_your or content) if i != serif_i]
        ul_i = pool[0] if after_your and pool else (T.pick(pool, text, "ul") if pool else None)
    grad: set[int] = set()
    if gradient:
        g = find(gradient.split()[0])
        if g is not None:
            grad = {g, g + 2} if len(gradient.split()) > 1 else {g}
    elif auto and len(content) >= 4:
        pairs = [i for i in content if i + 2 in lowered and i + 2 in content and {i, i + 2}.isdisjoint({serif_i, ul_i})]
        if pairs:
            g = T.pick(pairs, text, "grad")
            grad = {g, g + 2}

    out = []
    for i, tok in enumerate(tokens):
        m = _WORD.match(tok)
        if not m:
            if i - 1 in grad and i + 1 in grad:
                out.append(tok)
            else:
                out.append(_esc(tok))
            continue
        pre, core, post = (_esc(m.group(1)), _esc(m.group(2)), _esc(m.group(3)))
        if i == serif_i:
            core = f'<span class="slop-serif-emphasis slop-text-gradient-hot">{core}</span>'
        elif i == ul_i:
            core = f'<span class="{_ul_class(underline_style, underline_color)}">{core}</span>'
        elif i in grad:
            if i - 2 in grad:
                core = f"{core}</span>"
            if i + 2 in grad:
                core = f'<span class="slop-text-gradient">{core}'
            if len(grad) == 1:
                core = f'<span class="slop-text-gradient">{core}</span>'
        out.append(pre + core + post)
    return "".join(out)


def serif(text: str) -> str:
    """HTML for one arbitrary italic serif word. Use inside ``st.html`` or ``unsafe_allow_html``."""
    return f'<span class="slop-serif-emphasis slop-text-gradient-hot">{_esc(text)}</span>'


def underline(text: str, style: str | None = None, color: str | None = None) -> str:
    """HTML for a handwritten marker underline: style in {None, "double", "squiggle"}."""
    return f'<span class="{_ul_class(style, color)}">{_esc(text)}</span>'


def slopify(text: str, unhinged: bool = True) -> str:
    """Return ``text`` rewritten by a very confident autocomplete."""
    return T.sloppify_prose(text, unhinged=unhinged)[0]


@_component
def pill(text: str = "✨ Introducing v2.0 — Now with Agentic Workflows →", color: str = "green", shimmer: bool = True) -> None:
    cls = "slop-pill slop-pill-shimmer" if shimmer else "slop-pill"
    _html_out(f'<div class="{cls}"><span class="slop-dot slop-dot-{_esc(color)}"></span><span>{_esc(text)}</span></div>')


@_component
def badge(*labels: str, kind: str | None = None) -> None:
    labels = labels or ("✨ Most popular", "AI-Powered", "✓ Verified", "Beta", "Early access", "10x faster", "SOC2 Type ∞")
    kinds = ("popular", "ai", "emerald", "cyan", "amber", "pink")
    _html_out(
        '<div class="slop-row">'
        + "".join(f'<span class="slop-badge slop-badge-{_esc(kind or kinds[i % len(kinds)])}">{_esc(t)}</span>' for i, t in enumerate(labels))
        + "</div>"
    )


@_component
def status(*items: str, color: str | None = None) -> None:
    """Blinking status pills hooked up to absolutely no backend."""
    items = items or ("All Systems Operational", "AI Engine Active", "Quantum Synced", "Thinking Really Hard", "0 Real Incidents", "RGB Overclocked")
    _html_out(
        '<div class="slop-row" style="gap:0.75rem">'
        + "".join(
            f'<span class="slop-status"><span class="slop-dot slop-dot-{_esc(color or DOTS[i % len(DOTS)])}"></span> {_esc(t)}</span>'
            for i, t in enumerate(items)
        )
        + "</div>"
    )


@_component
def hero(
    title: str = "Make your app look hastily vibecoded.",
    subtitle: str | None = "It's not just a framework — it's a load-bearing accelerant to make anything look like it was made by an LLM.",
    *,
    brand: str | None = None,
    eyebrow: str | None = None,
    cta: str | None = "🧩 Browse the components →",
    secondary_cta: str | None = "⚡ See it in action",
    key: str = "slop-hero",
) -> bool:
    """A Slopstrap landing-page hero. Returns True when the primary CTA is clicked."""
    eyebrow = eyebrow or T.eyebrow(title)
    if brand:
        heading = (
            f'<h1 class="slop-h1" style="font-size:clamp(3.5rem, 9vw, 6.25rem);margin-bottom:0.5rem">'
            f'<span class="slop-text-gradient">{_esc(brand)}</span></h1>'
            f'<p style="font-size:clamp(1.35rem, 2.8vw, 2rem);font-weight:700;letter-spacing:-0.025em;color:#f8fafc;margin:0 0 1.25rem">'
            f"{headline(title)}</p>"
        )
    else:
        heading = f'<h1 class="slop-h1">{headline(title)}</h1>'
    _html_out(
        '<section class="slop-center slop-st-hero">'
        f'<div class="slop-pill slop-pill-shimmer"><span class="slop-dot slop-dot-green"></span><span>{_esc(eyebrow)}</span></div>'
        + heading
        + (f'<p class="slop-lead">{_esc(subtitle)}</p>' if subtitle else "")
        + "</section>"
    )
    clicked = False
    if cta or secondary_cta:
        with _st.container(horizontal=True, horizontal_alignment="center", key=f"{key}-ctas"):
            if cta:
                clicked = _st.button(cta, type="primary", key=f"{key}-cta")
            if secondary_cta:
                _st.button(secondary_cta, key=f"{key}-cta2")
    return clicked


@_component
def section(title: str, subtitle: str | None = None, *, eyebrow: str | None = None, color: str = "green") -> None:
    """A centered Slopstrap section heading: pill, headline with underline + gradient + serif word, lead."""
    eyebrow = eyebrow or T.pick(EYEBROWS, title)
    _html_out(
        '<div class="slop-center slop-st-head">'
        f'<span class="slop-pill"><span class="slop-dot slop-dot-{_esc(color)}"></span> {_esc(eyebrow)}</span>'
        f'<h2 class="slop-h2" style="line-height:1.25">{headline(title)}</h2>'
        + (f'<p class="slop-lead">{_esc(subtitle)}</p>' if subtitle else "")
        + "</div>"
    )


@_component
def component_header(number: int | str, title: str, tag: str = "", description: str = "", *, color: str = "green", label: str = "Live example") -> None:
    """A numbered catalog entry header, like each section of the Slopstrap site."""
    tag_html = (
        f'<span class="slop-badge slop-badge-emerald"><span class="slop-dot slop-dot-{_esc(color)}"></span> {_esc(tag)}</span>' if tag else ""
    )
    num = f"{int(number):02d}" if str(number).isdigit() else str(number)
    _html_out(
        '<div class="slop-st-comp">'
        f'<div class="slop-st-comp-row"><span class="slop-st-num">{_esc(num)}</span><h3 class="slop-h3">{_esc(title)}</h3>{tag_html}</div>'
        + (f'<p class="slop-muted">{_esc(description)}</p>' if description else "")
        + f'<div class="slop-st-preview-label"><span>{_esc(label)}</span><span>No backend required</span></div>'
        + "</div>"
    )


_PY_TOKEN = re.compile(
    r"(?P<str>&quot;.*?&quot;|&#x27;.*?&#x27;)"
    r"|(?P<kw>\b(?:import|from|as|def|return|if|else|elif|with|for|in|while|class|True|False|None|not|and|or|pip|install)\b)"
)


def _highlight(code: str, language: str | None) -> str:
    def repl(m: re.Match[str]) -> str:
        kind = "tok-str" if m.group("str") else "tok-kw"
        return f'<span class="{kind}">{m.group(0)}</span>'

    lines = []
    for line in code.split("\n"):
        hash_at = line.find("#") if language in (None, "python", "py", "bash", "sh", "toml") else -1
        body, comment = (line[:hash_at], line[hash_at:]) if hash_at >= 0 else (line, "")
        body = _esc(body)
        if language in (None, "python", "py"):
            body = _PY_TOKEN.sub(repl, body)
        if comment:
            body += f'<span class="tok-comment">{_esc(comment)}</span>'
        lines.append(body)
    return "\n".join(lines)


@_component
def terminal(code: str, title: str = "⚡ Quickstart — Zero Build Tools, Just Drop In The Slop", *, language: str | None = "python", beam: bool = True) -> None:
    """A Slopstrap terminal window with traffic lights, a rotating border beam, and a copy button."""
    uid = _uid("terminal", code)
    _html_out(
        f'<div class="slop-terminal{" slop-card-beam" if beam else ""}" style="max-width:820px;margin:0 auto">'
        '<div class="slop-terminal-header"><span class="slop-traffic-lights"><span></span><span></span><span></span></span>'
        f'<span>{_esc(title)}</span>'
        f'<button type="button" class="slop-btn slop-btn-ghost slop-btn-sm" data-slop-copy="#{uid}">Copy Snippet</button></div>'
        f'<pre class="slop-code" id="{uid}">{_highlight(code, language)}</pre></div>'
    )


def _card_html(item: Any, i: int, extra_class: str = "", heading: str = "h3") -> str:
    if isinstance(item, str):
        item = {"title": item}
    title = item.get("title", "")
    body = item.get("body", item.get("text", ""))
    icon = item.get("icon") or T.pick(T.data("emoji")["fallback"], title, i)
    accent = item.get("accent") or ACCENTS[i % len(ACCENTS)]
    tag = item.get("tag")
    classes = ["slop-card", extra_class]
    if item.get("beam"):
        classes.append("slop-card-beam")
    else:
        classes.append(f"slop-border-l-{accent}")
    tag_html = ""
    if tag:
        tag_html = (
            f'<div class="slop-row-between slop-mb-1"><span class="slop-badge slop-badge-{"cyan" if item.get("beam") else "ai"}">{_esc(tag)}</span>'
            f'<span class="slop-dot slop-dot-{DOTS[(i + 1) % len(DOTS)]}"></span></div>'
        )
    icon_html = "" if tag else f'<div class="slop-icon-box {ICON_VARIANTS[i % len(ICON_VARIANTS)]}">{_esc(icon)}</div>'
    nested = item.get("nested")
    nested_html = f'<div class="slop-card-nested slop-border-l-{ACCENTS[(i + 1) % len(ACCENTS)]}">{_esc(nested)}</div>' if nested else ""
    return (
        f'<div class="{" ".join(c for c in classes if c)}">'
        + tag_html
        + icon_html
        + f'<{heading} class="slop-h3">{_esc(icon)} {_esc(title)}</{heading}>'
        + (f'<p class="slop-muted" style="margin:0">{_esc(body)}</p>' if body else "")
        + nested_html
        + "</div>"
    )


@_component
def card(title: str, body: str = "", *, icon: str | None = None, accent: str | None = None, beam: bool = False, nested: str | None = None) -> None:
    """A frosted glass card. Pass ``nested=`` for a card inside a card."""
    _html_out(_card_html({"title": title, "body": body, "icon": icon, "accent": accent, "beam": beam, "nested": nested}, 0))


@_component
def features(items: Sequence[Any] | None = None) -> None:
    """The classic symmetrical 3-card feature grid."""
    items = items or [
        {"title": "Blazing Fast", "body": "Ship at unprecedented velocity with zero restraint.", "icon": "⚡"},
        {"title": "AI-Native", "body": "Every pixel generated by a water-guzzling, nascent machine-god.", "icon": "🤖"},
        {"title": "Enterprise-Ready", "body": "SOC 2 Type ∞. Our auditors loved the gradients.", "icon": "🛡️"},
    ]
    _html_out('<div class="slop-grid-3">' + "".join(_card_html(it, i) for i, it in enumerate(items)) + "</div>")


@_component
def bento(items: Sequence[Any] | None = None) -> None:
    """Fuck it, put it in a bento grid. Spans go 7/5 then 4/4/4, repeating."""
    spans = (7, 5, 4, 4, 4)
    items = items or [
        {"title": "Wide Hero Bento Tile", "body": "Fracture any simple paragraph into an asymmetrical grid of glowing rounded boxes.", "icon": "⚡", "tag": ".slop-bento-7"},
        {"title": "Companion Tile", "body": "Pairs seamlessly with .slop-card-beam.", "icon": "🚀", "beam": True, "tag": ".slop-bento-5"},
        {"title": "Tile 1", "body": "Symmetrical 3-up bottom row.", "icon": "🟢", "tag": ".slop-bento-4", "accent": "emerald"},
        {"title": "Tile 2", "body": "Zero structural hierarchy required.", "icon": "✨", "tag": ".slop-bento-4", "accent": "amber"},
        {"title": "Tile 3", "body": "Oh baby look how they fit.", "icon": "🤖", "tag": ".slop-bento-4", "accent": "pink"},
    ]
    _html_out(
        '<div class="slop-bento">'
        + "".join(_card_html(it, i, f"slop-bento-{spans[i % len(spans)]}", heading="h4") for i, it in enumerate(items))
        + "</div>"
    )


@_component
def stats(items: Sequence[dict[str, str]] | None = None) -> None:
    """Arbitrary stat counters. Yum yum yum the numbers go up up up."""
    items = items or T.data("content")["stats"]
    cells = []
    for i, it in enumerate(items):
        value = _esc(it.get("value", ""))
        cells.append(
            f'<div class="slop-card slop-stat-card slop-border-l-{ACCENTS[i % len(ACCENTS)]}">'
            f'<div class="slop-stat-value" data-slop-count="{value}">{value}</div>'
            f'<div class="slop-stat-label">{_esc(it.get("label", ""))}</div>'
            + (f'<span class="slop-stat-delta">{_esc(it["delta"])}</span>' if it.get("delta") else "")
            + "</div>"
        )
    _html_out('<div class="slop-grid-4">' + "".join(cells) + "</div>")


@_component
def marquee(logos: Iterable[str] | None = None, label: str = "Trusted by innovative teams at the world’s leading companies") -> None:
    """An infinite startup logo marquee for instant credibility (Slopstrap's own SVG logos by default)."""
    if not E.active():
        names = list(logos or T.data("content")["logos"])
        _html_out(f"<p>{_esc(label)}: {_esc(', '.join(names))}</p>")
        return
    if logos is None:
        track = "<div data-slop-marquee></div>"
    else:
        spans = "".join(f'<span class="slop-marquee-logo"><span>{_esc(l)}</span></span>' for l in logos)
        track = f'<div class="slop-marquee"><div class="slop-marquee-track">{spans}{spans}</div></div>'
    _html_out(
        '<div class="slop-st-section-sm">'
        + (f'<div class="slop-st-section-label">{_esc(label)}</div>' if label else "")
        + track
        + "</div>"
    )


@_component
def testimonials(n: int = 3) -> None:
    """Summon 1 to 6 pre-packaged synthetic thought leaders (Dr. Sarah Chen, Marcus Vance, ...)."""
    n = max(1, min(int(n), 6))
    if not E.active():
        people = T.data("content")["testimonials"][:n]
        _html_out("".join(f"<blockquote>“{_esc(p['quote'])}” — {_esc(p['name'])}, {_esc(p['role'])}</blockquote>" for p in people))
        return
    _html_out(f'<div data-slop-testimonials="{n}"></div>')


def prose_text(industry: str = "saas", paragraphs: int = 2) -> str:
    library = T.data("content")["prose"]
    paras = library.get(industry.lower(), library["saas"])
    return "\n\n".join(paras[: max(1, min(int(paragraphs), len(paras)))])


@_component
def prose(industry: str = "saas", paragraphs: int = 2) -> None:
    """Extraneous body copy that almost makes sense.

    Industries: saas, ai, fintech, robotics, devices, defense (from Slopstrap) plus data and plumbing.
    """
    industry = industry.lower()
    if industry in SLOPSTRAP_INDUSTRIES and E.active():
        _html_out(f'<div class="slop-prose" data-slop-prose="{_esc(industry)}" data-slop-paragraphs="{int(paragraphs)}"></div>')
    else:
        paras = prose_text(industry, paragraphs).split("\n\n")
        _html_out('<div class="slop-prose">' + "".join(f"<p>{_esc(p)}</p>" for p in paras) + "</div>")


@_component
def alert(body: str, kind: str = "info", *, title: str | None = None) -> None:
    """A Slopstrap alert: frosted callout, fat left stripe, blinking dot."""
    icon, default_title = T.data("copy")["alerts"].get(kind, ("✨", "AI Insight"))
    border = {"info": "purple", "success": "emerald", "warning": "amber", "error": "rose"}.get(kind, "purple")
    dot = {"info": "purple", "success": "green", "warning": "amber", "error": "red"}.get(kind, "purple")
    _html_out(
        f'<div class="slop-alert slop-border-l-{border}"><span class="slop-dot slop-dot-{dot}" style="margin-top:0.35rem"></span>'
        f"<div><strong>{_esc(icon)} {_esc(title or default_title)}:</strong> {_esc(body)}</div></div>"
    )


@_component
def pricing(tiers: Sequence[dict[str, Any]] | None = None, *, key: str = "slop-pricing") -> str | None:
    """Three tiers, the middle one is MOST POPULAR. Returns the tier name whose CTA was clicked."""
    tiers = tiers or T.data("content")["pricing"]
    clicked = None
    kinds = ("cyan", "ai", "amber", "pink")
    for i, (col, tier) in enumerate(zip(_st.columns(len(tiers), gap="medium"), tiers)):
        with col:
            popular = tier.get("popular")
            feats = "".join(f"<li>{_esc(f)}</li>" for f in tier.get("features", []))
            classes = "slop-card slop-pricing-card " + ("slop-pricing-popular slop-card-beam" if popular else f"slop-border-l-{ACCENTS[i % len(ACCENTS)]}")
            _html_out(
                f'<div style="padding-top:1rem"><div class="{classes}">'
                + ('<span class="slop-badge slop-badge-popular slop-pricing-popular-tag">✨ Most popular</span>' if popular else "")
                + f'<div><span class="slop-badge slop-badge-{kinds[i % len(kinds)]}">{_esc(tier["name"])}</span>'
                + f'<div class="slop-price">{_esc(tier["price"])}<span>{_esc(tier.get("period", ""))}</span></div>'
                + f'<p class="slop-muted" style="margin:0">{_esc(tier.get("blurb", ""))}</p>'
                + f'<ul class="slop-feature-list">{feats}</ul></div></div></div>'
            )
            if _st.button(
                tier.get("cta", "Get Started"),
                key=f"{key}-{i}",
                type="primary" if popular else "secondary",
                width="stretch",
            ):
                clicked = tier["name"]
    return clicked


@_component
def faq(items: Sequence[dict[str, str]] | None = None) -> None:
    """Frequently asked questions, answered with total confidence."""
    for i, it in enumerate(items or T.data("content")["faq"]):
        with _st.expander(f"{T.pick(T.data('emoji')['fallback'], it['q'], i)} {it['q']}"):
            _st.markdown(it["a"])


@_component
def cta_banner(
    title: str = "Ready to 10x your workflow?",
    subtitle: str = "Join 14,000+ teams already shipping at unprecedented velocity. No credit card required.*",
    cta: str = "🚀 Get Started Free →",
    *,
    key: str = "slop-cta",
) -> bool:
    _html_out(
        '<div class="slop-card slop-card-beam slop-st-cta">'
        '<span class="slop-pill slop-pill-shimmer"><span class="slop-dot slop-dot-pink"></span><span>🔥 Limited time: 0% off forever</span></span>'
        f'<h2 class="slop-h2">{headline(title)}</h2><p class="slop-lead">{_esc(subtitle)}</p></div>'
    )
    with _st.container(horizontal=True, horizontal_alignment="center", key=f"{key}-row"):
        return _st.button(cta, type="primary", key=f"{key}-cta")


@_component
def waitlist(label: str = "Work email", *, placeholder: str = "you@startup.ai", key: str = "slop-waitlist") -> str | None:
    """An email box that always says you're #14,802. Returns the email on submit."""
    with _st.form(key, border=True):
        _html_out(
            '<h3 class="slop-h3">🚀 Get early access</h3>'
            '<p class="slop-muted" style="margin:0">Join 14,000+ visionaries on the waitlist. Spots are going fast (they are not).</p>'
        )
        email = _st.text_input(label, placeholder=placeholder, key=f"{key}-email")
        submitted = _st.form_submit_button("✨ Get Early Access →", type="primary")
    if submitted:
        msg = T.pick(T.data("copy")["waitlist"], email or "anon")
        _st.toast(msg, icon="🎉")
        _st.success(msg, icon="🎉")
        return email
    return None


@_component
def cookie_banner(text: str = "🍪 We use cookies to improve your vibes. By continuing, you agree to be delighted.", accept: str = "Accept vibes") -> None:
    uid = _uid("cookie", text)
    _html_out(
        f'<input type="checkbox" class="slop-cookie-toggle" id="{uid}">'
        f'<div class="slop-cookie"><span>{_esc(text)}</span><label for="{uid}" class="slop-btn slop-btn-primary slop-btn-sm">{_esc(accept)}</label></div>'
    )


@_component
def chatbot() -> None:
    """Summon Slopi, a floating AI assistant who will never, ever help. (Automatic at unhinged.)"""
    E._event_dg().html('<div data-slop-chatbot hidden></div>')


@_component
def confetti() -> None:
    """Emoji confetti. ✨🚀💎🤖"""
    E._event_dg().html(
        f'<div data-slop-confetti="{uuid.uuid4().hex}" hidden></div><script>{E.asset("confetti.js")}\nwindow.__slopConfetti();</script>',
        unsafe_allow_javascript=True,
    )


def score() -> int:
    rs = E.run_state()
    total = sum(v for k, v in rs.counters.items() if k != "components") if rs else 0
    return min(100, 41 + total * 3) if E.active() else 0


@_component
def slop_meter() -> None:
    """How much slop has this run produced so far? (Put it near the bottom for a bigger number.)"""
    rs = E.run_state()
    counters = dict(rs.counters) if rs else {}
    counters.pop("components", None)
    top = sorted(counters.items(), key=lambda kv: -kv[1])[:4]
    rows = "".join(f"<li>{v} {_esc(k.replace('_', ' '))}</li>" for k, v in top) or "<li>0 gradients (concerning)</li>"
    s = score()
    _html_out(
        '<div class="slop-card slop-stat-card slop-border-l-pink">'
        f'<div class="slop-stat-value" data-slop-count="{s}/100">{s}/100</div>'
        '<div class="slop-stat-label">✨ Slop score</div>'
        f'<span class="slop-stat-delta">▲ {"Peak slop" if s >= 90 else "Room to grow"}</span>'
        f'<ul class="slop-feature-list" style="margin:1rem 0 0;align-items:flex-start;font-size:0.8rem">{rows}</ul>'
        "</div>"
    )


def _sync_enabled(key: str) -> None:
    E.settings().enabled = bool(_st.session_state[key])


def _sync_level(key: str) -> None:
    value = _st.session_state[key]
    if value:
        E.settings().level = E.normalize_level(value)


@_component
def toggle(label: str = "✨ Slop mode", *, key: str = "slop-toggle") -> bool:
    """A live before/after switch. Flip it off to see what a human would have made."""
    s = E.settings()
    _st.session_state[key] = s.enabled
    return _st.toggle(label, key=key, on_change=_sync_enabled, args=(key,))


@_component
def level_picker(label: str = "Slop level", *, key: str = "slop-level") -> str:
    """Pick a slop level live: tasteful, vibecoded, unhinged, agi."""
    s = E.settings()
    _st.session_state[key] = s.level
    _st.segmented_control(label, E.LEVELS, key=key, on_change=_sync_level, args=(key,))
    return s.level
