"""Community Cloud entrypoint: the showcase app, installed from PyPI (see requirements.txt)."""

from importlib import resources

import slopstreamlit  # noqa: F401  (patches Streamlit and applies the slop theme)

exec(resources.files("slopstreamlit").joinpath("hello", "app.py").read_text(encoding="utf-8"))
