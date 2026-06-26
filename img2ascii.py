#!/usr/bin/env python3
"""Image to ASCII. Tonal brightness mapping. Plain or color (ANSI / HTML)."""
import sys, argparse
from PIL import Image, ImageDraw, ImageFont

# Dark -> light. Dense glyphs read as dark areas.
RAMP = "@%#*+=-:. "

def to_ascii(path, cols=80, ramp=RAMP, invert=False, aspect=None):
    img = Image.open(path).convert("RGB")
    if aspect:
        # crop the source (centered) to match the target aspect ratio,
        # so the subject fills the frame with no dead space
        w, h = img.size
        target = aspect
        cur = w / h
        if cur > target:                      # too wide: trim sides
            new_w = int(h * target)
            left = (w - new_w) // 2
            img = img.crop((left, 0, left + new_w, h))
        else:                                 # too tall: trim top/bottom
            new_h = int(w / target)
            top = (h - new_h) // 2
            img = img.crop((0, top, w, top + new_h))
    w, h = img.size
    # chars are ~2x taller than wide, so halve the row count to keep aspect
    rows = max(1, int(cols * (h / w) * 0.5))
    img = img.resize((cols, rows))
    px = img.load()
    chars, colors = [], []
    for y in range(rows):
        crow, colrow = [], []
        for x in range(cols):
            r, g, b = px[x, y]
            lum = 0.2126*r + 0.7152*g + 0.0722*b   # perceptual brightness
            t = lum / 255
            if invert: t = 1 - t
            idx = int(t * (len(ramp) - 1))
            crow.append(ramp[idx])
            colrow.append((r, g, b))
        chars.append(crow); colors.append(colrow)
    return chars, colors

def render_plain(chars):
    return "\n".join("".join(row) for row in chars)

def render_html(chars, colors, bg="#000"):
    out = [f'<pre style="background:{bg};line-height:1;font-family:monospace;'
           f'font-size:8px;letter-spacing:0;padding:12px;border-radius:8px">']
    for crow, colrow in zip(chars, colors):
        line = "".join(
            f'<span style="color:rgb({r},{g},{b})">{c}</span>'
            for c, (r, g, b) in zip(crow, colrow))
        out.append(line)
    out.append("</pre>")
    return "\n".join(out)

def _load_mono(size):
    # try common monospace fonts; fall back to PIL's default bitmap font
    for p in ["/System/Library/Fonts/Menlo.ttc",
              "/System/Library/Fonts/Monaco.ttf",
              "/Library/Fonts/Courier New.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()

def render_png(chars, colors, out_w, out_h, color=True, bg=(13, 13, 13),
               mono=(232, 232, 232)):
    """Render ASCII to an image of EXACTLY out_w x out_h pixels."""
    rows = len(chars)
    cols = len(chars[0]) if rows else 1
    # pick a font/cell size that fits the grid into the target box
    cell_w = out_w / cols
    cell_h = out_h / rows
    font_px = max(6, int(min(cell_w / 0.6, cell_h)))  # mono glyph ~0.6 wide
    font = _load_mono(font_px)
    img = Image.new("RGB", (out_w, out_h), bg)
    d = ImageDraw.Draw(img)
    for y, (crow, colrow) in enumerate(zip(chars, colors)):
        for x, ch in enumerate(crow):
            if ch == " ":
                continue
            px = int(x * cell_w)
            py = int(y * cell_h)
            fill = colrow[x] if color else mono
            d.text((px, py), ch, font=font, fill=fill)
    return img

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--cols", type=int, default=80)
    ap.add_argument("--format", choices=["plain","html","png"], default="plain")
    ap.add_argument("--invert", action="store_true",
                    help="use for light subject on dark bg")
    ap.add_argument("--width", type=int, default=1080,
                    help="png output width in pixels")
    ap.add_argument("--height", type=int, default=675,
                    help="png output height in pixels")
    ap.add_argument("--out", default="ascii.png", help="png output filename")
    ap.add_argument("--mono", action="store_true",
                    help="png: render monochrome instead of color")
    a = ap.parse_args()
    # for png, crop the source to the output's aspect ratio so the
    # subject fills the frame (no dead space, centered like the demo)
    aspect = (a.width / a.height) if a.format == "png" else None
    chars, colors = to_ascii(a.image, cols=a.cols, invert=a.invert, aspect=aspect)
    if a.format == "html":
        print(render_html(chars, colors))
    elif a.format == "png":
        img = render_png(chars, colors, a.width, a.height, color=not a.mono)
        img.save(a.out)
        print(f"saved {a.out} at {a.width}x{a.height}")
    else:
        print(render_plain(chars))
