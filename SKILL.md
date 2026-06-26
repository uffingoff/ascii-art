---
name: ascii-art
description: Use when the user wants to turn an image or photo into ASCII art (text made of characters). Trigger on requests like "make this image ASCII", "convert this photo to ASCII", "ascii-fy this", "turn this into text art", or when a user uploads an image and asks for an ASCII / text version of it. Produces tonal (brightness-mapped) ASCII in either plain monochrome or color, the user picks.
---

# ASCII Art (image to text)

Convert an uploaded image into ASCII art by mapping each region's brightness to a
character: dark areas get dense glyphs, light areas get sparse ones. This skill
ships a working Python script (`img2ascii.py`) in the same folder. Use it. Do not
re-implement the conversion from scratch.

## How it works (the method, so you can adjust it)

1. Open the image and resize it down to a target character width (the `--cols`).
2. Squash the height by ~0.5 because monospace characters are about twice as tall as
   they are wide. Skipping this stretches the result vertically.
3. For each cell, read perceptual brightness (0.2126R + 0.7152G + 0.0722B).
4. Map brightness onto the ramp `@%#*+=-:. ` (dense to sparse). Dense `@` = dark.
5. Plain output = the characters. Color output = same characters, each wrapped in a
   span coloured with that cell's RGB.

## Usage

Run the bundled script. Always confirm two things with the user first, then pick flags:

- **Output**: plain (monochrome text, copy-pasteable anywhere) or color (HTML, keeps
  the image's colors). Default to asking; if they don't care, give plain.
- **Subject brightness**: if the subject is dark on a light background, the default is
  correct. If it's a light subject on a dark background, add `--invert` so the subject
  reads as dense characters instead of the background.

```bash
# plain, 80 chars wide
python3 img2ascii.py input.png --cols 80

# color HTML output
python3 img2ascii.py input.png --cols 80 --format html > out.html

# light subject on dark background
python3 img2ascii.py input.png --cols 80 --invert
```

## Tuning for good results

- **Width**: 60-100 cols is the sweet spot. Under 50 loses detail; over 120 gets
  unwieldy in chat and most fonts.
- **Contrast is everything.** This technique relies on tonal difference. High-contrast
  subjects (a face, a logo, a silhouette, a single object on a plain background) convert
  cleanly. Busy, low-contrast, or cluttered photos turn to mush. Tell the user this and
  suggest a simpler/cropped source if their result looks noisy.
- **Invert when needed.** If the output looks like a hole (subject blank, background
  solid), flip the `--invert` flag.
- **Ramp swaps.** For a denser, blockier look use a shorter ramp like `@#+. `. For finer
  gradation use a longer one. The script's `RAMP` constant is the single place to change it.

## Output format guidance

- Plain text: present it inside a fenced code block so spacing is preserved.
- Color HTML: it's a self-contained `<pre>` block; the user drops it straight into a
  web page. Background is dark by default so light characters pop.
- For web display, keep `line-height:1` and `letter-spacing:0` or the art skews.

## Scope and limits

- This is **tonal** ASCII (shading by character density). It is the reliable, classic
  look.
- **Photo-to-line-art** (edge-detected outlines drawn with / \ | _ characters) is a
  different, harder technique and is NOT covered here. Treat it as a future v2.
- Animated or very large images: resize first; this is built for single still images.
