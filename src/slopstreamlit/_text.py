from __future__ import annotations

import json
import random
import re
import unicodedata
import zlib
from functools import lru_cache
from importlib import resources
from typing import Any, Sequence


@lru_cache(maxsize=None)
def data(name: str) -> Any:
    text = resources.files("slopstreamlit").joinpath("data", f"{name}.json").read_text(encoding="utf-8")
    return json.loads(text)


def seed(*parts: Any) -> int:
    return zlib.crc32("\x1f".join(str(p) for p in parts).encode("utf-8"))


def pick(options: Sequence[Any], *parts: Any) -> Any:
    return options[seed(*parts) % len(options)]


def rng(*parts: Any) -> random.Random:
    return random.Random(seed(*parts))


def starts_with_emoji(text: str) -> bool:
    text = text.lstrip()
    if not text:
        return False
    if text.startswith(":") and re.match(r":[\w/-]+:", text):
        return True
    ch = text[0]
    return ord(ch) > 0x2100 and unicodedata.category(ch) in {"So", "Sk", "Sm"}


def ends_with_emoji(text: str) -> bool:
    text = text.rstrip()
    if not text:
        return False
    ch = text[-1]
    if ch == "\ufe0f" and len(text) > 1:
        ch = text[-2]
    return ord(ch) > 0x2100 and unicodedata.category(ch) in {"So", "Sk", "Sm"}


_MARKUP = re.compile(r"[*_`\[\]<>|$~\\]|:[a-z]+\[|:material/")

_STOPWORDS = {
    "the", "and", "for", "with", "your", "from", "that", "this", "into", "about", "what",
    "when", "where", "which", "while", "have", "has", "are", "was", "were", "will", "just",
    "our", "you", "its", "their", "them", "they", "then", "than", "over", "under", "more",
    "most", "some", "very", "also", "here", "there", "each", "every", "app", "page",
}


def serif_word(text: str) -> str | None:
    """The one word in a heading that gets the arbitrary italic serif treatment."""
    if _MARKUP.search(text):
        return None
    words = re.findall(r"[A-Za-z][A-Za-z'-]{3,}", text)
    if len(words) < 2:
        return None
    candidates = [w for w in words[1:] if w.lower() not in _STOPWORDS] or words[1:]
    longest = max(len(w) for w in candidates)
    finalists = [w for w in candidates if len(w) >= longest - 1]
    return pick(finalists, text)


def with_serif(text: str) -> str:
    word = serif_word(text)
    if word is None:
        return text
    return re.sub(rf"\b{re.escape(word)}\b", f"*{word}*", text, count=1)


def heading_emoji(text: str) -> str:
    lowered = text.lower()
    for keyword, emoji in data("emoji")["keywords"].items():
        if keyword in lowered:
            return emoji
    return pick(data("emoji")["fallback"], text)


def eyebrow(text: str) -> str:
    return pick(data("copy")["eyebrows"], text)


def button_label(label: str, unhinged: bool = False) -> str:
    stripped = label.strip()
    if not stripped:
        return label
    if unhinged:
        upgrades = data("copy")["button_upgrades"]
        stripped = upgrades.get(stripped.lower().rstrip("!.→ "), stripped)
    if not starts_with_emoji(stripped):
        stripped = f"✨ {stripped}"
    if not stripped.endswith(("→", "->", "»")) and not ends_with_emoji(stripped):
        stripped = f"{stripped} →"
    return stripped


def fake_delta(label: str) -> str:
    return pick(data("copy")["fake_deltas"], label)


def hedge(label: str) -> str:
    if ends_with_emoji(label) or label.rstrip().endswith((",", "probably", "or something")):
        return label
    return f"{label}{pick(data('copy')['hedges'], label)}"


_PROTECTED = re.compile(
    r"(```.*?```|`[^`]*`|\$\$.*?\$\$|\$[^$\n]+\$|!?\[[^\]]*\]\([^)]*\)|https?://\S+|<[^>]+>|:[a-z]+\[[^\]]*\]|:material/\w+:|:\w+:)",
    re.DOTALL,
)


def _split_protected(text: str) -> list[tuple[bool, str]]:
    out: list[tuple[bool, str]] = []
    pos = 0
    for m in _PROTECTED.finditer(text):
        if m.start() > pos:
            out.append((False, text[pos : m.start()]))
        out.append((True, m.group(0)))
        pos = m.end()
    if pos < len(text):
        out.append((False, text[pos:]))
    return out


def _is_prose_block(block: str) -> bool:
    first = block.lstrip()
    if not first:
        return False
    if first.startswith(("#", ">", "|", "```", "    ", "\t", "---", "***", "<", "$$")):
        return False
    if re.match(r"^\s*([-*+]|\d+\.)\s", block):
        return False
    return len(first) >= 30


def _buzzify(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        word = m.group(0)
        swap = data("copy")["buzzwords"].get(word.lower())
        if swap is None:
            return word
        if word[0].isupper():
            swap = swap[0].upper() + swap[1:]
        return swap

    words = sorted(data("copy")["buzzwords"], key=len, reverse=True)
    pattern = re.compile(r"\b(" + "|".join(re.escape(w) for w in words) + r")\b", re.IGNORECASE)
    return pattern.sub(repl, text)


def _emdash(text: str, r: random.Random) -> tuple[str, int]:
    count = 0
    text, n = re.subn(r"\s+-{1,2}\s+", " — ", text)
    count += n
    text, n = re.subn(r";\s+", " — ", text)
    count += n
    commas = [m.start() for m in re.finditer(r", (?=[a-z])", text)]
    if commas and r.random() < 0.6:
        i = r.choice(commas)
        text = text[:i] + " —" + text[i + 1 :]
        count += 1
    return text, count


def _bold_phrase(text: str, r: random.Random) -> str:
    if "**" in text:
        return text
    words = list(re.finditer(r"\b[A-Za-z][A-Za-z'-]+\b", text))
    if len(words) < 8:
        return text
    start = r.randrange(1, len(words) - 3)
    span = r.choice((2, 3))
    a = words[start].start()
    b = words[start + span - 1].end()
    return text[:a] + "**" + text[a:b] + "**" + text[b:]


def sloppify_prose(text: str, unhinged: bool = False) -> tuple[str, dict[str, int]]:
    """Make prose sound like it was written by a very confident autocomplete."""
    stats = {"em_dashes": 0, "sparkles": 0}
    blocks = re.split(r"(\n\s*\n)", text)
    fenced = False
    out = []
    for block in blocks:
        if block.count("```") % 2 == 1:
            fenced = not fenced
            out.append(block)
            continue
        if fenced or not _is_prose_block(block):
            out.append(block)
            continue
        r = rng(block)
        pieces = []
        for protected, chunk in _split_protected(block):
            if protected:
                pieces.append(chunk)
                continue
            if unhinged:
                chunk = _buzzify(chunk)
            chunk, n = _emdash(chunk, r)
            stats["em_dashes"] += n
            pieces.append(chunk)
        new = "".join(pieces)
        if not _PROTECTED.search(new):
            new = _bold_phrase(new, r)
        if unhinged and r.random() < 0.5:
            new = f"{pick(data('copy')['openers'], block)} {new[0].lower()}{new[1:]}" if new[:1].isupper() else new
        if unhinged and r.random() < 0.5:
            new = new.rstrip() + " " + pick(data("copy")["not_just"], block)
        if not ends_with_emoji(new):
            new = new.rstrip() + " ✨" + new[len(new.rstrip()) :]
            stats["sparkles"] += 1
        out.append(new)
    return "".join(out), stats


def fmt_big(n: float) -> str:
    for unit, size in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if n >= size:
            return f"{n / size:.1f}{unit}"
    return f"{int(n)}"
