import re

import pytest
from streamlit.testing.v1 import AppTest

PRELUDE = "import pandas as pd\nimport slopstreamlit as st\n"


def run(body: str, level: str | None = None) -> AppTest:
    cfg = f"st.set_page_config(slop_level={level!r})\n" if level else ""
    at = AppTest.from_string(PRELUDE + cfg + body, default_timeout=30).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def html_bodies(at: AppTest) -> list[str]:
    return [h.proto.body for h in at.get("html")]


def content_bodies(at: AppTest) -> list[str]:
    """st.html output from the app itself, without the injected stylesheet and script."""
    return [b for b in html_bodies(at) if not b.startswith("<style>") and 'id="slop-host"' not in b]


def injected(at: AppTest) -> tuple[int, int]:
    bodies = html_bodies(at)
    return sum(b.startswith("<style>") for b in bodies), sum('id="slop-host"' in b for b in bodies)


def _apptest_handles_single_select() -> bool:
    import streamlit as plain

    script = "import streamlit as st\nst.segmented_control('x', ['alpha', 'beta'], key='k')\nst.button('b')\n"
    at = AppTest.from_string(script).run()
    try:
        at.button_group[0].set_value("beta").run()
        at.button[0].click().run()
    except ValueError:
        return False
    return True


needs_single_select = pytest.mark.skipif(
    not _apptest_handles_single_select(),
    reason="this Streamlit version's AppTest can't round-trip a single-select segmented_control",
)


def set_level(at: AppTest, level: str) -> AppTest:
    try:
        return at.button_group[0].set_value(level).run()
    except ValueError:
        return at.button_group[0].set_value([level]).run()


def test_injects_css_and_js_once_per_run():
    at = run("st.button('a')\nst.button('b')\nst.title('Hello world app')")
    assert injected(at) == (1, 1)
    at.run()
    assert injected(at) == (1, 1)


def test_tasteful_styles_but_does_not_rewrite():
    at = run("st.button('Submit')\nst.title('Build the future of work')", level="tasteful")
    assert injected(at) == (1, 1)
    assert at.button[0].label == "Submit"
    assert at.title[0].value == "Build the future of work"


def test_slop_false_is_plain_streamlit():
    at = AppTest.from_string(PRELUDE + "st.set_page_config(slop=False)\nst.button('Submit')\nst.metric('Users', 5)").run()
    assert injected(at) == (0, 0)
    assert at.button[0].label == "Submit"
    assert at.metric[0].delta in ("", None)


def test_buttons_everywhere_get_slopped():
    at = run(
        "c1, c2 = st.columns(2)\n"
        "c1.button('Left')\n"
        "with c2:\n    st.button('Right')\n"
        "st.sidebar.button('Side')\n"
        "with st.form('f'):\n    st.form_submit_button('Send it')\n"
    )
    labels = [b.label for b in at.button] + [b.label for b in at.sidebar.button]
    assert "✨ Left →" in labels and "✨ Right →" in labels and "✨ Side →" in labels
    assert any(l == "✨ Send it →" for l in labels)


def test_button_clicks_still_work():
    at = run("if st.button('Go'):\n    st.write('clicked!')")
    at.button[0].click().run()
    assert any("clicked" in m.value for m in at.markdown)


def test_title_gets_pill_and_serif_word():
    at = run("st.title('Build the future of work')")
    assert at.title[0].value.count("*") == 2
    assert any('class="slop-pill' in b for b in content_bodies(at))


def test_sidebar_title_has_no_pill():
    at = run("st.sidebar.title('Settings for this app')")
    assert not any('class="slop-pill' in b for b in content_bodies(at))


def test_metric_gets_fake_delta_but_keeps_real_one():
    at = run("st.metric('Users', 100)\nst.metric('Churn', '3%', delta='-1%')")
    assert at.metric[0].delta
    assert at.metric[1].delta == "-1%"


def _alert_title(alert) -> str:
    proto = alert.proto
    if "title" in type(proto).DESCRIPTOR.fields_by_name:
        return proto.title
    return proto.body.split(":**", 1)[0].lstrip("*")


def test_alerts_get_titles_and_icons():
    at = run("st.info('a')\nst.success('b')\nst.warning('c')\nst.error('d')")
    assert at.info[0].icon == "✨" and _alert_title(at.info[0]) == "AI Insight"
    assert _alert_title(at.success[0]) == "Deployment Ready"
    assert _alert_title(at.warning[0]) == "Pro Tip"
    assert _alert_title(at.error[0]) == "Heads up"


def test_user_alert_icon_wins():
    at = run("st.info('a', icon='🦆')")
    assert at.info[0].icon == "🦆"


def test_write_prose_is_sloppified_once():
    at = run("st.write('This dashboard shows revenue by region; it updates every morning at nine.')")
    value = at.markdown[0].value
    assert value.count("✨") == 1
    assert "—" in value


def test_unhinged_containers_become_cards_unless_told_not_to():
    at = run(
        "with st.container():\n    st.write('inside a card now')\n"
        "with st.container(border=False):\n    st.write('respecting your wishes')\n",
        level="unhinged",
    )
    borders = [c.proto.flex_container.border for c in at.main.children.values() if type(c).__name__ == "Block"]
    assert borders == [True, False]


def test_vibecoded_containers_keep_their_border_setting():
    at = run("with st.container():\n    st.write('plain')\n")
    borders = [c.proto.flex_container.border for c in at.main.children.values() if type(c).__name__ == "Block"]
    assert borders == [False]


def test_growth_mindset_cumsums_numeric_columns():
    from slopstreamlit._patch import _growth
    import pandas as pd

    out = _growth(pd.DataFrame({"x": [3, 1, 2], "y": [1, -2, 3]}), "x")
    assert out["y"].tolist() == [2, 5, 6]
    assert out["x"].tolist() == [1, 2, 3]


@needs_single_select
def test_toggle_and_level_picker_change_the_session():
    at = run("st.slop.toggle()\nst.slop.level_picker()\nst.button('Submit')")
    assert at.button[0].label == "✨ Submit →"
    set_level(at, "unhinged")
    assert at.button[0].label == "✨ Submit with AI →"
    at.toggle[0].set_value(False).run()
    assert at.button[0].label == "Submit"
    assert injected(at) == (0, 0)
    at.toggle[0].set_value(True).run()
    assert at.button[0].label == "✨ Submit with AI →"


@needs_single_select
def test_page_config_level_does_not_fight_live_picker():
    at = run("st.slop.level_picker()\nst.button('Submit')", level="vibecoded")
    set_level(at, "unhinged")
    assert at.button[0].label == "✨ Submit with AI →"


@needs_single_select
@pytest.mark.parametrize("level", ["tasteful", "vibecoded", "unhinged", "agi"])
def test_hello_app_runs_at_every_level(level):
    import importlib.resources as r

    path = str(r.files("slopstreamlit").joinpath("hello", "app.py"))
    at = AppTest.from_file(path, default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    set_level(at, level)
    assert not at.exception, [e.value for e in at.exception]
    assert at.button_group[0].value == level
    at.button(key="slop-hero-cta").click().run()
    assert not at.exception, [e.value for e in at.exception]


def test_components_render_without_errors():
    at = run(
        "st.slop.hero()\nst.slop.marquee()\nst.slop.section('Hello there friends', 'sub')\n"
        "st.slop.features()\nst.slop.bento()\nst.slop.stats()\nst.slop.testimonials(6)\n"
        "st.slop.pricing()\nst.slop.faq()\nst.slop.waitlist()\nst.slop.cta_banner()\n"
        "st.slop.cookie_banner()\nst.slop.chatbot()\nst.slop.confetti()\nst.slop.status('ok')\n"
        "st.slop.pill()\nst.slop.badge('A', 'B')\nst.slop.card('T', 'b', nested='n')\nst.slop.prose('ai', 3)\n"
        "st.slop.slop_meter()\n"
    )
    bodies = html_bodies(at)
    assert any('data-slop-testimonials="6"' in b for b in bodies)
    assert any("data-slop-marquee" in b for b in bodies)
    assert any("Most popular" in b for b in bodies)
    assert any("Slop score" in b for b in bodies)


def test_waitlist_always_says_14802():
    at = run("st.slop.waitlist()")
    at.text_input[0].input("ceo@startup.ai")
    at.button[0].click().run()
    assert "14,802" in at.success[0].value


def test_html_in_components_is_escaped():
    at = run("st.slop.card('<script>alert(1)</script>', 'x')")
    assert not any("<script>alert" in b for b in html_bodies(at))


SANITIZER_TRIGGER = re.compile(r"<[/\w!]")


def _style_and_script(at: AppTest) -> tuple[str, str]:
    bodies = html_bodies(at)
    css = next(b for b in bodies if b.startswith("<style>"))[len("<style>") : -len("</style>")]
    js = next(b for b in bodies if 'id="slop-host"' in b)
    js = js[js.index("<script>") + len("<script>") : js.rindex("</script>")]
    return css, js


@pytest.mark.parametrize("level", ["tasteful", "vibecoded", "unhinged", "agi"])
def test_injected_css_and_js_survive_streamlits_html_sanitizer(level):
    """DOMPurify drops any <style>/<script> whose text has '<' + letter, '/', or '!'."""
    at = run("st.button('a')", level=level)
    css, js = _style_and_script(at)
    assert not SANITIZER_TRIGGER.search(css), SANITIZER_TRIGGER.findall(css)[:5]
    assert not SANITIZER_TRIGGER.search(js), SANITIZER_TRIGGER.findall(js)[:5]
    assert "SLOPSTRAP" in css and "slopstreamlit bridge" in css
    assert "Slopstrap" in js


def test_injected_js_is_valid_javascript(tmp_path):
    import shutil
    import subprocess

    node = shutil.which("node")
    if node is None:
        pytest.skip("node not installed")
    _, js = _style_and_script(run("st.button('a')", level="agi"))
    path = tmp_path / "slop.js"
    path.write_text(js, encoding="utf-8")
    result = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_terminal_highlighter_does_not_nest_spans():
    code = 'st.set_page_config(slop_level="unhinged")  # class import'
    at = run(f"st.slop.terminal({code!r})")
    body = next(b for b in html_bodies(at) if "slop-terminal" in b)
    assert '<span class="tok-str">&quot;unhinged&quot;</span>' in body
    assert 'class=<span' not in body
