#!/usr/bin/env python3
"""Render the README captures of the School Canteen card (light and dark twins, PNG stills and the steam GIF).

The card file is loaded in a bare page with a mock `hass` (neutral, made-up data) and the Home Assistant theme
variables, then captured with Playwright. Animations are frozen for the stills and stepped frame by frame for the
GIF, so a render is byte-identical from one run to the next.

    python scripts/screenshots.py            # Chromium from `playwright install chromium`
    CHROME_PATH=/usr/bin/google-chrome python scripts/screenshots.py
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CARD = ROOT / "custom_components" / "school_canteen" / "frontend" / "school-canteen-card.js"
OUT = ROOT / "screenshots"

THEMES = {
    "light": {
        "page": "#f2f2f2",
        "vars": {
            "--card-background-color": "#ffffff",
            "--primary-text-color": "#212121",
            "--secondary-text-color": "#5e5e5e",
            "--secondary-background-color": "#f3f3f3",
            "--divider-color": "rgba(0, 0, 0, 0.12)",
        },
    },
    "dark": {
        "page": "#111111",
        "vars": {
            "--card-background-color": "#1c1c1c",
            "--primary-text-color": "#e1e1e1",
            "--secondary-text-color": "#9b9b9b",
            "--secondary-background-color": "#282828",
            "--divider-color": "rgba(225, 225, 225, 0.12)",
        },
    },
}

TODAY = "2027-03-11"  # a Thursday


def meal(day, starter, main, side, dairy, dessert, snack, labels=(), served=True, closed_reason=None):
    return {
        "date": day,
        "starter": starter,
        "main": main,
        "side": side,
        "dairy": dairy,
        "dessert": dessert,
        "snack": snack,
        "labels": list(labels),
        "served": served,
        "closed_reason": closed_reason,
    }


def closed(day, reason):
    return meal(day, None, None, None, None, None, None, served=False, closed_reason=reason)


WEEK = [
    meal("2027-03-08", "Beetroot salad", "Pasta bolognese", "Green beans", "Emmental", "Pear", "Bread, chocolate"),
    meal(
        "2027-03-09", "Leek soup", "Lentil balls", "Quinoa", "Yoghurt", "Apple", "Bread, jam", ["vegetarian", "organic"]
    ),
    closed("2027-03-10", "Teacher training day"),
    meal(
        "2027-03-11",
        "Carrot salad",
        "Chicken curry",
        "Rice",
        "Fruit yoghurt",
        "Seasonal fruit",
        "Bread, butter, fruit",
        ["organic", "eu_dairy"],
    ),
    meal(
        "2027-03-12",
        "Green salad",
        "Breaded fish",
        "Mashed potatoes",
        "Camembert",
        "Chocolate cake",
        "Brioche, milk",
        ["sustainable"],
    ),
]


def shifted(day: dict, days: int) -> dict:
    """The same meal a few days later (the coming week, for the weekend scene)."""
    from datetime import date, timedelta  # noqa: PLC0415

    return {**day, "date": (date.fromisoformat(day["date"]) + timedelta(days=days)).isoformat()}


NEXT_WEEK = [shifted(day, 7) for day in WEEK]
SATURDAY = {**closed("2027-03-13", None), "served": False}


def upcoming(today: dict, nxt: dict) -> list[dict]:
    """The lunches from the next one on, as the Next lunch sensor lists them."""
    days = NEXT_WEEK if today is SATURDAY else WEEK
    return [day for day in days if day["served"] and day["date"] >= nxt["date"]]


def hass_state(today: dict, nxt: dict, week: list, dark: bool) -> dict:
    """A mock `hass` with the school's two sensors on one device."""
    return {
        "language": "en",
        "locale": {"language": "en"},
        "themes": {"darkMode": dark},
        "devices": {"dev1": {"id": "dev1", "name": "Sunny Hill School"}},
        "entities": {
            "sensor.sunny_hill_today_s_lunch": {
                "entity_id": "sensor.sunny_hill_today_s_lunch",
                "platform": "school_canteen",
                "translation_key": "today",
                "device_id": "dev1",
            },
            "sensor.sunny_hill_next_lunch": {
                "entity_id": "sensor.sunny_hill_next_lunch",
                "platform": "school_canteen",
                "translation_key": "next",
                "device_id": "dev1",
            },
        },
        "states": {
            "sensor.sunny_hill_today_s_lunch": {
                "entity_id": "sensor.sunny_hill_today_s_lunch",
                "state": today["main"] or "unknown",
                "attributes": {**today, "week": week},
            },
            "sensor.sunny_hill_next_lunch": {
                "entity_id": "sensor.sunny_hill_next_lunch",
                "state": nxt["main"],
                "attributes": {
                    **nxt,
                    "upcoming": [
                        m
                        for m in (NEXT_WEEK if today is SATURDAY else WEEK)
                        if m["served"] and m["date"] >= nxt["date"]
                    ],
                },
            },
        },
    }


# name -> (card type, today, next, week, width, actions)
SCENES = {
    "card": ("school-canteen-card", WEEK[3], WEEK[4], WEEK, 440, []),
    "card-week": ("school-canteen-card", WEEK[3], WEEK[4], WEEK, 440, [".grid-toggle"]),
    "card-no-lunch": ("school-canteen-card", WEEK[2], WEEK[3], WEEK, 440, []),
    "card-weekend": ("school-canteen-card", SATURDAY, NEXT_WEEK[0], NEXT_WEEK, 440, []),
    "narrow": ("school-canteen-card", WEEK[3], WEEK[4], WEEK, 300, []),
    "mini": ("school-canteen-mini-card", WEEK[3], WEEK[4], WEEK, 440, []),
    "mini-zoom": ("school-canteen-mini-card", WEEK[3], WEEK[4], WEEK, 440, [".expand"]),
}
GIFS = {"steam": ("school-canteen-mini-card", WEEK[3], WEEK[4], WEEK, 440, [])}

FREEZE = """(t) => {
  const roots = [document];
  const walk = (node) => {
    if (!node.shadowRoot) return;
    roots.push(node.shadowRoot);
    node.shadowRoot.querySelectorAll('*').forEach(walk);
  };
  document.querySelectorAll('*').forEach(walk);
  for (const root of roots) for (const a of root.getAnimations()) { a.pause(); a.currentTime = t; }
}"""


def page_html(theme: dict, width: int) -> str:
    variables = "".join(f"{k}:{v};" for k, v in theme["vars"].items())
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;background:{theme["page"]};font-family:Roboto,sans-serif}}
#frame{{display:inline-block;padding:16px;background:{theme["page"]};{variables}}}
#frame>*{{display:block;width:{width}px}}
</style></head><body><div id="frame"></div><script>{CARD.read_text(encoding="utf-8")}</script></body></html>"""


def mount(page: Page, kind: str, today: dict, nxt: dict, week: list, width: int, dark: bool) -> None:
    theme = THEMES["dark" if dark else "light"]
    page.set_content(page_html(theme, width))
    page.evaluate(
        """([kind, hass]) => {
          const card = document.createElement(kind);
          card.setConfig({ entity: 'sensor.sunny_hill_today_s_lunch' });
          document.getElementById('frame').appendChild(card);
          card.hass = hass;
        }""",
        [kind, hass_state(today, nxt, week, dark)],
    )
    page.wait_for_timeout(50)


def act(page: Page, selectors: list[str]) -> None:
    for selector in selectors:
        page.locator(f"#frame > * >> {selector}").click()
        page.wait_for_timeout(50)


def stills(page: Page) -> list[str]:
    written = []
    for name, (kind, today, nxt, week, width, actions) in SCENES.items():
        for dark in (False, True):
            mount(page, kind, today, nxt, week, width, dark)
            act(page, actions)
            page.evaluate(FREEZE, 0)
            file = OUT / f"{name}{'-dark' if dark else ''}.png"
            page.locator("#frame").screenshot(path=str(file), animations="disabled")
            written.append(file.name)
    return written


def gifs(page: Page) -> list[str]:
    written = []
    frames, period = 24, 2400  # one loop of the steam animation, in ms
    for name, (kind, today, nxt, week, width, actions) in GIFS.items():
        for dark in (False, True):
            mount(page, kind, today, nxt, week, width, dark)
            act(page, actions)
            with tempfile.TemporaryDirectory() as tmp:
                for i in range(frames):
                    page.evaluate(FREEZE, i * period / frames)
                    page.locator("#frame").screenshot(path=f"{tmp}/f{i:03d}.png")
                file = OUT / f"{name}{'-dark' if dark else ''}.gif"
                fps = frames * 1000 / period
                palette = f"{tmp}/palette.png"
                subprocess.run(
                    [
                        "ffmpeg",
                        "-loglevel",
                        "error",
                        "-y",
                        "-framerate",
                        str(fps),
                        "-i",
                        f"{tmp}/f%03d.png",
                        "-vf",
                        "palettegen=stats_mode=diff",
                        palette,
                    ],
                    check=True,
                )
                subprocess.run(
                    [
                        "ffmpeg",
                        "-loglevel",
                        "error",
                        "-y",
                        "-framerate",
                        str(fps),
                        "-i",
                        f"{tmp}/f%03d.png",
                        "-i",
                        palette,
                        "-lavfi",
                        "paletteuse=dither=none",
                        "-loop",
                        "0",
                        "-fflags",
                        "+bitexact",
                        str(file),
                    ],
                    check=True,
                )
            written.append(file.name)
    return written


def main() -> int:
    if not shutil.which("ffmpeg"):
        print("ffmpeg is required for the GIF captures", file=sys.stderr)
        return 1
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROME_PATH") or None,
            args=["--disable-partial-raster", "--font-render-hinting=none", "--disable-lcd-text"],
        )
        page = browser.new_page(device_scale_factor=2, timezone_id="Europe/Paris", locale="en-US")
        written = stills(page) + gifs(page)
        browser.close()
    expected = set(written)
    for stale in OUT.iterdir():
        if stale.name not in expected:
            stale.unlink()
    print(json.dumps(sorted(written)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
