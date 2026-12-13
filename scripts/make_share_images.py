#!/usr/bin/env python3
"""Generate the Open Graph share images in the Obsidian Observatory style.

Two images cover the real sharing cases:
  og-default.png       — the site as a whole
  og-alternatives.png  — the "open alternative to X" section
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
W, H = 1200, 630

FONTS = OUT / "fonts"
ROMAN = FONTS / "newsreader-latin-roman.woff2"
ITALIC = FONTS / "newsreader-latin-italic.woff2"
MONO = "/System/Library/Fonts/Menlo.ttc"

BG = (8, 10, 15)
BG_CARD = (15, 20, 30)
INK = (242, 245, 250)
INK_2 = (160, 171, 190)
MUTED = (110, 122, 145)
ACCENT = (16, 232, 150)
CYAN = (56, 189, 248)
BORDER = (34, 42, 58)


def serif(size: int, weight: int = 400, italic: bool = False) -> ImageFont.FreeTypeFont:
    face = ImageFont.truetype(str(ITALIC if italic else ROMAN), size)
    try:
        face.set_variation_by_axes([weight])
    except Exception:
        pass
    return face


def mono(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(MONO, size)


def draw_runs(draw: ImageDraw.ImageDraw, x: float, y: float, runs: list[tuple[str, ImageFont.FreeTypeFont, tuple]]) -> None:
    for text, face, fill in runs:
        draw.text((x, y), text, font=face, fill=fill, anchor="ls")
        x += draw.textlength(text, font=face)


def draw_backdrop(image: Image.Image) -> None:
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Top-right soft emerald + cyan observatory halo
    cx, cy = W - 180, 110
    for r in range(420, 20, -16):
        alpha = int(26 * ((1 - r / 420) ** 2))
        od.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(16, 232, 150, alpha))

    cx2, cy2 = 220, 40
    for r in range(300, 20, -16):
        alpha = int(14 * ((1 - r / 300) ** 2))
        od.ellipse((cx2 - r, cy2 - r, cx2 + r, cy2 + r), fill=(56, 189, 248, alpha))

    # Subtle dot-matrix coordinate grid
    for gx in range(48, W - 32, 36):
        for gy in range(48, H - 32, 36):
            od.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=(255, 255, 255, 18))

    # Orbital arcs on right side
    ox, oy = W - 190, 275
    for radius, col in ((110, (16, 232, 150, 45)), (175, (56, 189, 248, 34)), (240, (255, 255, 255, 22))):
        od.ellipse((ox - radius, oy - radius, ox + radius, oy + radius), outline=col, width=1)
    for angle, radius, col in (
        (0.4, 110, (16, 232, 150, 220)),
        (2.1, 110, (45, 212, 191, 200)),
        (1.2, 175, (56, 189, 248, 220)),
        (3.7, 175, (167, 139, 250, 210)),
        (5.1, 240, (245, 158, 11, 200)),
        (2.8, 240, (251, 113, 133, 200)),
    ):
        px = ox + math.cos(angle) * radius
        py = oy + math.sin(angle) * radius
        od.ellipse((px - 5, py - 5, px + 5, py + 5), fill=col)

    base = image.convert("RGBA")
    merged = Image.alpha_composite(base, overlay)
    image.paste(merged.convert("RGB"))


def draw_aperture_x(draw: ImageDraw.ImageDraw, x: int, y: int, size: int = 38) -> None:
    r = size // 2
    cx, cy = x + r, y + r
    draw.rounded_rectangle((x, y, x + size, y + size), radius=9, fill=BG_CARD, outline=ACCENT, width=2)
    pad = 10
    draw.line((x + pad, y + pad, x + size - pad, y + size - pad), fill=INK, width=3)
    draw.line((x + size - pad, y + pad, x + pad, y + size - pad), fill=INK, width=3)
    draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=ACCENT)


def render(path: Path, eyebrow: str, headline: list[list[tuple[str, str]]], sub: str, metric: str) -> None:
    image = Image.new("RGB", (W, H), BG)
    draw_backdrop(image)
    draw = ImageDraw.Draw(image)

    # Outer architectural frame
    draw.rounded_rectangle((28, 28, W - 28, H - 28), radius=20, outline=BORDER, width=1)

    # Eyebrow pill
    pill_x, pill_y = 84, 78
    pill_text = eyebrow.upper()
    mfont = mono(18)
    tw = draw.textlength(pill_text, font=mfont)
    draw.rounded_rectangle((pill_x, pill_y, pill_x + tw + 48, pill_y + 38), radius=19, fill=BG_CARD, outline=(26, 72, 58), width=1)
    draw.ellipse((pill_x + 16, pill_y + 14, pill_x + 26, pill_y + 24), fill=ACCENT)
    draw.text((pill_x + 36, pill_y + 11), pill_text, font=mfont, fill=ACCENT)

    # Headline
    head, head_it = serif(88, 500), serif(88, 300, italic=True)
    y = 248
    for line in headline:
        draw_runs(
            draw,
            84,
            y,
            [(text, head_it if style == "open" else head, ACCENT if style == "open" else INK) for text, style in line],
        )
        y += 96

    draw.text((84, y - 22), sub, font=serif(34, 300, italic=True), fill=INK_2)

    # Telemetry bottom bar
    draw.line([(84, H - 126), (W - 84, H - 126)], fill=BORDER, width=1)
    draw_aperture_x(draw, 84, H - 100, size=38)

    brand_x, brand_it = serif(42, 650), serif(42, 300, italic=True)
    brand_mono = mono(22)
    draw_runs(
        draw,
        136,
        H - 68,
        [("x", brand_x, INK), ("open", brand_it, INK_2), (".io", brand_mono, ACCENT)],
    )

    label_font = mono(19)
    label_w = draw.textlength(metric, font=label_font)
    draw.text((W - 84 - label_w, H - 90), metric, font=label_font, fill=MUTED)

    image.save(path, "PNG", optimize=True)
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")


def main() -> None:
    entries = [e for e in json.loads((ROOT / "data/open-family.json").read_text(encoding="utf-8"))["entries"] if not e.get("hidden")]
    alts = json.loads((ROOT / "data/alternatives.json").read_text(encoding="utf-8"))["items"]
    total_alts = sum(len(i["alternatives"]) for i in alts)
    render(
        OUT / "og-default.png",
        "OPEN ECOSYSTEM OBSERVATORY",
        [[("Everything ", "roman"), ("Open", "open"), (",", "roman")], [("mapped in one atlas.", "roman")]],
        f"{len(entries)} curated open projects · {total_alts} alternatives · verified every 3d",
        "XOPEN.IO // ATLAS",
    )
    render(
        OUT / "og-alternatives.png",
        "OPEN ALTERNATIVES MATRIX",
        [[("Replace the tool", "roman")], [("you ", "roman"), ("pay", "open"), (" for.", "roman")]],
        f"{len(alts)} proprietary tools · {total_alts} open-source replacements",
        "XOPEN.IO // ALTERNATIVES",
    )


if __name__ == "__main__":
    main()
