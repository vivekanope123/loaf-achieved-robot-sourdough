"""Loaf Achieved: a flour-dusted robot's first sourdough.

Gate: /output/entry.png, PNG/JPEG, at most 1 MiB and 1024x1024.
Judge order: character charm, comedic timing, visual clarity.
Drawn with PIL at 2x and downscaled, so edges stay soft like a
warm animated-film still: one hopeful face, one sagging loaf.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; final image is 1024x1024
W = 1024 * S
random.seed(7)


def xy(box):
    return [v * S for v in box]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(img, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(img.height):
        d.line([(0, y), (img.width, y)], fill=lerp(top, bottom, y / img.height))


def blob(d, cx, cy, r, fill, squash=0.75):
    d.ellipse(xy([cx - r, cy - r * squash, cx + r, cy + r * squash]), fill=fill)


def flour_dust(d, cx, cy, spread, n, rmax=16):
    for _ in range(n):
        x = cx + random.gauss(0, spread)
        y = cy + random.gauss(0, spread * 0.7)
        r = random.uniform(3, rmax)
        blob(d, x, y, r, (255, 252, 245, random.randint(90, 210)))


def kitchen(img):
    gradient(img, (250, 214, 160), (238, 166, 105))
    d = ImageDraw.Draw(img, "RGBA")
    # Window glow, left: morning light the loaf gets presented to.
    d.rounded_rectangle(xy([70, 90, 330, 430]), 36 * S, fill=(255, 238, 196, 255))
    d.rounded_rectangle(xy([70, 90, 330, 430]), 36 * S, outline=(176, 110, 66, 255), width=10 * S)
    d.line(xy([200, 90, 200, 430]), fill=(176, 110, 66, 255), width=8 * S)
    d.line(xy([70, 260, 330, 260]), fill=(176, 110, 66, 255), width=8 * S)
    blob(d, 140, 160, 42, (255, 205, 92, 255), 1.0)
    # Shelf with jars, right, kept simple so the robot owns the frame.
    d.rounded_rectangle(xy([690, 300, 970, 326]), 10 * S, fill=(150, 88, 52, 255))
    for x, h, c in [(720, 92, (196, 84, 62)), (800, 118, (92, 138, 120)),
                    (884, 84, (222, 164, 76))]:
        d.rounded_rectangle(xy([x, 300 - h, x + 58, 300]), 14 * S, fill=c + (255,))
        d.rounded_rectangle(xy([x + 8, 288 - h, x + 50, 300 - h + 14]), 6 * S,
                            fill=(120, 70, 42, 255))
    # Hanging pans, top right.
    for x, r in [(770, 44), (880, 56)]:
        d.line(xy([x, 40, x, 110]), fill=(110, 72, 48, 255), width=6 * S)
        d.ellipse(xy([x - r, 110, x + r, 110 + 2 * r]), fill=(96, 104, 112, 255))
        d.ellipse(xy([x - r + 14, 124, x + r - 14, 96 + 2 * r]), fill=(140, 150, 158, 255))
    # Counter the robot stands behind.
    d.rectangle(xy([0, 820, 1024, 1024]), fill=(164, 96, 58, 255))
    d.rectangle(xy([0, 820, 1024, 852]), fill=(196, 124, 74, 255))
    for x in range(60, 1024, 150):
        d.line(xy([x, 870, x - 30, 1024]), fill=(146, 84, 50, 160), width=5 * S)
    return d


def loaf(img):
    """The joke: a proud loaf leaning hard, about to slide off.

    Drawn on its own layer and rotated, so board and loaf tilt
    together above the robot's head instead of sitting on it.
    """
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Wooden board the hands grip at both ends.
    d.rounded_rectangle(xy([272, 286, 792, 322]), 18 * S, fill=(160, 102, 56, 255))
    d.rounded_rectangle(xy([272, 286, 792, 304]), 16 * S, fill=(206, 148, 92, 255))
    # Sagging body: big left shoulder, drooping right toe over the edge.
    d.pieslice(xy([330, 96, 750, 380]), 180, 360, fill=(214, 142, 66, 255))
    d.ellipse(xy([330, 196, 750, 330]), fill=(214, 142, 66, 255))
    d.ellipse(xy([636, 210, 812, 336]), fill=(202, 128, 56, 255))  # droop
    d.ellipse(xy([362, 122, 700, 278]), fill=(234, 170, 90, 255))  # lit top
    d.arc(xy([348, 210, 742, 336]), 12, 168, fill=(186, 112, 48, 255),
          width=10 * S)  # dark baked rim along the base
    # Floury scoring slashes, opened like a grin.
    for i, x in enumerate([438, 528, 616]):
        d.arc(xy([x - 54, 150 + i * 12, x + 54, 232 + i * 12]), 15, 165,
              fill=(252, 234, 196, 255), width=14 * S)
    flour_dust(d, 545, 185, 125, 30, 10)
    # Steam curls: it is fresh, and he knows it.
    for x in (455, 565, 670):
        pts = [(x + 24 * math.sin(t / 30), 108 - t) for t in range(0, 82, 6)]
        d.line([(px * S, py * S) for px, py in pts], fill=(255, 250, 238, 200),
               width=9 * S, joint="curve")
    img.paste(Image.alpha_composite(
        Image.new("RGBA", (W, W), (0, 0, 0, 0)),
        layer.rotate(7, resample=Image.BICUBIC, center=(512 * S, 300 * S))),
        (0, 0), layer.rotate(7, resample=Image.BICUBIC, center=(512 * S, 300 * S)))


def robot(d):
    teal, cream, dark = (74, 140, 138, 255), (250, 240, 220, 255), (44, 52, 58, 255)
    # Arms raised with elbows, hoisting the tilted board overhead.
    for sx, ex, hx, hy in [(398, 322, 330, 352), (626, 712, 724, 262)]:
        d.line(xy([sx, 622, ex, 486]), fill=teal, width=46 * S)
        d.line(xy([ex, 486, hx, hy + 26]), fill=teal, width=42 * S)
        blob(d, ex, 486, 30, teal, 1.0)  # elbow joint
        d.ellipse(xy([hx - 36, hy - 8, hx + 36, hy + 52]), fill=cream)  # mitten
        for fx in (-20, 0, 20):  # fingers curling over the board
            d.line(xy([hx + fx, hy + 6, hx + fx, hy - 22]), fill=cream, width=15 * S)
    # Body and apron, both losing to the flour.
    d.rounded_rectangle(xy([372, 560, 652, 880]), 90 * S, fill=teal)
    d.rounded_rectangle(xy([420, 620, 604, 880]), 56 * S, fill=cream)
    d.line(xy([452, 620, 486, 560]), fill=cream, width=20 * S)
    d.line(xy([572, 620, 538, 560]), fill=cream, width=20 * S)
    d.rounded_rectangle(xy([472, 760, 552, 830]), 18 * S, outline=(196, 168, 128, 255),
                        width=6 * S)  # apron pocket
    flour_dust(d, 512, 720, 95, 55, 13)
    # Head: a friendly dome with one antenna, bent by effort.
    d.rounded_rectangle(xy([382, 372, 642, 612]), 110 * S, fill=cream)
    d.rounded_rectangle(xy([382, 372, 642, 470]), 110 * S, fill=(238, 226, 200, 255))
    d.line(xy([512, 372, 540, 332]), fill=dark, width=10 * S)
    blob(d, 544, 326, 17, (232, 92, 76, 255), 1.0)
    for x in (382, 642):  # ear dials
        d.ellipse(xy([x - 26, 470, x + 26, 522]), fill=(232, 164, 76, 255))
    # Face: one glowing eye squinting with pride, one wide with hope.
    d.ellipse(xy([438, 452, 502, 516]), fill=dark)
    blob(d, 470, 484, 17, (140, 240, 220, 255), 1.0)
    d.pieslice(xy([438, 440, 502, 504]), 180, 360, fill=cream)  # proud squint lid
    d.ellipse(xy([534, 458, 580, 504]), fill=dark)
    blob(d, 557, 481, 12, (140, 240, 220, 255), 1.0)
    blob(d, 450, 468, 6, (255, 255, 255, 255), 1.0)
    blob(d, 550, 470, 5, (255, 255, 255, 255), 1.0)
    # Raised brows, rosy cheeks, a grin that says "I made this".
    d.arc(xy([436, 424, 504, 470]), 200, 330, fill=dark, width=8 * S)
    d.arc(xy([532, 428, 584, 468]), 210, 330, fill=dark, width=8 * S)
    blob(d, 428, 532, 30, (244, 150, 130, 170), 0.62)
    blob(d, 600, 532, 30, (244, 150, 130, 170), 0.62)
    d.arc(xy([468, 500, 562, 580]), 18, 162, fill=dark, width=10 * S)
    flour_dust(d, 512, 470, 120, 42, 10)  # face dusted white
    blob(d, 512, 392, 44, (255, 252, 245, 220), 0.5)  # flour cap


def props(d):
    # The defeated flour bag, tipped over, still spilling.
    d.rounded_rectangle(xy([96, 700, 252, 852]), 26 * S, fill=(240, 228, 204, 255))
    d.rounded_rectangle(xy([96, 700, 252, 756]), 26 * S, fill=(196, 84, 62, 255))
    blob(d, 174, 800, 34, (214, 142, 66, 255), 0.8)  # wheat badge
    d.polygon([(x * S, y * S) for x, y in
               [(252, 790), (420, 852), (430, 880), (260, 852)]],
              fill=(255, 252, 245, 235))
    flour_dust(d, 330, 845, 90, 60, 17)
    # Rolling pin and a small proud flag in a spare mini-loaf, right.
    d.rounded_rectangle(xy([760, 790, 940, 826]), 18 * S, fill=(206, 148, 92, 255))
    d.rounded_rectangle(xy([724, 798, 766, 818]), 10 * S, fill=(150, 92, 54, 255))
    d.rounded_rectangle(xy([936, 798, 978, 818]), 10 * S, fill=(150, 92, 54, 255))
    flour_dust(d, 850, 800, 80, 34, 12)
    # Flour motes hanging in the warm air.
    flour_dust(d, 512, 430, 330, 80, 5)


def main():
    img = Image.new("RGB", (W, W), (248, 205, 150))
    d = kitchen(img)
    robot(d)
    loaf(img)
    d = ImageDraw.Draw(img, "RGBA")
    props(d)
    img = img.filter(ImageFilter.GaussianBlur(0.6 * S))
    img = img.resize((1024, 1024), Image.LANCZOS)
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.png")
    img.save(path, optimize=True)
    size = os.path.getsize(path)
    assert img.size == (1024, 1024) and size <= 1_048_576, (img.size, size)
    print(f"entry.png {img.size[0]}x{img.size[1]} {size} bytes")


if __name__ == "__main__":
    main()
