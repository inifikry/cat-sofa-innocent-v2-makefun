#!/usr/bin/env python3
"""The Cat Who Definitely Didn't Touch the Sofa.

A procedural flat illustration rendered with only the Python standard
library: an orange cat sits beside a wrecked teal sofa wearing its most
innocent face, halo included, while claw tears, stuffing, a cat-shaped
dent, a toppled cushion and drifting fur tell the real story.
Writes /output/entry.png (1024x1024).
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor for smooth edges
W = H = 1024
S = W * SS
buf = bytearray(S * S * 3)


def C(hexstr):
    return (int(hexstr[0:2], 16), int(hexstr[2:4], 16), int(hexstr[4:6], 16))


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def px(x, y, col):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i:i + 3] = bytes(col)


def span(y, x0, x1, col):
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S - 1, x1)
    if x1 < x0:
        return
    i = (y * S + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        span(yy, int(x * SS), int((x + w) * SS) - 1, col)


def ellipse(cx, cy, rx, ry, col):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int((cx - dx) * SS), int((cx + dx) * SS), col)


def polygon(points, col):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(yy, int(nodes[i] * SS), int(nodes[i + 1] * SS), col)


def rrect(x, y, w, h, r, col):
    rect(x + r, y, w - 2 * r, h, col)
    rect(x, y + r, w, h - 2 * r, col)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, col)


def line(x1, y1, x2, y2, w, col):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist / max(1.0, w * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, col)


def polyline(points, w, col):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0],
             points[i + 1][1], w, col)


def bezier(p0, p1, p2, p3, w, col, steps=60):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    polyline(pts, w, col)


def ellipse_outline(cx, cy, rx, ry, w, col, a0=0, a1=360):
    pts = []
    steps = max(24, int(abs(a1 - a0) / 3))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, w, col)


def rot_ellipse(cx, cy, rx, ry, deg, col):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    polygon(pts, col)


def rot_rect(cx, cy, w, h, deg, col):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)):
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    polygon(pts, col)


# Palette
INK = C("263238")
WALL = C("f3e5cf")
WALL_D = C("e8d3b5")
FLOOR = C("b07a4f")
FLOOR_D = C("96633c")
RUG = C("c8553d")
RUG_D = C("a8432f")
TEAL = C("1f7a7d")
TEAL_D = C("155e61")
TEAL_L = C("2f969a")
TEAL_XD = C("0f474a")
CREAM = C("fff6e5")
STUFF = C("ffffff")
STUFF_S = C("e3e8ea")
ORANGE = C("f59b3c")
ORANGE_D = C("d97b26")
ORANGE_L = C("ffc06e")
PINK = C("f6a5a5")
GOLD = C("f7c948")


def room():
    rect(0, 0, W, 740, WALL)
    rect(0, 740, W, H - 740, FLOOR)
    # subtle wall panels
    for x in (60, 340, 620, 900):
        rect(x, 40, 6, 660, WALL_D)
    rect(0, 724, W, 16, WALL_D)
    # floor planks
    for y in (790, 855, 925):
        rect(0, y, W, 5, FLOOR_D)
    for x, y in ((180, 745), (520, 795), (860, 745), (330, 860),
                 (700, 930), (90, 930)):
        rect(x, y, 5, 48, FLOOR_D)
    # picture frame, knocked crooked (more evidence)
    rot_rect(205, 185, 250, 185, -7, C("7a4a2b"))
    rot_rect(205, 185, 218, 153, -7, C("bfe3ea"))
    rot_ellipse(160, 150, 42, 42, -7, GOLD)          # sun in the picture
    polygon([(105, 245), (190, 165), (265, 245)], C("5b8c5a"))
    polygon([(195, 245), (270, 180), (330, 245)], C("47734a"))
    # window light patch on wall, right side
    polygon([(760, 60), (985, 60), (985, 330), (830, 430), (760, 330)],
            blend(WALL, C("fff3c4"), 0.55))
    # rug
    ellipse(480, 905, 470, 105, RUG_D)
    ellipse(480, 895, 455, 95, RUG)
    ellipse_outline(480, 895, 400, 76, 7, C("e8b04b"))
    ellipse_outline(480, 895, 330, 58, 5, C("e8b04b"))


def sofa():
    # shadow
    ellipse(385, 800, 345, 42, blend(FLOOR, INK, 0.35))
    # legs
    for x in (105, 640):
        polygon([(x, 745), (x + 34, 745), (x + 28, 812), (x + 6, 812)],
                C("6b4226"))
    # backrest
    rrect(78, 315, 615, 330, 55, TEAL_D)
    rrect(96, 332, 579, 300, 45, TEAL)
    # back cushions: left plump, right slumped
    rrect(128, 355, 255, 235, 42, TEAL_L)
    rrect(405, 372, 248, 218, 42, blend(TEAL, TEAL_L, 0.45))
    # button tufts
    for cx, cy in ((190, 425), (255, 425), (320, 425), (190, 505),
                   (255, 505), (320, 505)):
        ellipse(cx, cy, 9, 9, TEAL_D)
    # arms
    rrect(52, 470, 118, 300, 48, TEAL_D)
    rrect(64, 482, 94, 276, 40, TEAL)
    rrect(612, 470, 122, 300, 48, TEAL_D)
    rrect(624, 482, 98, 276, 40, TEAL)
    # seat base + cushions
    rrect(150, 640, 492, 118, 30, TEAL_D)
    rrect(158, 585, 238, 92, 30, TEAL_L)              # left seat cushion
    rrect(402, 592, 232, 85, 30, blend(TEAL, TEAL_L, 0.35))
    line(400, 600, 400, 665, 6, TEAL_D)
    # piping highlights
    ellipse_outline(111, 520, 44, 34, 7, TEAL_L, 180, 360)
    ellipse_outline(673, 520, 46, 34, 7, TEAL_L, 180, 360)


def slash(x, y, length, deg, width=17):
    """One claw tear: dark slit with white stuffing bulging out."""
    a = math.radians(deg)
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx
    pts = []
    for t, wob in ((0, 0), (0.3, width), (0.55, width * 0.55),
                   (0.8, width * 0.9), (1, 0)):
        pts.append((x + dx * length * t + nx * wob,
                    y + dy * length * t + ny * wob))
    for t, wob in ((0.8, -width * 0.7), (0.5, -width * 0.45),
                   (0.25, -width * 0.8)):
        pts.append((x + dx * length * t + nx * wob,
                    y + dy * length * t + ny * wob))
    polygon(pts, TEAL_XD)
    inner = [(x + dx * length * t + nx * w * 0.55,
              y + dy * length * t + ny * w * 0.55)
             for t, w in ((0.08, 0), (0.35, width), (0.6, width * 0.5),
                          (0.85, width * 0.8), (0.97, 0),
                          (0.7, -width * 0.6), (0.4, -width * 0.4))]
    polygon(inner, STUFF)
    for t in (0.3, 0.55, 0.78):                      # stuffing puffs
        cx, cy = x + dx * length * t, y + dy * length * t
        ellipse(cx, cy, width * 0.68, width * 0.55, STUFF)
        ellipse(cx - 4, cy + 5, width * 0.4, width * 0.3, STUFF_S)


def fur_tuft(x, y, s=1.0, deg=0):
    a = math.radians(deg)
    for off, ln, bend in ((-10, 24, -7), (0, 32, 5), (10, 24, 9)):
        x2 = x + (off * math.cos(a) - (-ln) * math.sin(a)) * s
        y2 = y + (off * math.sin(a) + (-ln) * math.cos(a)) * s
        mx = (x + x2) / 2 + bend * s * math.cos(a)
        my = (y + y2) / 2 + bend * s * math.sin(a)
        bezier((x, y), (mx, my), (mx, my), (x2, y2), 4.5 * s, ORANGE_L)
        bezier((x, y), (mx, my), (mx, my), (x2, y2), 2.2 * s, ORANGE)


def wreckage():
    # --- cat-shaped dent pressed into the right back cushion ---
    dent = blend(TEAL, INK, 0.38)
    ellipse(528, 512, 88, 66, dent)                   # curled body
    ellipse(462, 452, 44, 40, dent)                   # head
    polygon([(428, 432), (436, 398), (460, 424)], dent)   # ears
    polygon([(472, 420), (496, 394), (500, 430)], dent)
    bezier((600, 545), (655, 520), (640, 455), (588, 448), 26, dent)  # tail
    ellipse(528, 512, 88, 66, blend(dent, TEAL_L, 0.12))
    ellipse(462, 452, 44, 40, blend(dent, TEAL_L, 0.12))
    # orange fur left inside the dent
    for x, y, d in ((500, 500, 20), (545, 535, -30), (470, 455, 60),
                    (575, 490, 10), (520, 555, -60)):
        fur_tuft(x, y, 0.85, d)
    # --- claw slashes: right armrest shredded ---
    slash(648, 505, 95, 72, 19)
    slash(682, 498, 105, 76, 20)
    slash(714, 510, 88, 80, 17)
    # slashes across the right seat cushion
    slash(440, 612, 120, 24, 16)
    slash(455, 640, 105, 18, 15)
    # and one set on the left back cushion, for thoroughness
    slash(205, 390, 85, 58, 13)
    slash(238, 384, 80, 62, 12)
    # stuffing spilling from the arm onto the floor
    for cx, cy, r in ((698, 632, 27), (722, 662, 30), (700, 695, 33),
                      (730, 728, 30), (702, 762, 36), (742, 792, 30),
                      (685, 800, 27), (712, 828, 25), (648, 838, 22),
                      (768, 832, 21)):
        ellipse(cx, cy, r, r * 0.78, STUFF)
        ellipse(cx - r * 0.25, cy + r * 0.3, r * 0.55, r * 0.4, STUFF_S)
    # loose thread dangling from a tear
    bezier((700, 600), (735, 650), (690, 700), (720, 745), 5, CREAM)
    # --- toppled cushion on the floor, clawed side up ---
    ellipse(300, 872, 175, 30, blend(RUG, INK, 0.3))
    rot_rect(300, 825, 320, 130, -11, TEAL_D)
    rot_rect(300, 818, 300, 112, -11, TEAL_L)
    slash(215, 800, 110, 12, 15)
    slash(230, 838, 95, 8, 13)
    for x, y, d in ((360, 795, 40), (405, 835, -20), (180, 855, 70)):
        fur_tuft(x, y, 0.9, d)
    # fur everywhere: sofa, rug, drifting in the air
    for x, y, s, d in ((150, 600, 0.8, 30), (330, 620, 0.8, -40),
                       (620, 430, 0.7, 80), (105, 520, 0.75, -70),
                       (520, 880, 1.0, 15), (610, 905, 0.9, -35),
                       (430, 930, 0.9, 55), (120, 905, 0.85, -15),
                       (760, 330, 0.8, 120), (700, 250, 0.65, 150),
                       (820, 470, 0.7, 100), (655, 175, 0.55, 170)):
        fur_tuft(x, y, s, d)


def cat():
    cx = 858
    # soft shadow + halo glow first
    ellipse(cx, 888, 135, 30, blend(RUG, INK, 0.32))
    ellipse_outline(cx, 348, 78, 24, 26, blend(WALL, GOLD, 0.45))
    # tail curled around the front, stuffing caught on the tip
    bezier((945, 800), (985, 885), (820, 915), (748, 868), 46, ORANGE_D)
    bezier((945, 800), (985, 885), (820, 915), (748, 868), 36, ORANGE)
    for x, y in ((955, 855), (895, 892), (825, 900)):
        line(x - 12, y - 16, x + 10, y + 14, 11, ORANGE_D)
    ellipse(745, 862, 26, 20, STUFF)
    ellipse(738, 870, 15, 11, STUFF_S)
    # haunches and body
    ellipse(cx - 92, 800, 58, 82, ORANGE_D)
    ellipse(cx + 92, 800, 58, 82, ORANGE_D)
    ellipse(cx, 715, 112, 158, ORANGE_D)
    ellipse(cx, 710, 104, 150, ORANGE)
    ellipse(cx, 745, 62, 105, CREAM)                 # white chest/belly
    # side stripes
    for sx, sy in ((-1, 640), (-1, 695), (1, 640), (1, 695)):
        bezier((cx + sx * 100, sy), (cx + sx * 72, sy + 12),
               (cx + sx * 72, sy + 30), (cx + sx * 98, sy + 44),
               12, ORANGE_D)
    # front legs pressed together, paws side by side: peak innocence
    rrect(cx - 52, 700, 46, 158, 23, ORANGE)
    rrect(cx + 6, 700, 46, 158, 23, ORANGE)
    line(cx, 715, cx, 845, 5, ORANGE_D)
    ellipse(cx - 29, 862, 34, 24, ORANGE_L)
    ellipse(cx + 29, 862, 34, 24, ORANGE_L)
    for px_ in (cx - 40, cx - 18, cx + 18, cx + 40):
        line(px_, 848, px_, 866, 4, ORANGE_D)
    # damning: a puff of sofa stuffing stuck to the left paw
    ellipse(cx - 58, 845, 24, 18, STUFF)
    ellipse(cx - 66, 853, 13, 10, STUFF_S)
    # ears
    for sx in (-1, 1):
        polygon([(cx + sx * 108, 452), (cx + sx * 88, 340),
                 (cx + sx * 28, 408)], ORANGE_D)
        polygon([(cx + sx * 94, 440), (cx + sx * 82, 368),
                 (cx + sx * 42, 410)], PINK)
    # head
    ellipse(cx, 502, 122, 108, ORANGE_D)
    ellipse(cx, 498, 114, 101, ORANGE)
    ellipse(cx - 108, 540, 30, 44, ORANGE)            # cheek fluff
    ellipse(cx + 108, 540, 30, 44, ORANGE)
    # forehead stripes
    for dx in (-42, 0, 42):
        line(cx + dx, 408, cx + dx * 0.8, 448, 13, ORANGE_D)
    # white muzzle
    ellipse(cx, 562, 62, 44, CREAM)
    # huge innocent eyes, glistening, looking up at the viewer
    for sx in (-1, 1):
        ex = cx + sx * 50
        ellipse(ex, 505, 33, 42, STUFF)
        ellipse(ex, 510, 24, 33, C("3d7a44"))
        ellipse(ex, 512, 15, 25, INK)
        ellipse(ex - 8, 492, 9, 12, STUFF)
        ellipse(ex + 9, 528, 5, 7, STUFF)
        ellipse_outline(ex, 505, 33, 42, 6, INK, 185, 355)
        # raised worried-innocent brows
        bezier((ex - 30, 452), (ex - 10, 436), (ex + 16, 436),
               (ex + 30, 450), 7, ORANGE_D)
    # tiny nose and small w mouth
    polygon([(cx - 13, 548), (cx + 13, 548), (cx, 562)], C("e56b7f"))
    bezier((cx, 562), (cx - 4, 576), (cx - 20, 578), (cx - 26, 568),
           6, INK)
    bezier((cx, 562), (cx + 4, 576), (cx + 20, 578), (cx + 26, 568),
           6, INK)
    # blush
    ellipse(cx - 88, 552, 24, 13, blend(ORANGE, PINK, 0.65))
    ellipse(cx + 88, 552, 24, 13, blend(ORANGE, PINK, 0.65))
    # whiskers
    for sx in (-1, 1):
        for dy, tilt in ((-8, -14), (4, 0), (16, 14)):
            line(cx + sx * 55, 552 + dy, cx + sx * 140, 552 + dy + tilt,
                 4, C("ffffff"))
    # one last puff of stuffing perched between the ears
    ellipse(cx + 18, 392, 22, 16, STUFF)
    ellipse(cx + 8, 400, 12, 9, STUFF_S)
    # halo, floating serenely
    ellipse_outline(cx, 348, 78, 24, 13, GOLD)
    ellipse_outline(cx, 344, 78, 24, 5, C("ffe08a"), 180, 360)
    for x, y in ((cx - 128, 330), (cx + 128, 330), (cx - 105, 385),
                 (cx + 105, 385)):
        line(x - 11, y, x + 11, y, 5, GOLD)
        line(x, y - 11, x, y + 11, 5, GOLD)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (2 * y) * S * 3
        row1 = (2 * y + 1) * S * 3
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    room()
    sofa()
    wreckage()
    cat()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
