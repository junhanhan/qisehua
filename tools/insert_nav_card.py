from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "exports"
OUT_DIR = SRC_DIR / "with-nav"

TITLE = "Mathematical Study"
TEXT_COLOR = (44, 43, 39, 235)
CARD_FILL = (248, 245, 238, 222)
HIGHLIGHT = (255, 255, 255, 46)
SHADOW = (75, 67, 56, 40)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts") / name,
        Path("C:/Windows/Fonts/BASKVILL.TTF"),
        Path("C:/Windows/Fonts/times.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def draw_nav_card(image: Image.Image) -> Image.Image:
    base = image.convert("RGBA")
    w, h = base.size

    card_w = round(w * 0.302)
    card_h = round(h * 0.085)
    x = w - card_w - round(w * 0.030)
    y = round(h * 0.039)
    radius = round(card_h * 0.16)

    card_size = (card_w, card_h)
    mask = rounded_mask(card_size, radius)

    shadow_pad = round(card_h * 0.28)
    shadow_size = (card_w + shadow_pad * 2, card_h + shadow_pad * 2)
    shadow_alpha = Image.new("L", shadow_size, 0)
    shadow_draw = ImageDraw.Draw(shadow_alpha)
    shadow_draw.rounded_rectangle(
        (
            shadow_pad,
            shadow_pad,
            shadow_pad + card_w - 1,
            shadow_pad + card_h - 1,
        ),
        radius=radius,
        fill=255,
    )
    shadow_alpha = shadow_alpha.filter(ImageFilter.GaussianBlur(round(card_h * 0.20)))
    shadow_alpha = shadow_alpha.point(lambda value: round(value * (SHADOW[3] / 255)))
    shadow = Image.new("RGBA", shadow_size, SHADOW[:3] + (0,))
    shadow.putalpha(shadow_alpha)
    shadow_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    shadow_layer.alpha_composite(
        shadow,
        (x - shadow_pad, y + round(card_h * 0.06) - shadow_pad),
    )
    base = Image.alpha_composite(base, shadow_layer)

    crop = base.crop((x, y, x + card_w, y + card_h)).filter(ImageFilter.GaussianBlur(8))
    crop.putalpha(mask)
    base.alpha_composite(crop, (x, y))

    card = Image.new("RGBA", card_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=radius, fill=CARD_FILL)
    draw.rounded_rectangle((1, 1, card_w - 2, card_h - 2), radius=radius, outline=HIGHLIGHT, width=1)

    font = load_font("BASKVILL.TTF", round(card_h * 0.36))
    text_bbox = draw.textbbox((0, 0), TITLE, font=font)
    text_h = text_bbox[3] - text_bbox[1]
    text_x = round(card_w * 0.095)
    text_y = round((card_h - text_h) / 2 - card_h * 0.02)
    draw.text((text_x, text_y), TITLE, font=font, fill=TEXT_COLOR)

    menu_x2 = card_w - round(card_w * 0.092)
    menu_x1 = menu_x2 - round(card_w * 0.050)
    menu_y = round(card_h * 0.38)
    gap = round(card_h * 0.095)
    line_w = max(1, round(card_h * 0.018))
    for i in range(3):
        yy = menu_y + i * gap
        draw.line((menu_x1, yy, menu_x2, yy), fill=(52, 51, 47, 215), width=line_w)

    base.alpha_composite(card, (x, y))
    return base.convert("RGB")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for index in range(1, 5):
        src = SRC_DIR / f"infinity-study-{index:02d}.png"
        out = OUT_DIR / f"infinity-study-{index:02d}-with-nav.png"
        with Image.open(src) as image:
            draw_nav_card(image).save(out, optimize=True)
        print(out)


if __name__ == "__main__":
    main()
