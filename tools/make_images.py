"""Generate the 1200x630 Open Graph images and the favicon PNG set with Pillow."""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "website" / "assets"
LOGO = ASSETS / "logo.png"

INK = "#08424C"
TEAL = "#36776D"
TEAL_SOFT = "#DAEEEB"
CORAL = "#C73636"
CREAM = "#FBFAEA"
WHITE = "#FFFFFF"

W, H = 1200, 630


def _font_dirs():
    dirs = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
            Path("/usr/share/fonts/truetype/dejavu"), Path("/Library/Fonts")]
    return [d for d in dirs if d.is_dir()]


def _font(bold, size):
    names = ["segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"] if bold else \
            ["segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf"]
    for d in _font_dirs():
        for n in names:
            if (d / n).is_file():
                return ImageFont.truetype(str(d / n), size)
    raise SystemExit("No TrueType font found for OG images (need Segoe UI or DejaVu Sans).")


def _target(draw, cx, cy, r, fg, bg):
    for k, col in ((1.0, fg), (0.6997, bg), (0.4675, fg), (0.2013, bg)):
        rr = r * k
        draw.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col)


def _wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def og_image(title, kicker, out):
    """Render one branded 1200x630 PNG with the page title."""
    s = 2
    img = Image.new("RGB", (W * s, H * s), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W * s, 14 * s), fill=INK)
    d.rectangle((0, 14 * s, 260 * s, 22 * s), fill=CORAL)
    _target(d, (W - 60) * s, (H - 40) * s, 230 * s, TEAL_SOFT, CREAM)

    logo = Image.open(LOGO).convert("RGBA")
    lw = 330 * s
    logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    img.paste(logo, (72 * s, 64 * s), logo)

    kf = _font(True, 30 * s)
    d.text((72 * s, 150 * s), kicker.upper(), font=kf, fill=TEAL)

    maxw = 860 * s
    for size in (66, 60, 54, 48, 44):
        tf = _font(True, size * s)
        lines = _wrap(d, title, tf, maxw)
        if len(lines) <= 4:
            break
    y = 205 * s
    step = round(size * 1.2) * s
    for line in lines:
        d.text((72 * s, y), line, font=tf, fill=INK)
        y += step

    ff = _font(False, 28 * s)
    d.text((72 * s, (H - 70) * s), "website.ontargetnotes.com", font=ff, fill=TEAL)
    img = img.resize((W, H), Image.LANCZOS).quantize(colors=64)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)


def icon(size, out, pad=0.0):
    """Render the target mark on white at the given square size."""
    s = 4
    img = Image.new("RGB", (size * s, size * s), WHITE)
    d = ImageDraw.Draw(img)
    c = size * s / 2
    _target(d, c, c, c * (1 - pad), INK, WHITE)
    img.resize((size, size), Image.LANCZOS).quantize(colors=32).save(out, "PNG", optimize=True)


def make_icons():
    icon(180, ASSETS / "apple-touch-icon.png", pad=0.12)
    icon(192, ASSETS / "icon-192.png", pad=0.1)
    icon(512, ASSETS / "icon-512.png", pad=0.1)


if __name__ == "__main__":
    make_icons()
    print("icons written")
