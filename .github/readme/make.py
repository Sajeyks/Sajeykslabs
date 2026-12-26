# /// script
# requires-python = ">=3.13"
# dependencies = ["fonttools"]
# ///
"""Draw the README images from content.toml: uv run .github/readme/make.py

Text is drawn as shapes, because GitHub doesn't load web fonts inside images.
"""

import io
import math
import re
import tomllib
import urllib.request
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INK, MUTED, LINE, ACCENT = "#18273d", "#5a6a80", "#d3e1ee", "#e8603f"
COLORS = {
    "sky": "#3aa3d4", "coral": "#ff7656", "mint": "#22a98f",
    "lilac": "#9d7be0", "butter": "#eaa62d", "indigo": "#5866d8",
}


class Font:
    def __init__(self, family):
        css = urllib.request.urlopen(f"https://fonts.googleapis.com/css2?family={family}").read().decode()
        data = urllib.request.urlopen(re.search(r"url\((.+?)\)", css)[1]).read()
        self.font = TTFont(io.BytesIO(data))
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.em = self.font["head"].unitsPerEm

    def width(self, text, size, spacing=0):
        return sum(self.glyphs[self.cmap[ord(c)]].width * size / self.em + spacing for c in text)

    def draw(self, text, x, y, size, fill, spacing=0):
        pen, k = SVGPathPen(self.glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip(".")), size / self.em
        for char in text:
            glyph = self.glyphs[self.cmap[ord(char)]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += glyph.width * k + spacing
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

    def wrap(self, text, size, limit):
        lines = [""]
        for word in text.split():
            trial = f"{lines[-1]} {word}".strip()
            if self.width(trial, size) <= limit:
                lines[-1] = trial
            else:
                lines.append(word)
        return lines


def svg(width, height, title, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img"><title>{escape(title)}</title>{body}</svg>\n'
    )


def wheel(cx, cy, radius, steps=120):
    """The site's brand mark: a colour wheel through the product colours."""
    stops = [COLORS[c] for c in ("sky", "coral", "mint", "lilac", "butter", "sky")]
    rgb = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in stops]
    out = ""
    for step in range(steps):
        at = step / steps * 5
        a, b = rgb[int(at)], rgb[int(at) + 1]
        color = "#" + "".join(f"{round(p + (q - p) * (at % 1)):02x}" for p, q in zip(a, b))
        # Each wedge overlaps the next one slightly, so no seams show.
        t0, t1 = (math.tau * n / steps - math.pi / 2 for n in (step, step + 1.4))
        points = " ".join(f"{cx + radius * math.cos(t):.1f},{cy + radius * math.sin(t):.1f}" for t in (t0, t1))
        out += f'<polygon fill="{color}" points="{cx},{cy} {points}"/>'
    return out


def banner(display):
    w, h, x, size = 1200, 440, 72, 82
    grow_x = x + display.width("operate, and ", size)
    grow_w = display.width("grow", size)
    parts = [
        f'<clipPath id="r"><rect width="{w}" height="{h}" rx="28"/></clipPath><g clip-path="url(#r)">',
        f'<rect width="{w}" height="{h}" fill="#eaf3fb"/>',
        wheel(1190, 220, 225),
        '<circle cx="1190" cy="220" r="115" fill="#eaf3fb"/>',
        display.draw("Sajeyks", x, 88, 34, ACCENT),
        display.draw("I build, deploy,", x, 186, size, INK),
        f'<rect x="{grow_x - 3:.1f}" y="{276 - 21}" width="{grow_w + 6:.1f}" height="17" rx="8.5" fill="#ff7656" opacity=".3"/>',
        display.draw("operate, and ", x, 276, size, INK),
        display.draw("grow", grow_x, 276, size, ACCENT),
        display.draw("real software products.", x, 366, size, INK),
        "</g>",
    ]
    return svg(w, h, "Sajeyks: I build, deploy, operate, and grow real software products.", "".join(parts))


def card(project, display, body):
    # The last 8px are empty: GitHub puts no space between rows of images.
    w, h, x = 400, 168, 24
    color = COLORS[project["color"]]
    parts = [
        '<defs><clipPath id="r"><rect x=".5" y=".5" width="399" height="159" rx="18"/></clipPath>',
        f'<radialGradient id="g"><stop stop-color="{color}" stop-opacity=".3"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>',
        f'<g clip-path="url(#r)"><rect width="{w}" height="160" fill="#fff"/><circle cx="385" cy="15" r="140" fill="url(#g)"/>',
        f'<rect width="{w}" height="5" fill="{color}"/></g>',
        f'<rect x=".5" y=".5" width="399" height="159" rx="18" fill="none" stroke="{LINE}"/>',
        display.draw(project["title"], x, 52, 27, INK),
    ]
    lines = body.wrap(project["tagline"], 16.5, w - 2 * x)
    if len(lines) > 2:
        raise SystemExit(f"{project['title']}: the tagline is too long for its card")
    parts += [body.draw(line, x, 82 + 23 * i, 16.5, MUTED) for i, line in enumerate(lines)]
    address = project["live_url"].split("://")[-1].strip("/")
    parts += [f'<circle cx="{x + 4}" cy="135" r="4" fill="{color}"/>', body.draw(address, x + 17, 140, 15, INK)]
    return svg(w, h, project["title"], "".join(parts))


if __name__ == "__main__":
    projects = tomllib.loads((ROOT / "content.toml").read_text())["projects"]
    display, body = Font("Gowun+Batang:wght@700"), Font("Gowun+Dodum")
    (HERE / "banner.svg").write_text(banner(display))
    for project in projects:
        (HERE / f"{project['slug']}.svg").write_text(card(project, display, body))
    print(f"Drew the banner and {len(projects)} cards")
