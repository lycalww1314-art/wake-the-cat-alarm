#!/usr/bin/env python3
"""World's worst alarm clock vs. an impossibly sleepy orange cat.

Pure-stdlib procedural cartoon. Writes /output/entry.png (1024x1024).
No text anywhere in the picture: the gag is a tiny frantic alarm clock
throwing every trick it has at a giant cat that will not wake up.
"""
import math
import os
import struct
import zlib

SS = 2                      # supersampling factor for smooth edges
W = H = 1024
CW, CH = W * SS, H * SS

# palette
INK = (43, 32, 48)
WALL = (126, 199, 196)
WALL_D = (102, 178, 178)
FLOOR = (240, 196, 140)
FLOOR_D = (222, 172, 112)
RUG = (238, 111, 111)
RUG_D = (214, 84, 92)
BED = (94, 124, 196)
BED_D = (72, 100, 168)
BLANKET = (255, 205, 92)
BLANKET_D = (242, 178, 64)
PILLOW = (255, 246, 230)
CAT = (247, 145, 49)
CAT_D = (224, 110, 30)
CAT_L = (255, 196, 120)
CREAM = (255, 232, 196)
PINK = (250, 150, 160)
RED = (226, 54, 64)
RED_D = (186, 36, 50)
FACE = (255, 250, 238)
GOLD = (255, 190, 60)
GOLD_D = (226, 152, 32)
TEAL = (36, 150, 160)
BLUE = (74, 160, 230)
WHITE = (255, 255, 255)
GREY = (150, 156, 170)


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def _span(self, y, x0, x1, col):
        if y < 0 or y >= CH:
            return
        x0 = max(0, int(x0))
        x1 = min(CW - 1, int(x1))
        if x1 < x0:
            return
        row = y * CW * 3
        seg = bytes(col) * (x1 - x0 + 1)
        self.px[row + x0 * 3: row + (x1 + 1) * 3] = seg

    def rect(self, x, y, w, h, col):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self._span(yy, x * SS, (x + w) * SS - 1, col)

    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        pts = []
        steps = 72
        ca, sa = math.cos(rot), math.sin(rot)
        for i in range(steps):
            t = 2 * math.pi * i / steps
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        self.polygon(pts, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def polygon(self, pts, col):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        y0, y1 = max(0, int(min(ys))), min(CH - 1, int(max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            nodes = []
            for i in range(n):
                x1, yy1 = pts[i]
                x2, yy2 = pts[(i + 1) % n]
                if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                    nodes.append(x1 + (yc - yy1) / (yy2 - yy1) * (x2 - x1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(y, nodes[i], nodes[i + 1], col)

    def line(self, x1, y1, x2, y2, wdt, col):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(2, int(dist * SS / max(1.0, wdt * SS * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, wdt / 2, col)

    def polyline(self, pts, wdt, col):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], wdt, col)

    def curve(self, p0, p1, p2, wdt, col):
        pts = []
        for i in range(41):
            t = i / 40
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            pts.append((x, y))
        self.polyline(pts, wdt, col)

    def arc(self, cx, cy, r, a0, a1, wdt, col):
        pts = []
        steps = max(8, int(abs(a1 - a0) * r / 6))
        for i in range(steps + 1):
            t = a0 + (a1 - a0) * i / steps
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        self.polyline(pts, wdt, col)

    def outline_ellipse(self, cx, cy, rx, ry, wdt, col, rot=0.0):
        pts = []
        ca, sa = math.cos(rot), math.sin(rot)
        for i in range(73):
            t = 2 * math.pi * i / 72
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        self.polyline(pts, wdt, col)


def room(c):
    c.rect(0, 0, W, 760, WALL)
    c.rect(0, 760, W, H - 760, FLOOR)
    for i in range(6):  # floor boards
        c.rect(0, 790 + i * 42, W, 5, FLOOR_D)
    # window with a smug morning sun, top right
    c.rect(742, 62, 220, 250, PILLOW)
    c.rect(758, 78, 188, 218, (168, 226, 250))
    c.circle(892, 140, 42, GOLD)
    for a in range(8):
        t = a * math.pi / 4
        c.line(892 + 52 * math.cos(t), 140 + 52 * math.sin(t),
               892 + 72 * math.cos(t), 140 + 72 * math.sin(t), 9, GOLD)
    c.ellipse(812, 250, 52, 24, WHITE)
    c.ellipse(856, 238, 44, 26, WHITE)
    c.rect(846, 78, 10, 218, PILLOW)
    c.rect(758, 180, 188, 10, PILLOW)
    # wall dots
    for x in range(60, 700, 92):
        for y in (90, 200):
            c.circle(x + (y % 3) * 14, y, 9, WALL_D)
    # rug
    c.ellipse(540, 922, 470, 86, RUG)
    c.ellipse(540, 922, 380, 62, RUG_D)
    c.ellipse(540, 922, 290, 44, RUG)


def bed(c):
    # headboard + mattress + blanket; the cat owns most of it
    c.rect(300, 330, 54, 470, (140, 92, 62))
    c.circle(327, 322, 34, (140, 92, 62))
    c.rect(300, 640, 724, 130, BED)
    c.rect(300, 640, 724, 26, BED_D)
    c.rect(330, 770, 40, 90, (110, 70, 48))
    c.rect(950, 770, 40, 90, (110, 70, 48))
    # pillow under the cat's head
    c.ellipse(520, 622, 215, 78, PILLOW, rot=-0.06)
    c.ellipse(520, 608, 192, 60, WHITE, rot=-0.06)


def cat(c):
    # giant orange cat sprawled on its back, utterly unbothered
    # tail curling off the bed edge, tip twitching in a dream
    c.curve((950, 700), (1010, 800), (930, 880), 44, CAT)
    c.curve((950, 700), (1010, 800), (930, 880), 44, CAT)
    for t in (0.55, 0.75, 0.92):
        x = (1 - t) ** 2 * 950 + 2 * (1 - t) * t * 1010 + t * t * 930
        y = (1 - t) ** 2 * 700 + 2 * (1 - t) * t * 800 + t * t * 880
        c.circle(x, y, 23, CAT_D)
    c.circle(930, 880, 24, CREAM)
    # body: one enormous belly
    c.ellipse(700, 600, 300, 185, CAT, rot=-0.05)
    c.ellipse(712, 632, 215, 132, CREAM, rot=-0.05)
    # stripes on the flank
    for i, x in enumerate((520, 585, 655)):
        c.arc(x, 478 + i * 8, 52, math.pi * 0.15, math.pi * 0.85, 17, CAT_D)
    # hind paw kicked up in the air, toes splayed
    c.line(880, 560, 955, 430, 74, CAT)
    c.ellipse(962, 412, 58, 66, CAT, rot=0.3)
    for dx, dy in ((-38, -52), (-4, -66), (32, -54)):
        c.circle(962 + dx, 412 + dy, 19, CAT)
        c.circle(962 + dx, 412 + dy, 9, PINK)
    c.ellipse(962, 428, 30, 34, PINK, rot=0.3)
    # front paw resting smugly on the belly
    c.curve((600, 520), (620, 575), (665, 600), 56, CAT)
    c.ellipse(678, 606, 54, 40, CAT, rot=0.35)
    for i in range(3):
        c.line(706 + i * 15, 592 + i * 11, 716 + i * 15, 612 + i * 11, 6, CAT_D)
    # head, sunk into the pillow
    c.ellipse(478, 520, 148, 122, CAT, rot=0.08)
    # ears: one up, one flopped flat over the noise side
    c.polygon([(382, 452), (356, 348), (448, 408)], CAT)
    c.polygon([(388, 438), (374, 376), (428, 410)], PINK)
    c.polygon([(540, 424), (640, 392), (592, 486)], CAT)
    c.polygon([(552, 434), (614, 414), (586, 466)], PINK)
    # forehead stripes
    for x in (452, 488, 524):
        c.line(x, 414, x - 4, 452, 13, CAT_D)
    # muzzle, blissful closed eyes, tiny tongue
    c.ellipse(470, 572, 86, 58, CREAM)
    c.arc(414, 512, 34, math.pi * 0.12, math.pi * 0.88, 10, INK)
    c.arc(536, 512, 34, math.pi * 0.12, math.pi * 0.88, 10, INK)
    c.polygon([(462, 548), (492, 548), (477, 566)], PINK)
    c.arc(456, 566, 22, math.pi * 0.05, math.pi * 0.75, 8, INK)
    c.arc(500, 566, 22, math.pi * 0.25, math.pi * 0.95, 8, INK)
    c.ellipse(478, 600, 20, 26, PINK)          # tongue lolling out
    c.line(478, 584, 478, 616, 5, RED_D)
    # whiskers, relaxed and droopy
    for dy in (-14, 2, 18):
        c.curve((398, 556 + dy), (330, 548 + dy * 2), (282, 578 + dy * 3), 6, WHITE)
        c.curve((548, 556 + dy), (614, 548 + dy * 2), (660, 578 + dy * 3), 6, WHITE)
    # snore puffs drifting up
    for x, y, r in ((588, 384, 15), (622, 322, 22), (664, 248, 31)):
        c.circle(x, y, r, WHITE)
        c.circle(x + r * 0.7, y + r * 0.35, r * 0.66, WHITE)
        c.circle(x - r * 0.65, y + r * 0.4, r * 0.6, WHITE)


def clock(c):
    """Tiny red alarm clock on a nightstand, giving it absolutely everything."""
    # nightstand
    c.rect(52, 700, 238, 26, (140, 92, 62))
    c.rect(70, 726, 202, 150, (168, 116, 78))
    c.rect(88, 746, 166, 52, (140, 92, 62))
    c.circle(171, 772, 11, GOLD)
    c.rect(82, 876, 26, 62, (110, 70, 48))
    c.rect(234, 876, 26, 62, (110, 70, 48))
    # a toppled mug and puddle: even the coffee gave up
    c.ellipse(96, 712, 42, 12, BLUE)
    c.polygon([(58, 676), (92, 676), (86, 706), (64, 706)], TEAL)
    c.arc(96, 690, 16, -1.2, 1.2, 8, TEAL)

    cx, cy, r = 172, 540, 112
    # ---- arms first (behind the body), each with a different weapon ----
    # 1. trumpet blasted straight at the cat's flopped ear
    c.curve((250, 500), (330, 470), (408, 452), 30, RED_D)
    c.polygon([(398, 430), (398, 478), (486, 516), (486, 392)], GOLD)
    c.ellipse(486, 454, 20, 64, GOLD_D)
    c.ellipse(486, 454, 11, 46, (150, 96, 20))
    c.rect(382, 440, 26, 28, GOLD_D)
    for i, rr in enumerate((34, 58, 84)):       # sound arcs bouncing off
        c.arc(500, 454, rr, -0.75, 0.75, 9, INK)
    # 2. big soft feather tickling the cat's nose
    c.curve((258, 580), (340, 640), (408, 618), 28, RED_D)
    c.ellipse(448, 566, 30, 74, (170, 225, 240), rot=0.62)
    c.ellipse(448, 566, 17, 58, WHITE, rot=0.62)
    c.curve((404, 622), (436, 576), (478, 512), 8, TEAL)
    for i in range(5):
        t = i / 4
        x, y = 424 + 40 * t, 592 - 62 * t
        c.line(x, y, x - 30, y - 6, 7, (170, 225, 240))
        c.line(x, y, x + 24, y - 18, 7, (170, 225, 240))
    # 3. bucket of water dumped over the cat's head (it just rolls off)
    c.curve((120, 448), (170, 300), (356, 282), 26, RED_D)
    c.polygon([(348, 232), (452, 232), (434, 330), (366, 330)], BLUE)
    c.rect(340, 218, 120, 26, (52, 128, 196))
    c.arc(400, 232, 54, math.pi, 2 * math.pi, 10, GREY)
    for x, y, ln in ((378, 352, 40), (404, 364, 54), (428, 348, 34),
                     (392, 434, 30), (420, 442, 26)):
        c.line(x, y, x - 6, y + ln, 11, BLUE)
        c.circle(x - 6, y + ln + 6, 9, BLUE)
    # 4. mallet banging a gong hung on the wall
    c.circle(104, 262, 74, GOLD)
    c.circle(104, 262, 56, GOLD_D)
    c.circle(104, 262, 28, GOLD)
    c.line(104, 188, 104, 150, 10, INK)
    c.circle(104, 142, 12, INK)
    for rr in (90, 112):
        c.arc(104, 262, rr, -0.9, 0.9, 8, INK)
    c.curve((84, 486), (36, 420), (58, 348), 28, RED_D)
    c.line(58, 348, 84, 300, 13, (140, 92, 62))
    c.circle(88, 292, 29, RED)
    # legs: one planted, one kicking in panic
    c.line(128, 638, 112, 696, 26, RED_D)
    c.ellipse(104, 702, 30, 14, INK)
    c.curve((216, 632), (262, 664), (252, 712), 26, RED_D)
    c.ellipse(250, 720, 30, 14, INK, rot=0.5)
    for i in range(3):                          # kick motion lines
        c.line(282, 668 + i * 26, 316, 660 + i * 26, 8, INK)
    # ---- body ----
    c.circle(cx, cy, r + 10, RED_D)
    c.circle(cx, cy, r, RED)
    c.circle(cx, cy, r - 24, FACE)
    # bells shaking themselves apart
    c.line(cx - 62, cy - 88, cx - 92, cy - 128, 18, GREY)
    c.line(cx + 62, cy - 88, cx + 92, cy - 128, 18, GREY)
    c.ellipse(cx - 104, cy - 142, 46, 34, GOLD, rot=-0.55)
    c.ellipse(cx + 104, cy - 142, 46, 34, GOLD, rot=0.55)
    c.circle(cx, cy - r - 16, 17, RED_D)        # hammer
    c.line(cx, cy - r + 4, cx, cy - r - 16, 12, GREY)
    for sx in (-1, 1):                          # ringing arcs
        for rr in (52, 78):
            c.arc(cx + sx * 104, cy - 142, rr,
                  -2.4 if sx < 0 else -0.75, -1.7 if sx < 0 else -0.05, 9, INK)
    # tick marks, no numbers
    for i in range(12):
        t = i * math.pi / 6
        big = i % 3 == 0
        c.line(cx + (r - 40) * math.cos(t), cy + (r - 40) * math.sin(t),
               cx + (r - (58 if big else 50)) * math.cos(t),
               cy + (r - (58 if big else 50)) * math.sin(t),
               11 if big else 7, INK)
    # exhausted face: spiral-ish half-mast eyes, screaming mouth
    for ex in (cx - 38, cx + 38):
        c.circle(ex, cy - 26, 21, WHITE)
        c.circle(ex + 4, cy - 20, 9, INK)
        c.arc(ex, cy - 30, 23, math.pi * 1.08, math.pi * 1.92, 10, RED_D)
    c.ellipse(cx, cy + 38, 27, 34, (120, 30, 44))
    c.ellipse(cx, cy + 56, 18, 15, PINK)
    c.rect(cx - 24, cy + 8, 48, 13, WHITE)      # gritted top teeth
    c.circle(cx, cy - 2, 9, RED_D)              # nose where the hands were
    # sweat flying everywhere
    for x, y, s in ((52, 420, 15), (96, 372, 12), (268, 392, 14),
                    (300, 470, 11), (44, 520, 12), (252, 640, 12)):
        c.polygon([(x, y - s * 1.7), (x - s, y + s * 0.6), (x + s, y + s * 0.6)], BLUE)
        c.circle(x, y + s * 0.55, s * 0.92, BLUE)


def save_png(c, path):
    raw = bytearray()
    px = c.px
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2)
            raw.append((px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2)
            raw.append((px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    c = Canvas()
    room(c)
    bed(c)
    cat(c)
    clock(c)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    size = save_png(c, out)
    print(f"wrote {out} {size} bytes")


if __name__ == "__main__":
    main()
