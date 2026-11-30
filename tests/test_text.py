from slopstreamlit import _text as T


def test_button_label_adds_sparkle_and_arrow():
    assert T.button_label("Submit") == "✨ Submit →"
    assert T.button_label("🚀 Launch") == "🚀 Launch →"
    assert T.button_label("Done ✅") == "✨ Done ✅"
    assert T.button_label("Next →") == "✨ Next →"


def test_button_label_unhinged_upgrades_common_labels():
    assert T.button_label("Submit", unhinged=True) == "✨ Submit with AI →"
    assert T.button_label("Go!", unhinged=True) == "✨ Get Started Free →"


def test_serif_word_is_deterministic_and_skips_markup():
    assert T.with_serif("Build the future of work") == T.with_serif("Build the future of work")
    assert T.with_serif("Build the future of work").count("*") == 2
    assert T.with_serif("Already **bold** title") == "Already **bold** title"
    assert T.with_serif("Hi") == "Hi"


def test_emoji_detection():
    assert T.starts_with_emoji("🚀 go")
    assert T.starts_with_emoji(":material/home: Home")
    assert not T.starts_with_emoji("Home")
    assert T.ends_with_emoji("done ✨")
    assert not T.ends_with_emoji("done")


def test_prose_gets_emdash_and_sparkle():
    text = "We built this dashboard for the sales team; it shows weekly revenue and pipeline."
    out, stats = T.sloppify_prose(text)
    assert "—" in out
    assert out.rstrip().endswith("✨")
    assert stats["em_dashes"] >= 1


def test_prose_leaves_code_links_and_lists_alone():
    text = "Run `pip install x` and see [the docs](https://example.com/a-b); it is easy - really."
    out, _ = T.sloppify_prose(text, unhinged=True)
    assert "`pip install x`" in out
    assert "[the docs](https://example.com/a-b)" in out
    lst = "- one item here that is long enough\n- another item"
    assert T.sloppify_prose(lst)[0] == lst
    code = "```python\nx = 1; y = 2 - 3\n```"
    assert T.sloppify_prose(code)[0] == code


def test_unhinged_buzzwords_preserve_case():
    out, _ = T.sloppify_prose("Use this tool to help people see their data fast and easy.", unhinged=True)
    assert "everage" in out
    assert "empower" in out


def test_fmt_big():
    assert T.fmt_big(14_800_000) == "14.8M"
    assert T.fmt_big(847_000) == "847.0K"
    assert T.fmt_big(12) == "12"


def test_force_theme_beats_user_theme():
    from streamlit import config

    from slopstreamlit import _engine

    config.get_config_options()
    keys = ("theme.primaryColor", "theme.base", "theme.sidebar.backgroundColor")
    saved = {k: (config.get_option(k), config.get_where_defined(k)) for k in keys}
    try:
        config._set_option("theme.primaryColor", "#29B5E8", "config.toml")
        config._set_option("theme.base", "light", "config.toml")
        config._set_option("theme.sidebar.backgroundColor", "#11567F", "config.toml")

        _engine.apply_theme(force=False, rerun=False)
        assert config.get_option("theme.primaryColor") == "#29B5E8"

        assert _engine.apply_theme(force=True, rerun=False)
        assert config.get_option("theme.primaryColor") == _engine.THEME["theme.primaryColor"]
        assert config.get_option("theme.base") == "dark"
        assert config.get_option("theme.sidebar.backgroundColor") is None
    finally:
        for k, (value, where) in saved.items():
            config._set_option(k, value, where)
