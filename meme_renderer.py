from __future__ import annotations

from typing import Tuple

from PIL import Image, ImageDraw, ImageFont


def load_font(size: int) -> ImageFont.FreeTypeFont:
    # Prefer Impact for meme-style typography.
    candidates = [
        "Impact.ttf",
        r"C:\\Windows\\Fonts\\impact.ttf",
        r"C:\\Windows\\Fonts\\arialbd.ttf",
        r"C:\\Windows\\Fonts\\ARIALBD.TTF",
        r"C:\\Windows\\Fonts\\seguisb.ttf",
        r"C:\\Windows\\Fonts\\segoeuib.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def draw_text_band(
    draw: ImageDraw.ImageDraw,
    *,
    text: str,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
) -> None:
    # High-contrast band to ensure readability.
    draw.rectangle([(x0, y0), (x1, y1)], fill=(0, 0, 0))

    font = load_font(96)

    # If text is too wide, reduce font size iteratively.
    max_width = (x1 - x0) - 40
    for candidate_size in (96, 88, 80, 72, 64, 56, 48):
        font = load_font(candidate_size)
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=6)
        text_width = bbox[2] - bbox[0]
        if text_width <= max_width:
            break

    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=6)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = x0 + ((x1 - x0) - text_width) // 2
    y = y0 + ((y1 - y0) - text_height) // 2

    draw.text(
        (x, y),
        text,
        fill="white",
        font=font,
        stroke_width=6,
        stroke_fill="black",
    )


def render_two_panel_meme(
    *,
    img_top: Image.Image,
    img_bottom: Image.Image,
    width: int,
    height: int,
    top_text: str,
    bottom_text: str,
    band_height: int = 150,
) -> Image.Image:
    """Compose the final two-panel meme with top/bottom text bands."""

    canvas = Image.new("RGB", (width, height * 2), (0, 0, 0))
    canvas.paste(img_top, (0, 0))
    canvas.paste(img_bottom, (0, height))

    draw = ImageDraw.Draw(canvas)

    draw_text_band(draw, text=top_text, x0=0, y0=0, x1=width, y1=band_height)
    draw_text_band(
        draw,
        text=bottom_text,
        x0=0,
        y0=(height * 2 - band_height),
        x1=width,
        y1=(height * 2),
    )

    return canvas


def normalize_caption_text(raw: str, *, fallback: str) -> str:
    value = str(raw or fallback).strip().upper()
    return value
