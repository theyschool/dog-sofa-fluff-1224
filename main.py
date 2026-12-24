#!/usr/bin/env python3
"""Draw a golden retriever sitting proudly in exploded sofa-cushion fluff.

The whole picture is rendered procedurally with Pillow at twice the final
size and down-sampled, so the entry is deterministic and self-contained.
Output: /output/entry.png (1024x1024), or ./entry.png when run locally
with --local.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersampling factor
W = H = 1024


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


# palette
WALL = (246, 224, 186)
WALL_LOW = (233, 201, 155)
FLOOR = (146, 96, 62)
FLOOR_D = (122, 78, 49)
RUG = (178, 62, 58)
RUG_D = (150, 48, 48)
SOFA = (38, 112, 116)
SOFA_D = (27, 84, 90)
SOFA_L = (58, 138, 140)
GOLD = (222, 158, 74)
GOLD_D = (190, 122, 48)
GOLD_DD = (158, 96, 36)
CREAM = (252, 231, 190)
CREAM_D = (240, 210, 155)
FLUFF = (255, 252, 244)
FLUFF_SH = (226, 216, 198)
INK = (58, 38, 28)
RED = (190, 48, 44)


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), WALL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, b, fill, outline=None, width=1):
        self.d.ellipse(box(*b), fill=fill, outline=outline,
                       width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def rrect(self, b, rad, fill, outline=None, width=1):
        self.d.rounded_rectangle(box(*b), radius=sc(rad), fill=fill,
                                 outline=outline,
                                 width=sc(width) if outline else 1)

    def poly(self, seq, fill, outline=None, width=1):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline, width=sc(width),
                        joint="curve")

    def line(self, seq, fill, width=3):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
        for x, y in (seq[0], seq[-1]):
            self.circle(x, y, width / 2, fill)

    def arc(self, b, a0, a1, fill, width=3):
        self.d.arc(box(*b), a0, a1, fill=fill, width=sc(width))

    def fluff(self, cx, cy, r, rng, shade=True):
        """One cloud of cushion stuffing: overlapping soft lobes."""
        lobes = []
        for _ in range(9):
            ang = rng.uniform(0, math.tau)
            dist = rng.uniform(0, r * 0.55)
            lobes.append((cx + math.cos(ang) * dist,
                          cy + math.sin(ang) * dist * 0.72,
                          r * rng.uniform(0.38, 0.62)))
        if shade:
            for x, y, rr in lobes:
                self.circle(x, y + rr * 0.22, rr, FLUFF_SH)
        for x, y, rr in lobes:
            self.circle(x, y, rr, FLUFF)
        # a few curl strokes so it reads as stuffing, not snow
        for x, y, rr in lobes[:4]:
            self.arc((x - rr * 0.5, y - rr * 0.35, x + rr * 0.5, y + rr * 0.45),
                     rng.uniform(0, 160), rng.uniform(200, 340),
                     (214, 202, 180), 2.2)


def draw_room(c, rng):
    d = c.d
    # wall + wainscot + floor
    d.rectangle(box(0, 0, W, 700), fill=WALL)
    d.rectangle(box(0, 612, W, 700), fill=WALL_LOW)
    d.rectangle(box(0, 700, W, H), fill=FLOOR)
    for x in range(-80, W + 80, 128):  # floor boards in perspective
        c.line([(x, 700), (x - 60, H)], FLOOR_D, 3)
    c.line([(0, 700), (W, 700)], FLOOR_D, 5)
    # soft window light from the left
    c.poly([(0, 0), (430, 0), (760, 700), (0, 700)], (255, 240, 200, 52))
    # crooked picture of a cushion, knocked sideways by the blast
    c.poly([(96, 84), (300, 60), (322, 240), (118, 268)], (120, 78, 44))
    c.poly([(116, 102), (284, 82), (302, 224), (134, 246)], (250, 240, 214))
    c.poly([(168, 128), (248, 116), (258, 196), (178, 210)], SOFA)
    c.circle(214, 162, 9, SOFA_D)
    # rug
    c.ellipse((70, 760, 954, 1010), RUG)
    c.ellipse((120, 786, 904, 984), RUG_D)
    c.ellipse((168, 808, 856, 960), RUG)


def draw_sofa(c, rng):
    # shadow
    c.ellipse((96, 690, 928, 790), (90, 55, 35, 90))
    # backrest
    c.rrect((128, 300, 896, 640), 70, SOFA)
    c.rrect((128, 300, 896, 400), 70, SOFA_L)
    # back cushions: left one burst open, right one merely dented
    c.rrect((168, 340, 500, 590), 46, SOFA_D)
    c.rrect((524, 340, 856, 590), 46, SOFA_D)
    c.rrect((544, 360, 836, 570), 40, SOFA)
    for x in (620, 690, 760):
        c.circle(x, 462, 10, SOFA_D)
    # the tear: jagged hole in the left cushion with stuffing erupting
    tear = [(210, 420), (268, 386), (300, 436), (356, 398), (386, 458),
            (446, 436), (452, 506), (398, 522), (410, 570), (330, 556),
            (300, 596), (252, 548), (206, 566), (222, 498), (182, 478)]
    c.poly(tear, (24, 52, 56))
    for (x, y, r) in [(268, 462, 62), (352, 452, 70), (318, 522, 58),
                      (414, 496, 46), (228, 516, 44)]:
        c.fluff(x, y, r, rng)
    # seat cushions + base
    c.rrect((150, 576, 512, 700), 34, SOFA_L)
    c.rrect((512, 576, 874, 700), 34, SOFA)
    c.rrect((128, 668, 896, 742), 26, SOFA_D)
    # arms
    c.rrect((92, 452, 226, 730), 58, SOFA)
    c.rrect((798, 452, 932, 730), 58, SOFA)
    c.ellipse((104, 440, 216, 540), SOFA_L)
    c.ellipse((810, 440, 922, 540), SOFA_L)
    # a sprung spring poking out of the wreckage
    spring = [(452 + (18 if i % 2 else -18), 560 - i * 13) for i in range(7)]
    c.line(spring, (120, 124, 130), 6)
    # burst trail: stuffing still arcing out of the tear toward the dog
    for (x, y, r) in [(300, 356, 34), (384, 322, 26), (452, 356, 20),
                      (238, 306, 22), (330, 640, 40), (706, 646, 36)]:
        c.fluff(x, y, r, rng, shade=False)


def draw_tail(c):
    # feathery tail sweeping out to the right, mid-wag
    c.poly([(640, 800), (790, 760), (896, 806), (900, 852), (770, 872),
            (652, 856)], GOLD_D)
    c.poly([(660, 812), (786, 786), (872, 822), (770, 848), (664, 842)], GOLD)
    for i in range(5):
        x = 700 + i * 42
        c.line([(x, 852), (x + 26, 818)], GOLD_DD, 4)


def draw_dog(c, rng):
    # haunches
    c.ellipse((300, 668, 520, 918), GOLD)
    c.ellipse((504, 668, 724, 918), GOLD)
    c.ellipse((322, 706, 486, 900), GOLD_D)
    c.ellipse((538, 706, 702, 900), GOLD_D)
    # hind paws poking out sideways
    c.ellipse((272, 862, 420, 932), GOLD)
    c.ellipse((604, 862, 752, 932), GOLD)
    for x in (318, 356, 668, 706):
        c.line([(x, 884), (x, 916)], GOLD_DD, 4)
    # torso, chest thrown out with pride
    c.poly([(392, 520), (632, 520), (676, 820), (348, 820)], GOLD)
    c.ellipse((392, 500, 632, 700), GOLD)
    c.ellipse((428, 540, 596, 830), CREAM)          # cream chest bib
    for i in range(5):                               # soft chest feathering
        y = 612 + i * 42
        c.arc((472, y, 552, y + 44), 25, 155, (246, 222, 174), 4)
    # front legs, straight as table legs: a very good boy pose.
    # Outlined and set wide apart so they read against the cream chest.
    for x0 in (408, 556):
        c.rrect((x0, 688, x0 + 60, 896), 28, GOLD, outline=GOLD_DD, width=4)
        c.ellipse((x0 - 14, 866, x0 + 74, 930), CREAM,
                  outline=GOLD_DD, width=4)              # paw
        for dx in (16, 44):
            c.line([(x0 + dx, 886), (x0 + dx, 916)], GOLD_DD, 4)
    # ears first, behind the skull: long, darker, wavy, rounded ends
    for side in (-1, 1):
        cx = 512 + side * 132
        c.ellipse((cx - 58, 282, cx + 58, 580), GOLD_D)
        c.ellipse((cx - 44, 300, cx + 40, 548), (202, 136, 58))
        for i in range(4):
            y = 356 + i * 52
            c.arc((cx - 40, y, cx + 44, y + 56), 10, 170, GOLD_DD, 4)
    # skull, chin held high
    c.ellipse((382, 238, 642, 520), GOLD)
    c.ellipse((402, 252, 622, 420), (232, 172, 92))
    # cheek ruffs
    for side in (-1, 1):
        cx = 512 + side * 118
        c.poly([(cx, 420), (cx + side * 52, 500), (cx - side * 10, 512),
                (cx - side * 38, 452)], GOLD)
    # muzzle
    c.ellipse((438, 398, 586, 522), CREAM)
    c.ellipse((470, 388, 554, 452), (70, 46, 40))        # nose
    c.ellipse((488, 398, 522, 420), (128, 96, 88))       # nose shine
    c.line([(512, 448), (512, 478)], INK, 5)
    # the smug, innocent mouth: a small satisfied curve, one corner up
    c.arc((452, 438, 512, 506), 20, 105, INK, 6)
    c.arc((512, 438, 578, 500), 55, 150, INK, 6)
    # eyes glancing pointedly AWAY from the wrecked cushion (to his left)
    for cx in (452, 572):
        c.ellipse((cx - 34, 330, cx + 34, 392), (255, 255, 255))
        c.circle(cx + 15, 356, 17, (84, 52, 30))         # iris, looking away
        c.circle(cx + 15, 356, 9, (30, 20, 16))
        c.circle(cx + 20, 349, 4, (255, 255, 255))
        c.arc((cx - 36, 326, cx + 36, 394), 185, 345, INK, 6)  # upper lid
    # raised innocent brows
    c.arc((414, 292, 492, 340), 200, 330, GOLD_DD, 8)
    c.arc((532, 292, 610, 340), 210, 340, GOLD_DD, 8)
    # collar + tag: a curved band following the neck, not a bow tie
    c.poly([(428, 506), (596, 506), (606, 540), (512, 566), (418, 540)], RED)
    c.arc((428, 492, 596, 566), 18, 162, (150, 34, 32), 5)
    c.circle(512, 578, 22, (240, 190, 70), outline=(196, 146, 40), width=4)
    c.circle(512, 572, 6, (196, 146, 40))
    # evidence he has not noticed: fluff wig + a tuft on his nose
    c.fluff(470, 238, 52, rng)
    c.fluff(548, 226, 44, rng)
    c.fluff(520, 414, 20, rng, shade=False)
    # a slightly tilted halo, because he is an angel, obviously
    halo = Image.new("RGBA", (sc(240), sc(90)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([sc(14), sc(22), sc(226), sc(68)], outline=(250, 205, 80, 255),
               width=sc(13))
    halo = halo.rotate(9, resample=Image.BICUBIC, expand=True)
    c.img.paste(halo, (sc(512) - halo.width // 2, sc(118)), halo)
    c.d = ImageDraw.Draw(c.img, "RGBA")


def draw_fluff_field(c, rng):
    # drifts of stuffing across the rug and floor
    # kept low and to the sides so both front paws stay visible in the drift
    piles = [(168, 902, 74), (322, 962, 82), (512, 980, 88), (702, 964, 80),
             (858, 902, 72), (118, 800, 50), (908, 794, 52), (238, 842, 46),
             (788, 844, 48)]
    for x, y, r in piles:
        c.fluff(x, y, r, rng)
    # airborne bits, still settling
    for _ in range(26):
        x = rng.uniform(90, 934)
        y = rng.uniform(150, 760)
        if 360 < x < 664 and 200 < y < 560:
            continue  # keep his face clear
        c.fluff(x, y, rng.uniform(13, 30), rng, shade=False)
    # torn cushion fabric scraps
    for (x, y, a) in [(226, 930, 20), (812, 942, -14), (668, 884, 30)]:
        scrap = Image.new("RGBA", (sc(112), sc(82)), (0, 0, 0, 0))
        sd = ImageDraw.Draw(scrap)
        sd.polygon(pts([(6, 46), (40, 12), (72, 30), (106, 16), (96, 58),
                        (56, 74), (22, 66)]), fill=SOFA)
        sd.line(pts([(22, 56), (56, 34), (90, 48)]), fill=SOFA_D, width=sc(5))
        scrap = scrap.rotate(a, resample=Image.BICUBIC, expand=True)
        c.img.paste(scrap, (sc(x) - scrap.width // 2, sc(y) - scrap.height // 2),
                    scrap)
    c.d = ImageDraw.Draw(c.img, "RGBA")


def draw_speech(c):
    # speech bubble: the entire defence, delivered with a straight face
    c.rrect((612, 60, 976, 198), 46, (255, 255, 255), outline=INK, width=5)
    c.poly([(676, 188), (626, 262), (736, 196)], (255, 255, 255))
    c.line([(676, 188), (626, 262)], INK, 5)
    c.line([(626, 262), (736, 196)], INK, 5)
    try:
        font = ImageFont.load_default(size=sc(44))
    except TypeError:
        font = ImageFont.load_default()
    text = "...what cushion?"
    bbox = c.d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    c.d.text((sc(798) - tw // 2 - bbox[0], sc(131) - th // 2 - bbox[1]),
             text, font=font, fill=INK)


def render():
    rng = random.Random(20261224)
    c = Canvas()
    draw_room(c, rng)
    draw_sofa(c, rng)
    draw_tail(c)
    draw_dog(c, rng)
    draw_fluff_field(c, rng)
    # one last tuft stuck to a front paw
    c.fluff(452, 910, 30, rng, shade=False)
    draw_speech(c)
    img = c.img.resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    return img


def main():
    img = render()
    if "--local" in sys.argv:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    else:
        os.makedirs("/output", exist_ok=True)
        out = "/output/entry.png"
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.width}x{img.height} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
