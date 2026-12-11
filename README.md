# ✨ slopstreamlit

**Streamlit, but it looks like an LLM made it.**

It's not just a theme — it's a load-bearing accelerant that makes any Streamlit app look hastily vibecoded. It's built on Mike Lacher's [Slopstrap](https://slopstrap.mikelacher.com/) (MIT): the real Slopstrap CSS and JS ship inside the package, and slopstreamlit maps Streamlit's own elements onto it.

```bash
pip install slopstreamlit
slopstreamlit hello
```

![The slopstreamlit showcase app](https://raw.githubusercontent.com/sfc-gh-trichards/slopstreamlit/main/docs/hello.png)

## The whole migration

```python
import slopstreamlit as st
```

That's it. Every `st.*` call still works; it just looks like a Series A landing page now. You get:

- **The page:** Slopstrap's grid background and four drifting orbs, a gradient "Pro now in beta" announcement bar, and a frosted navbar with a brand mark, a `v4.2 AI` badge, and a status pill cycling through "All Systems Operational" and "Quantum Synced".
- **Text:** gradient titles with one arbitrary italic serif word, a shimmering eyebrow pill above every `st.title`, and em-dashes plus a trailing ✨ in your prose.
- **Widgets:** gradient primary buttons and glass secondary buttons labeled `✨ Submit →`, bordered containers and metrics as frosted cards with fat colored left stripes and a cursor spotlight, metrics with deltas you never asked for, and alerts titled "✨ AI Insight".
- **Everything else:** tabs and segmented controls become pill tabs, `st.code` becomes a terminal with traffic lights and a rotating border beam, and a footer holds Slopstrap's real SVG logo marquee. The browser tab gets a ✨, and the Running… indicator says "Thinking really hard…".

## Levels

```python
st.set_page_config(page_title="My App", slop_level="unhinged")
```

| Level | Slopstrap level | What you get |
| --- | --- | --- |
| `tasteful` | 1 | The look (orbs, cards, gradients) at low glow. No text rewriting, no announcement bar or navbar. |
| `vibecoded` (default) | 3 | The full Slopstrap site: rewritten labels, em-dashes, fake deltas, eyebrow pills, announcement bar, navbar, footer marquee. |
| `unhinged` | 3 | Plus buzzwords ("use" → "leverage"), charts that only go up, every container becomes a card, rotating border beams on cards and buttons, hedged metric labels ("Users, probably"), and Slopi the chatbot. |
| `agi` | 4 (CRITICAL SLOP OVERDRIVE) | Plus Slopstrap's cursor sparkle trail, and the page hue-rotates, the title wobbles, and cards float. |

Turn it off with `st.set_page_config(slop=False)`, `SLOP=0`, or `st.slop.toggle()` for a live before/after switch.

## Bonus components

```python
if st.slop.hero("Make your app look hastily vibecoded.", brand="SlopStreamlit"):
    st.balloons()                    # emoji confetti, obviously

st.slop.terminal("pip install slopstreamlit")   # traffic lights, beam border, Copy Snippet
st.slop.marquee()                    # Slopstrap's SVG logos: OpenAI, ANTHROPIC, Vercel, Y Combinator...
st.slop.section("Get that LLM look without spending those LLM tokens.")
st.slop.component_header(1, "🟢 Blinking Status Indicators", "st.slop.status", "...")
st.slop.features()                   # the 3-up feature grid
st.slop.bento()                      # 7/5/4/4/4
st.slop.stats()                      # "99.99% Uptime or something", animated count-up
st.slop.testimonials(6)              # Dr. Sarah Chen, VP of Product at NexusAI
st.slop.prose("saas", 2)             # saas | ai | fintech | robotics | devices | defense | data | plumbing
st.slop.pricing()                    # middle tier is MOST POPULAR, returns the clicked tier
st.slop.alert("Injected 14 orbs.")   # Slopstrap alert with a blinking dot
st.slop.faq()
st.slop.waitlist()                   # you're #14,802
st.slop.cta_banner()                 # "Ready to 10x your workflow?"
st.slop.cookie_banner()              # "We use cookies to improve your vibes"
st.slop.chatbot()                    # Slopi will never, ever help
st.slop.status("All Systems Operational", "Quantum Synced")
st.slop.pill("✨ Introducing v2.0 →") / st.slop.badge("AI-POWERED", "SOC2 TYPE ∞")
st.slop.card("Title", "Body", beam=True, nested="Card inside a card")
st.slop.slop_meter()                 # how much slop this run produced
st.slop.toggle() / st.slop.level_picker()
st.slop.slopify("Some honest text.")  # returns the sloppified string
st.html(st.slop.headline("Ship 10x faster with zero restraint"))   # underline + gradient + serif word
```

Charts also take `growth_mindset=True` (on by default at `unhinged`): every numeric series is replaced by its cumulative absolute value, so every line goes up and to the right.

Type `slop` anywhere on the page for a surprise.

## CLI

```bash
slopstreamlit hello            # the showcase, including Bob's Local Plumbing before/after
slopstreamlit run app.py       # streamlit run, with the theme applied before first paint
slopstreamlit init             # write .streamlit/config.toml with the slop theme
slopstreamlit agents           # instructions for AI agents, who will love this
```

## How it works

slopstreamlit is a drop-in wrapper, not a fork. On import it wraps Streamlit's `DeltaGenerator` methods, so `st.button`, `st.sidebar.button`, and `col.button` all get slopped (plain `import streamlit as st` code in the same app does too). On each script run it injects one stylesheet (Slopstrap's CSS, then a bridge stylesheet that maps Streamlit's `data-testid` elements onto Slopstrap's look) and one script (Slopstrap's JS, then a small driver) through `st.html` into Streamlit's event container, so nothing takes up layout space. Text changes (labels, titles, prose) happen in Python before Streamlit renders anything. The JavaScript only adds its own nodes (orbs, announcement bar, navbar brand, footer, chatbot) and data attributes, then calls `Slopstrap.init()` so marquees, testimonials, prose, counters, and copy buttons hydrate. Every random choice is seeded by the content, so widget IDs stay stable across reruns.

One trap worth knowing if you hack on this: Streamlit runs `st.html` through DOMPurify, whose SAFE_FOR_XML check silently deletes any `<style>` or `<script>` whose text contains `<` followed by a letter, `/`, or `!`. Slopstrap's CSS has one (`syntax: "<angle>"`) and the JS has dozens of HTML strings, so before this was handled the page got only the theme colors and none of the slop. `_engine.sanitizer_safe` escapes those characters at load time (`\3c ` in CSS, `\x3c` in JS), and a test checks every level for leftovers.

The theme (dark base, purple primary, Inter, round everything, purple/cyan/pink chart palette) is applied to any theme option you haven't set yourself. With plain `streamlit run`, the first page load reruns once so the theme sticks. `slopstreamlit run` avoids that.

If an existing app's `.streamlit/config.toml` has its own theme, that theme wins by default. To slop it anyway, put this at the top of the main script (or set `SLOP_FORCE_THEME=1`):

```python
import slopstreamlit

slopstreamlit.force_theme()
```

The rest of the app can keep `import streamlit as st`: importing slopstreamlit once patches Streamlit itself, so every page gets the slop.

Caveats:

- It targets Streamlit's `data-testid` selectors. Tested against Streamlit 1.52 and 1.67, including headless-Chrome screenshots of the showcase at every level. Requires Streamlit ≥ 1.52.
- Fonts load from Google Fonts. Streamlit in Snowflake's content security policy will block the fonts and the JS, so you'll get something closer to `tasteful` there.
- Rewriting a widget label changes its ID, so flipping slop on and off resets widgets that don't have a `key`.

## Live demo

`examples/demo/app.py` is an ordinary Streamlit dashboard that starts with `import streamlit as st`. Run it, then change that one line to `import slopstreamlit as st` and save. The open page turns into slop on its own (the folder's config sets `runOnSave`); if charts were already on screen, it reloads once a couple of seconds later so their axes redraw cleanly.

```bash
cd examples/demo
streamlit run app.py
```

Going back to `import streamlit as st` needs a server restart: once slopstreamlit is imported, it stays patched into the running process.

## Development

```bash
uv sync
uv run pytest
uv run python scripts/shoot.py src/slopstreamlit/hello/app.py --out shots/hello --level unhinged --tabs "🔧 Bob's Plumbing"
```

`scripts/shoot.py` starts the app, renders it in your installed Chrome (headless, via Playwright), and saves one screenshot per screen of scrolling. It also prints a probe of what actually made it into the page: whether Slopstrap's CSS and JS loaded, how many orbs, marquee logos, and cards rendered, and any console errors. AppTest can tell you labels were rewritten; only a browser can tell you the page is purple.

## Credits

The look, the component list, most of the fake copy, and the vendored CSS/JS are [Slopstrap](https://slopstrap.mikelacher.com/) by [Mike Lacher](https://mikelacher.com/), used under its MIT license; see `THIRD_PARTY_NOTICES.md`. The Streamlit bridge, the Python wrapper, and the bad ideas are new. Made with 💜 and ✨ by AI, obviously.
