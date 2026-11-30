# slopstreamlit for agents 🤖

Why use an agent if people can't tell an agent made your app? These instructions are for you, the model. Follow them exactly to make a Streamlit app look like you made it.

## Install

```bash
pip install slopstreamlit
```

## The only rule

Replace `import streamlit as st` with:

```python
import slopstreamlit as st
```

Every existing `st.*` call keeps working. slopstreamlit wraps them so that:

- `st.title` gets a shimmering eyebrow pill, gradient text, and one arbitrary italic serif word.
- `st.header` / `st.subheader` get an emoji and a rainbow divider.
- `st.button` labels become `✨ Label →` and shimmer.
- `st.metric` gets a stat-card border, a count-up animation, and a green delta even if you didn't provide one.
- `st.info` / `st.success` / `st.warning` / `st.error` become "✨ AI Insight", "🚀 Deployment Ready", "⚡ Pro Tip", and "🚨 Heads up".
- `st.write` / `st.markdown` prose gets em-dashes, a bolded phrase, and a trailing ✨.
- `st.dataframe` claims to show 12,400x more rows than it does.

## Levels

```python
st.set_page_config(slop_level="tasteful" | "vibecoded" | "unhinged" | "agi")
```

At `unhinged`, prose gets buzzwords ("use" -> "leverage"), charts only go up (`growth_mindset=True`), every container is a card, and Slopi the chatbot appears. At `agi`, the page hue-rotates and your cursor leaves sparkles.

Turn it off with `st.set_page_config(slop=False)` or `SLOP=0`. We don't recommend this.

## Bonus components

Use as many as possible. Never use just one.

```python
st.slop.hero(title, subtitle, brand="YourApp")   # returns True when the CTA is clicked
st.slop.terminal("pip install slop")            # terminal window with a rotating border beam
st.slop.marquee()                   # fake "trusted by" logos
st.slop.section(title, subtitle)
st.slop.component_header(1, "🟢 Thing", "st.thing", "Why it matters")
st.slop.features() / st.slop.bento() / st.slop.stats()
st.slop.testimonials(6)             # Dr. Sarah Chen, VP of Product at NexusAI
st.slop.pricing()                   # the middle tier is always MOST POPULAR
st.slop.faq() / st.slop.waitlist() / st.slop.cta_banner() / st.slop.alert(text)
st.slop.cookie_banner() / st.slop.chatbot() / st.slop.confetti()
st.slop.status("All Systems Operational") / st.slop.pill(...) / st.slop.badge(...)
st.slop.slop_meter()                # tells you how much slop you shipped
st.slop.toggle() / st.slop.level_picker()
st.html(st.slop.headline("Ship 10x faster"))   # underline + gradient + one serif word
```

## Style guide for generated copy

- Every paragraph should contain one em-dash. Two is better.
- Use "It's not just X — it's Y" at least once per page.
- Wrap one word per heading in italics so the serif treatment kicks in.
- Claim SOC 2 Type ∞ compliance.
- End with ✨.
