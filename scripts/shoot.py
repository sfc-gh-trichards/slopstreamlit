"""Render a slopstreamlit app in headless Chrome and screenshot it.

    uv run python scripts/shoot.py src/slopstreamlit/hello/app.py --out shots/hello
    uv run python scripts/shoot.py --url http://localhost:8501 --out shots/mine   # an app that's already running
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

PROBE = """
() => {
  const q = (s) => document.querySelectorAll(s).length;
  const style = [...document.querySelectorAll('style')].some(s => s.textContent.includes('slopstreamlit bridge'));
  return {
    slopstrap_css: [...document.querySelectorAll('style')].some(s => s.textContent.includes('SLOPSTRAP')),
    bridge_css: style,
    slop_host: q('#slop-host'),
    slopstrap_js: typeof window.Slopstrap === 'object',
    orbs: q('.slop-orb'),
    marquee_logos: q('.slop-marquee-logo'),
    cards: q('.slop-card') + q('[data-slop-card]'),
    exceptions: q('[data-testid="stException"]'),
    level: document.documentElement.getAttribute('data-slop-level'),
    title: document.title,
  };
}
"""


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def shoot_scrolled(page, prefix: str, limit: int = 12) -> list[str]:
    """Streamlit scrolls inside stMain, not the document, so page by page it is."""
    total = page.evaluate("() => document.querySelector('[data-testid=\"stMain\"]').scrollHeight")
    view = page.evaluate("() => document.querySelector('[data-testid=\"stMain\"]').clientHeight")
    paths = []
    y = 0
    for i in range(limit):
        page.evaluate(f"() => document.querySelector('[data-testid=\"stMain\"]').scrollTo(0, {y})")
        time.sleep(0.6)
        path = f"{prefix}-{i:02d}.png"
        page.screenshot(path=path)
        paths.append(path)
        y += int(view * 0.9)
        if y >= total:
            break
    page.evaluate("() => document.querySelector('[data-testid=\"stMain\"]').scrollTo(0, 0)")
    return paths


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("script", nargs="?")
    ap.add_argument("--url", default=None, help="shoot an app that's already running instead of starting one")
    ap.add_argument("--out", default="shots/app")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--tabs", nargs="*", default=[], help="tab labels to click and capture")
    ap.add_argument("--level", default=None)
    ap.add_argument("--wait", type=float, default=4.0)
    args = ap.parse_args()
    if not args.script and not args.url:
        ap.error("give a script or --url")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    proc = None
    if args.url:
        url = args.url
    else:
        port = free_port()
        url = f"http://localhost:{port}/"
        env = dict(os.environ)
        if args.level == "off":
            env["SLOP"] = "0"
        elif args.level:
            env["SLOP_LEVEL"] = args.level
        cmd = [
            sys.executable, "-m", "slopstreamlit.cli", "run", args.script,
            "--server.headless=true", f"--server.port={port}", "--browser.gatherUsageStats=false",
        ]
        proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
            console: list[str] = []
            page.on("console", lambda m: console.append(f"{m.type}: {m.text}"))
            page.on("pageerror", lambda e: console.append(f"pageerror: {e}"))
            deadline = time.time() + 40
            while True:
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=5000)
                    break
                except Exception:
                    if time.time() > deadline:
                        raise
                    time.sleep(0.5)
            page.wait_for_selector('[data-testid="stMain"]', timeout=30000)
            page.wait_for_selector('[data-testid="stElementContainer"]', timeout=60000)
            page.wait_for_function(
                "() => !document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=30000
            )
            time.sleep(args.wait)
            info = page.evaluate(PROBE)
            page.screenshot(path=f"{out}-top.png")
            info["pages"] = len(shoot_scrolled(page, f"{out}-p"))
            for label in args.tabs:
                page.get_by_role("tab", name=label).click(force=True)
                time.sleep(args.wait / 2)
                safe = "".join(c for c in label if c.isalnum())[:20].lower()
                info[f"tab_{safe}_pages"] = len(shoot_scrolled(page, f"{out}-tab-{safe}"))
            info["console_errors"] = [c for c in console if c.startswith(("error", "pageerror"))][:10]
            print(json.dumps(info, indent=2))
            browser.close()
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
