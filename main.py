import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

WALL = (250, 224, 188)
WALL2 = (244, 205, 165)
CREAM = (255, 248, 231)
BROWN = (146, 96, 62)
DARK = (92, 58, 38)
TAN = (196, 144, 96)
TEAL = (46, 140, 140)
TEAL_D = (32, 106, 112)
RED = (205, 74, 62)
ORANGE = (242, 150, 55)
COFFEE = (96, 55, 32)
MILK = (255, 252, 244)
INK = (58, 38, 28)
PINK = (244, 164, 150)
SKY = (190, 226, 232)
WOOD = (150, 98, 60)
WOOD_D = (122, 76, 44)
STEEL = (178, 196, 202)
STEEL_D = (128, 150, 158)


def setp(x, y, c):
    x = int(round(x)); y = int(round(y))
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0 = max(0, int(x0)); x1 = min(W, int(x1))
    if x1 <= x0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def polygon(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1], y + 1, c)


def line(x0, y0, x1, y1, width, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, c)


def arc(cx, cy, rx, ry, a0, a1, width, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, c)
        prev = p


def rounded_rect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def heart(cx, cy, scale, tilt_deg, c, squash=0.42):
    pts = []
    tilt = math.radians(tilt_deg)
    for i in range(140):
        t = 2 * math.pi * i / 140
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        # lopsided: stretch the left lobe, squash the right
        x = x * 1.25 if x < 0 else x * 0.78
        y = -y + (2.2 if x > 0 else 0.0)
        xr = x * math.cos(tilt) - y * math.sin(tilt)
        yr = x * math.sin(tilt) + y * math.cos(tilt)
        pts.append((cx + xr * scale, cy + yr * scale * squash))
    polygon(pts, c)


def zzz(x, y, s, c):
    line(x, y, x + s, y, 9, c)
    line(x + s, y, x, y + s, 9, c)
    line(x, y + s, x + s, y + s, 9, c)


def draw():
    rect(0, 0, W, H, WALL)
    for i in range(6):  # soft wall stripes
        rect(i * 180, 0, i * 180 + 90, 880, WALL2)
    # arched morning window
    rounded_rect(70, 70, 350, 540, 130, CREAM)
    rounded_rect(94, 94, 326, 516, 112, SKY)
    circle(150, 190, 46, (255, 205, 92))
    ellipse(255, 175, 62, 26, CREAM)
    ellipse(215, 205, 52, 22, CREAM)
    rect(202, 94, 218, 516, CREAM)
    rect(94, 300, 326, 316, CREAM)
    # shelf with cups, top right
    rect(690, 205, 970, 224, WOOD)
    for i, col in enumerate((RED, TEAL, ORANGE)):
        x = 725 + i * 82
        rounded_rect(x, 152, x + 56, 205, 10, col)
        arc(x + 62, 178, 16, 18, -1.2, 1.2, 8, col)
    # bunting
    arc(512, -160, 620, 300, 0.45, math.pi - 0.45, 5, WOOD_D)
    for i in range(7):
        t = 0.62 + i * 0.31
        x = 512 + 620 * math.cos(t)
        y = -160 + 300 * math.sin(t)
        col = (RED, ORANGE, TEAL, (247, 197, 74))[i % 4]
        polygon([(x - 26, y), (x + 26, y), (x, y + 52)], col)
    # counter
    rect(0, 884, W, H, WOOD)
    rect(0, 884, W, 906, WOOD_D)
    for x in range(60, W, 170):
        rect(x, 920, x + 8, H, WOOD_D)

    # ---- owl ----
    # ear tufts, ruffled
    polygon([(268, 300), (300, 168), (372, 262)], BROWN)
    polygon([(592, 300), (560, 168), (488, 262)], BROWN)
    polygon([(292, 282), (312, 205), (356, 262)], TAN)
    polygon([(568, 282), (548, 205), (504, 262)], TAN)
    # body
    ellipse(430, 545, 238, 330, BROWN)
    ellipse(430, 545, 238, 330, BROWN)
    # ruffled side feathers
    for i in range(5):
        y = 430 + i * 76
        polygon([(216, y), (182, y + 30), (224, y + 52)], (120, 78, 48))
        polygon([(644, y), (678, y + 30), (636, y + 52)], (120, 78, 48))
    # face disc
    ellipse(430, 405, 182, 158, CREAM)
    ellipse(362, 398, 92, 92, (255, 242, 214))
    ellipse(498, 398, 92, 92, (255, 242, 214))
    # head-top ruffle
    for i, dx in enumerate((-52, 0, 52)):
        polygon([(430 + dx - 24, 262), (430 + dx + (10 if i == 1 else 0), 196),
                 (430 + dx + 26, 262)], BROWN)
    # eyes: left half-shut under a heavy lid, right open but droopy
    circle(362, 408, 34, INK)
    circle(352, 396, 11, CREAM)
    ellipse(362, 380, 40, 28, TAN)  # heavy eyelid, half-shut
    arc(362, 388, 38, 24, 0.15, math.pi - 0.15, 8, DARK)
    circle(500, 410, 30, INK)
    circle(490, 398, 10, CREAM)
    arc(500, 392, 40, 30, math.pi * 1.08, math.pi * 1.92, 9, DARK)
    # beak and blush
    polygon([(404, 452), (456, 452), (430, 492)], ORANGE)
    ellipse(300, 472, 34, 18, PINK)
    ellipse(560, 472, 34, 18, PINK)
    zzz(628, 238, 34, TEAL_D)
    zzz(678, 196, 46, TEAL_D)
    # belly + apron
    ellipse(430, 690, 152, 185, CREAM)
    polygon([(322, 566), (538, 566), (578, 884), (282, 884)], TEAL)
    polygon([(322, 566), (538, 566), (548, 640), (312, 640)], TEAL_D)
    line(340, 566, 386, 492, 16, TEAL_D)   # apron straps
    line(520, 566, 474, 492, 16, TEAL_D)
    rounded_rect(372, 742, 488, 838, 16, TEAL_D)  # pocket
    heart(430, 688, 2.1, 0, CREAM, squash=1.0)  # stitched heart on apron
    # left wing resting on the counter
    polygon([(268, 600), (196, 760), (232, 884), (330, 884), (322, 660)], DARK)
    for i in range(3):
        arc(262, 760 + i * 38, 34, 20, 0.15, math.pi - 0.4, 6, TAN)
    # feet
    ellipse(356, 896, 44, 16, ORANGE)
    ellipse(504, 896, 44, 16, ORANGE)

    # ---- mug (foreground, right) ----
    ellipse(738, 946, 205, 34, CREAM)      # saucer
    ellipse(738, 940, 205, 34, (238, 222, 196))
    arc(896, 812, 58, 72, -1.25, 1.25, 26, RED)   # handle
    rounded_rect(588, 706, 888, 942, 46, RED)
    rect(588, 706, 888, 760, RED)
    ellipse(738, 712, 150, 44, (255, 240, 220))   # rim
    ellipse(738, 714, 134, 37, COFFEE)            # coffee surface
    heart(732, 714, 3.9, 22, MILK, squash=0.6)    # the crooked heart
    circle(812, 730, 11, MILK)                    # stray foam blob
    circle(660, 700, 7, MILK)
    # steam curls
    arc(668, 648, 20, 34, math.pi * 0.9, math.pi * 2.1, 8, (210, 190, 175))
    arc(806, 640, 20, 34, math.pi * 0.9, math.pi * 2.1, 8, (210, 190, 175))

    # ---- pouring arm, pitcher and milk stream ----
    line(612, 668, 848, 566, 76, DARK)  # right wing reaching to the pitcher
    for i in range(3):
        line(660 + i * 30, 650 - i * 14, 700 + i * 30, 618 - i * 14, 6, TAN)
    # tilted steel pitcher, spout low on the left
    polygon([(688, 560), (742, 462), (852, 500), (838, 618), (748, 648)], STEEL)
    polygon([(688, 560), (742, 462), (782, 476), (736, 612), (700, 596)], STEEL_D)
    polygon([(688, 560), (652, 596), (706, 610)], STEEL_D)  # spout lip
    arc(856, 556, 42, 52, -1.2, 1.2, 16, STEEL_D)          # handle
    ellipse(796, 484, 58, 20, MILK)                          # milk inside
    # wing tip gripping the handle
    ellipse(866, 560, 24, 38, DARK)
    # the careful stream, landing beside the heart
    pts = [(668, 600), (682, 646), (700, 682), (716, 706)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], 13, MILK)
    circle(718, 710, 12, MILK)
    # scattered coffee beans on the counter
    for x, y in ((150, 952), (216, 978), (520, 966), (952, 962)):
        ellipse(x, y, 20, 13, COFFEE)
        arc(x, y, 16, 9, 0.2, math.pi - 0.2, 4, DARK)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main() -> None:
    draw()
    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    write_png(os.path.join(output_dir, "entry.png"))


if __name__ == "__main__":
    main()
