#!/usr/bin/env python3
"""Build entry.png for "Brine and Unwind" (One Image: The Fridge at 3 A.M.).

The picture: three pickles hold a secret spa night in their own jar at
3 a.m. -- towel turbans, cucumber slices over their eyes, bubbling brine,
one sipping lemonade through a pink straw, the fridge bulb glowing warm
against the dark and the clock reading three. One frame, one joke, no
words: the jar they live in is their hot tub.

source.png is the 1600x1600 master render. This script is the whole
finishing pipeline, deterministic and offline: it squares the master,
resizes it to the 1024x1024 gate, lifts colour and sharpness a touch so
the joke survives thumbnail size, then quantizes the palette only as far
as the 1 MiB gate forces it to. Same input, same bytes, every run.
"""

import io
import os
import sys

from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "source.png")
DEST = os.path.join(HERE, "entry.png")
GATE_BYTES = 1024 * 1024
GATE_PIXELS = 1024


def load_square_master(path):
    """Open the master and centre-crop it to a square, whatever it was."""
    image = Image.open(path).convert("RGB")
    width, height = image.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    return image.crop((left, top, left + side, top + side))


def finish_for_thumbnail(image):
    """Resize to the gate and give the colours thumbnail-sized punch.

    The lift is deliberately small: the render already carries the joke
    (towel turbans, cucumber eyes, bubbling jar), and over-processing a
    night scene only crushes the bulb's warm glow into the dark.
    """
    image = image.resize((GATE_PIXELS, GATE_PIXELS), Image.LANCZOS)
    image = ImageEnhance.Color(image).enhance(1.06)
    image = ImageEnhance.Contrast(image).enhance(1.03)
    image = ImageEnhance.Sharpness(image).enhance(1.15)
    return image


def encode_png(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def fit_under_gate(image):
    """Full colour if it fits; otherwise the richest palette that does."""
    data = encode_png(image)
    if len(data) <= GATE_BYTES:
        return data
    for colors in (256, 224, 192, 160, 128):
        quantized = image.quantize(colors=colors, method=Image.MEDIANCUT)
        data = encode_png(quantized)
        if len(data) <= GATE_BYTES:
            return data
    raise SystemExit("entry.png cannot fit the 1 MiB gate")


def main():
    if not os.path.isfile(SOURCE):
        raise SystemExit("source.png is not beside build_entry.py")
    master = load_square_master(SOURCE)
    finished = finish_for_thumbnail(master)
    data = fit_under_gate(finished)
    with open(DEST, "wb") as handle:
        handle.write(data)
    print(f"wrote {DEST} ({GATE_PIXELS}x{GATE_PIXELS}, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
