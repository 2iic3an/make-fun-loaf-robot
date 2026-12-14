# Loaf Achieved: A Flour-Dusted Robot's First Sourdough
# A tiny earnest kitchen robot, dusted in flour, hoists its first
# hilariously lopsided sourdough overhead like a trophy. Drawn with
# the Python standard library only (raw RGB buffer -> PNG via zlib),
# rendered at 2x and box-downscaled for smooth edges. The loaf is
# deliberately lopsided: one proud bulge, one shy slope, a flag on top.
import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = int(cx - dx), int(cx + dx)
        row = bytes(c) * max(0, x1 - x0)
        if 0 <= y < H:
            i = (y * W + max(0, x0)) * 3
            buf[i:i + len(row)] = row

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)

def line(x0, y0, x1, y1, w, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)

def poly(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= y < by) or (by <= y < ay):
                xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            row = bytes(c) * max(0, int(b) - int(a))
            if 0 <= y < H:
                i = (y * W + max(0, int(a))) * 3
                buf[i:i + len(row)] = row

# palette
CREAM = (253, 240, 214); PEACH = (250, 214, 165); WOOD = (166, 106, 62)
WOOD_D = (128, 76, 42); TEAL = (43, 138, 145); TEAL_D = (30, 100, 108)
SHELL = (245, 238, 222); SCREEN = (38, 44, 54); GLOW = (255, 214, 110)
PINK = (244, 150, 140); CRUST = (196, 116, 44); CRUST_D = (156, 84, 30)
CRUMB = (246, 205, 140); FLOUR = (255, 252, 244); INK = (74, 44, 26)
RED = (205, 72, 58); GREEN = (104, 160, 92); SKY = (178, 222, 235)

def scene():
    # wall: warm vertical gradient
    for y in range(1024):
        t = y / 1024
        c = tuple(int(CREAM[i] + (PEACH[i] - CREAM[i]) * t) for i in range(3))
        rect(0, y, 1024, y + 1, c)
    # window with morning sun, left
    rrect(70, 90, 320, 400, 18, WOOD_D)
    rrect(88, 108, 302, 382, 12, SKY)
    circle(240, 180, 42, GLOW)
    ellipse(150, 300, 90, 34, (255, 255, 255))
    ellipse(230, 330, 80, 28, (255, 255, 255))
    rect(188, 108, 202, 382, WOOD_D)
    rect(88, 238, 302, 252, WOOD_D)
    # shelf with jars and a plant, right
    rect(700, 300, 970, 318, WOOD)
    for x, h, c in ((725, 80, RED), (790, 105, GLOW), (860, 70, TEAL)):
        rrect(x, 300 - h, x + 48, 300, 10, c)
        rect(x + 6, 300 - h - 12, x + 42, 300 - h, WOOD_D)
    ellipse(945, 250, 16, 34, GREEN)
    ellipse(922, 262, 26, 14, GREEN)
    ellipse(968, 262, 26, 14, GREEN)
    poly([(928, 300), (962, 300), (954, 262), (936, 262)], RED)
    # bunting across the top
    cols = [RED, GLOW, TEAL, PINK, GREEN]
    for i in range(9):
        x = 60 + i * 108
        sag = 26 * math.sin(i / 8 * math.pi)
        poly([(x, 30 + sag), (x + 54, 38 + sag), (x + 27, 96 + sag)],
             cols[i % len(cols)])
    # counter
    rect(0, 830, 1024, 1024, WOOD)
    rect(0, 830, 1024, 856, WOOD_D)
    for x in range(0, 1024, 128):
        rect(x, 856, x + 5, 1024, WOOD_D)
    # flour spill and rolling pin on the counter
    ellipse(300, 880, 130, 22, FLOUR)
    ellipse(740, 905, 105, 18, FLOUR)
    line(110, 872, 300, 858, 30, CRUMB)
    line(84, 876, 116, 873, 14, WOOD_D)
    line(294, 859, 328, 855, 14, WOOD_D)
    # mixing bowl, right, spoon resting in the flour
    poly([(752, 830), (958, 830), (918, 738), (792, 738)], RED)
    ellipse(855, 738, 66, 15, (226, 110, 92))
    ellipse(855, 736, 52, 11, FLOUR)
    line(880, 730, 940, 668, 13, WOOD)
    ellipse(946, 660, 20, 13, WOOD)

    # ---- robot, centre stage ----
    # legs and feet on the counter
    rect(452, 770, 492, 828, TEAL_D)
    rect(532, 770, 572, 828, TEAL_D)
    rrect(428, 818, 508, 848, 14, RED)
    rrect(516, 818, 596, 848, 14, RED)
    # body
    rrect(398, 560, 626, 790, 56, TEAL)
    rrect(448, 620, 576, 740, 30, SHELL)
    circle(512, 668, 26, GLOW)                 # chest light: pride
    circle(512, 668, 15, (255, 236, 170))
    for i, c in enumerate((RED, GLOW, GREEN)):  # buttons
        circle(478 + i * 34, 718, 9, c)
    # arms raised, hoisting the loaf
    line(420, 600, 330, 420, 44, TEAL)
    line(604, 600, 700, 405, 44, TEAL)
    circle(330, 415, 30, TEAL_D)
    circle(702, 400, 30, TEAL_D)
    # head
    line(512, 372, 512, 322, 12, TEAL_D)       # antenna
    circle(512, 310, 17, RED)
    circle(512, 310, 8, PINK)
    rrect(372, 372, 652, 566, 64, SHELL)
    circle(366, 470, 26, TEAL)                 # ear knobs
    circle(658, 470, 26, TEAL)
    rrect(404, 402, 620, 536, 44, SCREEN)      # face screen
    # proud closed happy eyes (arcs) and an open grin
    for cx in (468, 556):
        for a in range(15, 166, 4):
            r = math.radians(a)
            circle(cx + 30 * math.cos(r), 470 - 26 * math.sin(r), 7, GLOW)
    ellipse(512, 505, 30, 20, GLOW)
    rect(478, 478, 546, 502, SCREEN)
    ellipse(438, 508, 20, 12, PINK)            # blush
    ellipse(586, 508, 20, 12, PINK)

    # ---- the lopsided loaf, held high ----
    # one proud bulge on the left, a shy slope on the right
    ellipse(452, 300, 150, 108, CRUST)
    ellipse(610, 322, 118, 82, CRUST)
    ellipse(520, 330, 185, 88, CRUST)
    ellipse(452, 292, 128, 88, (212, 138, 62))
    ellipse(462, 248, 74, 26, CRUMB)           # floury pale crown
    ellipse(604, 288, 44, 18, CRUMB)
    # scoring slashes
    for x, y in ((420, 300), (500, 278), (578, 300)):
        line(x - 34, y + 16, x + 34, y - 16, 13, CRUMB)
        line(x - 34, y + 16, x + 34, y - 16, 6, (252, 228, 178))
    # a heroic little flag planted in the summit
    line(452, 196, 452, 132, 7, WOOD_D)
    poly([(452, 132), (512, 146), (452, 164)], RED)
    # steam curls of fresh bread
    for x in (380, 520, 650):
        for i in range(26):
            t = i / 25
            circle(x + 16 * math.sin(t * 5.2), 176 - t * 74, 6,
                   (255, 255, 255))
    # flour dust: on the robot, in the air, everywhere it matters
    spots = [(430, 420, 26), (600, 430, 20), (512, 388, 30),
             (440, 600, 22), (590, 640, 18), (470, 760, 24),
             (360, 500, 14), (668, 520, 14), (512, 580, 16)]
    for x, y, r in spots:
        ellipse(x, y, r, r * 0.55, FLOUR)
    import random
    rng = random.Random(7)
    for _ in range(130):
        circle(rng.uniform(240, 800), rng.uniform(120, 780),
               rng.uniform(2, 6), FLOUR)
    # sparkles of triumph
    for x, y in ((250, 250), (790, 210), (820, 430), (205, 470)):
        poly([(x, y - 30), (x + 8, y - 8), (x + 30, y), (x + 8, y + 8),
              (x, y + 30), (x - 8, y + 8), (x - 30, y), (x - 8, y - 8)],
             GLOW)

# 5x7 bitmap letters for the banner: LOAF ACHIEVED!
FONT = {
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}

def banner():
    text = "LOAF ACHIEVED!"
    cell = 9
    w = len(text) * 6 * cell - cell
    x0, y0 = (1024 - w) // 2, 918
    rrect(x0 - 34, y0 - 22, x0 + w + 34, y0 + 7 * cell + 22, 26, CREAM)
    for n, ch in enumerate(text):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    rect(x0 + (n * 6 + c) * cell, y0 + r * cell,
                         x0 + (n * 6 + c + 1) * cell - 2,
                         y0 + (r + 1) * cell - 2, INK)

def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = (y * 1024 + x) * 3
            a = ((2 * y) * W + 2 * x) * 3
            b = a + 3
            d = a + W * 3
            e = d + 3
            for k in range(3):
                out[i + k] = (buf[a + k] + buf[b + k] +
                              buf[d + k] + buf[e + k]) // 4
    return out

def write_png(path, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * 3072:(y + 1) * 3072])
                   for y in range(1024))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def main():
    # Scene first, banner last so the lettering sits clean on the counter.
    scene()
    banner()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"), downscale())

if __name__ == "__main__":
    main()
