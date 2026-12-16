"""Loaf Achieved: a flour-dusted robot's first sourdough.

Gate: entry.png, PNG, at most 1 MiB and 1024x1024, written to
$MAKEFUN_OUTPUT_DIR (fallback /output). Pure standard library only:
the grading image has no PIL, so this renders into a pixel buffer at
2x, box-downsamples for soft edges, and encodes PNG with zlib+struct.
Judge order: character charm, comedic timing, visual clarity.
"""

import math
import os
import random
import struct
import zlib

S = 2                       # supersample factor; final is 1024x1024
W = 1024 * S
random.seed(7)
buf = bytearray(W * W * 3)


def span(y, x0, x1, c):
    """Fill one row span; c is (r, g, b, a) in 1024-space coords."""
    y = int(round(y * S))
    if y < 0 or y >= W:
        return
    x0 = max(0, int(round(x0 * S)))
    x1 = min(W - 1, int(round(x1 * S)))
    if x1 < x0:
        return
    a = c[3]
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    if a >= 255:
        buf[i:i + 3 * n] = bytes(c[:3]) * n
    elif a > 0:
        ia = 255 - a
        r, g, b = c[0] * a, c[1] * a, c[2] * a
        for j in range(i, i + 3 * n, 3):
            buf[j] = (r + buf[j] * ia) // 255
            buf[j + 1] = (g + buf[j + 1] * ia) // 255
            buf[j + 2] = (b + buf[j + 2] * ia) // 255


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        span(y / S, x0, x1, c)


def rrect(x0, y0, x1, y1, rad, c):
    rad = min(rad, (x1 - x0) / 2, (y1 - y0) / 2)
    for yi in range(int(y0 * S), int(y1 * S) + 1):
        y = yi / S
        dy = max(y0 + rad - y, y - (y1 - rad), 0)
        dx = rad - math.sqrt(max(0.0, rad * rad - dy * dy)) if dy else 0
        span(y, x0 + dx, x1 - dx, c)


def ellipse(cx, cy, rx, ry, c):
    for yi in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        y = yi / S
        t = 1 - ((y - cy) / ry) ** 2
        if t < 0:
            continue
        dx = rx * math.sqrt(t)
        span(y, cx - dx, cx + dx, c)


def blob(cx, cy, r, c, squash=0.75):
    ellipse(cx, cy, r, r * squash, c)


def line(x0, y0, x1, y1, width, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S / 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                width / 2, width / 2, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yi in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yi / S
        xs = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= y < by) or (by <= y < ay):
                xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            span(y, xs[k], xs[k + 1], c)


def arc(cx, cy, rx, ry, a0, a1, width, c):
    """Thick arc; angles in degrees, PIL convention (0=east, cw)."""
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 28))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                width / 2, width / 2, c)


def gradient(top, bottom):
    for yi in range(W):
        t = yi / W
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                  for i in range(3)) + (255,)
        i = yi * W * 3
        buf[i:i + W * 3] = bytes(c[:3]) * W


def flour(cx, cy, spread, n, rmax=16):
    for _ in range(n):
        blob(cx + random.gauss(0, spread),
             cy + random.gauss(0, spread * 0.7),
             random.uniform(3, rmax),
             (255, 252, 245, random.randint(90, 210)))


def kitchen():
    gradient((250, 214, 160), (238, 166, 105))
    # Window glow, left: morning light the loaf gets presented to.
    rrect(70, 90, 330, 430, 36, (255, 238, 196, 255))
    for x0, y0, x1, y1 in [(70, 90, 330, 100), (70, 420, 330, 430),
                           (70, 90, 80, 430), (320, 90, 330, 430),
                           (196, 90, 204, 430), (70, 256, 330, 264)]:
        rect(x0, y0, x1, y1, (176, 110, 66, 255))
    blob(140, 160, 42, (255, 205, 92, 255), 1.0)
    # Shelf with jars, right, kept simple so the robot owns the frame.
    rrect(690, 300, 970, 326, 10, (150, 88, 52, 255))
    for x, h, c in [(720, 92, (196, 84, 62)), (800, 118, (92, 138, 120)),
                    (884, 84, (222, 164, 76))]:
        rrect(x, 300 - h, x + 58, 300, 14, c + (255,))
        rrect(x + 8, 288 - h, x + 50, 314 - h, 6, (120, 70, 42, 255))
    # Hanging pans, top right.
    for x, r in [(770, 44), (880, 56)]:
        line(x, 40, x, 110, 6, (110, 72, 48, 255))
        ellipse(x, 110 + r, r, r, (96, 104, 112, 255))
        ellipse(x, 110 + r, r - 14, r - 14, (140, 150, 158, 255))
    # Counter the robot stands behind.
    rect(0, 820, 1024, 1024, (164, 96, 58, 255))
    rect(0, 820, 1024, 852, (196, 124, 74, 255))
    for x in range(60, 1024, 150):
        line(x, 870, x - 30, 1024, 5, (146, 84, 50, 160))


def loaf():
    """The joke: a proud loaf leaning hard, about to slide off.

    Board and loaf tilt together (right end dropped) above the
    robot's head; the drooping right toe hangs over the edge.
    """
    # Soft shadow the heavy board throws across his head and arms.
    ellipse(540, 356, 235, 34, (150, 88, 44, 70))
    # Wooden board, slanted down to the right, gripped at both ends.
    line(272, 272, 792, 336, 36, (160, 102, 56, 255))
    line(272, 262, 792, 326, 18, (206, 148, 92, 255))
    # Sagging body: big left shoulder, drooping right toe.
    ellipse(540, 232, 212, 118, (214, 142, 66, 255))
    ellipse(724, 282, 88, 63, (202, 128, 56, 255))      # droop
    ellipse(531, 196, 170, 78, (234, 170, 90, 255))      # lit top
    arc(545, 252, 196, 62, 12, 168, 10, (186, 112, 48, 255))  # baked rim
    # Floury scoring slashes, opened like a grin.
    for i, x in enumerate([438, 528, 616]):
        arc(x, 196 + i * 14, 54, 40, 15, 165, 14, (252, 234, 196, 255))
    flour(545, 185, 125, 30, 10)
    # Steam curls: it is fresh, and he knows it.
    for x in (455, 565, 670):
        pts = [(x + 24 * math.sin(t / 30), 108 - t) for t in range(0, 82, 6)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            line(ax, ay, bx, by, 9, (255, 250, 238, 200))


def robot():
    teal = (74, 140, 138, 255)
    cream = (250, 240, 220, 255)
    dark = (44, 52, 58, 255)
    # Arms raised with elbows, hoisting the tilted board overhead.
    for sx, ex, hx, hy in [(398, 322, 330, 322), (626, 712, 724, 300)]:
        line(sx, 622, ex, 486, 46, teal)
        line(ex, 486, hx, hy + 26, 42, teal)
        blob(ex, 486, 30, teal, 1.0)                     # elbow joint
        ellipse(hx, hy + 22, 36, 30, cream)              # mitten
        for fx in (-20, 0, 20):                          # fingers over board
            line(hx + fx, hy + 6, hx + fx, hy - 22, 15, cream)
    # Body and apron, both losing to the flour.
    rrect(372, 560, 652, 880, 90, teal)
    rrect(420, 620, 604, 880, 56, cream)
    line(452, 620, 486, 560, 20, cream)
    line(572, 620, 538, 560, 20, cream)
    for x0, y0, x1, y1 in [(472, 760, 552, 766), (472, 824, 552, 830),
                           (472, 760, 478, 830), (546, 760, 552, 830)]:
        rect(x0, y0, x1, y1, (196, 168, 128, 255))       # apron pocket
    flour(512, 720, 95, 55, 13)
    # Head: a friendly dome with one antenna, bent by effort.
    rrect(382, 372, 642, 612, 110, cream)
    rrect(382, 372, 642, 470, 110, (238, 226, 200, 255))
    # Antenna bent sideways by the effort, ball clear of the loaf.
    line(452, 378, 402, 338, 10, dark)
    blob(396, 332, 17, (232, 92, 76, 255), 1.0)
    blob(390, 326, 6, (255, 190, 175, 255), 1.0)
    for x in (382, 642):                                 # ear dials
        ellipse(x, 496, 26, 26, (232, 164, 76, 255))
    # Face: one glowing eye squinting with pride, one wide with hope.
    ellipse(470, 484, 32, 32, dark)
    blob(470, 484, 17, (140, 240, 220, 255), 1.0)
    ellipse(470, 462, 34, 26, cream)                     # proud squint lid
    ellipse(557, 481, 23, 23, dark)
    blob(557, 481, 12, (140, 240, 220, 255), 1.0)
    blob(450, 468, 6, (255, 255, 255, 255), 1.0)
    blob(550, 470, 5, (255, 255, 255, 255), 1.0)
    # Raised brows, rosy cheeks, a grin that says "I made this".
    arc(470, 448, 34, 22, 200, 330, 8, dark)
    arc(558, 448, 26, 20, 210, 330, 8, dark)
    blob(428, 532, 30, (244, 150, 130, 170), 0.62)
    blob(600, 532, 30, (244, 150, 130, 170), 0.62)
    arc(515, 522, 47, 40, 18, 162, 10, dark)
    flour(512, 470, 120, 42, 10)                         # face dusted white
    blob(512, 392, 44, (255, 252, 245, 220), 0.5)        # flour cap


def props():
    # The defeated flour bag, tipped over, still spilling.
    rrect(96, 700, 252, 852, 26, (240, 228, 204, 255))
    rrect(96, 700, 252, 756, 26, (196, 84, 62, 255))
    blob(174, 800, 34, (214, 142, 66, 255), 0.8)         # wheat badge
    poly([(252, 790), (420, 852), (430, 880), (260, 852)],
         (255, 252, 245, 235))
    flour(330, 845, 90, 60, 17)
    # Rolling pin on the counter, right.
    rrect(760, 790, 940, 826, 18, (206, 148, 92, 255))
    rrect(724, 798, 766, 818, 10, (150, 92, 54, 255))
    rrect(936, 798, 978, 818, 10, (150, 92, 54, 255))
    flour(850, 800, 80, 34, 12)
    flour(512, 430, 330, 80, 5)                          # motes in the air


def write_png(path):
    """Box-downsample 2x and encode a 1024x1024 RGB PNG (stdlib)."""
    raw = bytearray()
    for y in range(1024):
        raw.append(0)                                    # filter: none
        r0 = (2 * y) * W * 3
        r1 = r0 + W * 3
        for x in range(1024):
            i = r0 + 6 * x
            j = r1 + 6 * x
            raw += bytes(((buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) >> 2,
                          (buf[i + 1] + buf[i + 4] + buf[j + 1]
                           + buf[j + 4]) >> 2,
                          (buf[i + 2] + buf[i + 5] + buf[j + 2]
                           + buf[j + 5]) >> 2))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2,
                                        0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    kitchen()
    robot()
    loaf()
    props()
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.png")
    size = write_png(path)
    os.chmod(path, 0o644)
    assert size <= 1_048_576, size
    print(f"entry.png 1024x1024 {size} bytes")


if __name__ == "__main__":
    main()
