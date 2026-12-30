#!/usr/bin/env python3
"""One Image: The Cat Who Definitely Didn't Touch the Sofa.

Draws a single comic scene with Pillow: an orange cat sitting beside a
teal sofa, wearing its most innocent expression (huge eyes, tiny halo,
one paw raised in a sworn oath) while the sofa cushion behind it is
shredded with claw marks, torn open with stuffing spilling out, dented
in a perfect cat shape, and dusted with orange fur. A second cushion
lies toppled on the rug.

Rendered at 2x supersampling and downscaled to 1600x1200 so the big
shapes and strong contrast read instantly at thumbnail size.
"""

import argparse
import math
import os

from PIL import Image, ImageDraw

W, H = 1600, 1200
S = 2  # supersampling factor


def sc(box):
    """Scale a coordinate tuple from final size to supersampled size."""
    return tuple(v * S for v in box)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# Palette: warm cream room, deep teal sofa, loud orange cat.
WALL_TOP = (250, 231, 199)
WALL_BOT = (243, 205, 160)
FLOOR = (176, 116, 72)
FLOOR_DARK = (150, 94, 56)
RUG = (196, 74, 62)
RUG_RING = (232, 178, 120)
SOFA = (20, 110, 116)
SOFA_DARK = (13, 82, 90)
SOFA_LIGHT = (34, 138, 144)
CUSHION = (27, 126, 132)
STUFFING = (252, 244, 222)
CAT = (245, 141, 38)
CAT_DARK = (214, 106, 20)
CAT_CREAM = (255, 226, 188)
PINK = (244, 150, 155)
INK = (38, 30, 28)
GOLD = (250, 199, 64)
LAMP_SHADE = (255, 214, 120)
WOOD = (110, 70, 44)


def draw_background(d):
    # Warm wall with a soft vertical gradient.
    for y in range(0, 830, 4):
        t = y / 830
        d.rectangle(sc((0, y, W, y + 5)), fill=lerp(WALL_TOP, WALL_BOT, t))
    # Floor boards.
    d.rectangle(sc((0, 830, W, H)), fill=FLOOR)
    for i, y in enumerate(range(872, H, 64)):
        d.line(sc((0, y, W, y)), fill=FLOOR_DARK, width=4 * S)
    for x in range(120, W, 340):
        d.line(sc((x, 830, x - 90, H)), fill=FLOOR_DARK, width=3 * S)
    # Skirting board.
    d.rectangle(sc((0, 806, W, 834)), fill=(255, 248, 232))
    # Rug: big warm oval the action sits on.
    d.ellipse(sc((90, 900, 1530, 1190)), fill=RUG)
    d.ellipse(sc((170, 940, 1450, 1170)), outline=RUG_RING, width=10 * S)
    d.ellipse(sc((300, 985, 1320, 1145)), outline=RUG_RING, width=5 * S)


def draw_wall_decor(d):
    # Picture frame (a fish, naturally) high on the left wall.
    d.rounded_rectangle(sc((70, 70, 350, 295)), radius=14 * S, fill=WOOD)
    d.rectangle(sc((93, 93, 327, 272)), fill=(206, 233, 238))
    # Simple fish silhouette.
    d.ellipse(sc((130, 160, 262, 225)), fill=(240, 130, 60))
    d.polygon([sc((255, 192))[0:2], sc((300, 160))[0:2], sc((300, 228))[0:2]],
              fill=(214, 106, 20))
    d.ellipse(sc((155, 182, 174, 201)), fill=INK)
    for bx, by, br in ((125, 135, 9), (160, 118, 7), (292, 128, 8)):
        d.ellipse(sc((bx - br, by - br, bx + br, by + br)),
                  outline=(140, 190, 205), width=3 * S)
    # Round wall clock, stopped at the scene of the crime.
    d.ellipse(sc((1255, 95, 1435, 275)), fill=(255, 250, 240), outline=WOOD,
              width=12 * S)
    cx, cy = 1345, 185
    d.line(sc((cx, cy, cx, cy - 58)), fill=INK, width=9 * S)
    d.line(sc((cx, cy, cx + 44, cy + 22)), fill=INK, width=9 * S)
    d.ellipse(sc((cx - 10, cy - 10, cx + 10, cy + 10)), fill=RUG)


def draw_lamp(d):
    # Floor lamp on the far right, warm glow.
    for r, alpha in ((300, 26), (220, 34), (150, 44)):
        glow = Image.new("RGBA", (r * 2 * S, r * 2 * S), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse((0, 0, r * 2 * S, r * 2 * S), fill=(255, 214, 120, alpha))
        yield glow, (1470 - r, 300 - r)
    d.rectangle(sc((1462, 380, 1478, 905)), fill=WOOD)
    d.ellipse(sc((1408, 888, 1532, 922)), fill=WOOD)
    d.polygon([sc((1395, 395))[0:2], sc((1545, 395))[0:2],
               sc((1505, 255))[0:2], sc((1435, 255))[0:2]], fill=LAMP_SHADE,
              outline=(214, 160, 70))
    d.ellipse(sc((1448, 372, 1492, 412)), fill=(255, 238, 180))


def claw_marks(d, x, y, length=150, angle=18, color=(235, 250, 250), width=9):
    """A set of four parallel slash marks."""
    rad = math.radians(angle)
    dx, dy = math.sin(rad), math.cos(rad)
    px, py = math.cos(rad), -math.sin(rad)
    for i in range(4):
        ox, oy = px * (i - 1.5) * 30, py * (i - 1.5) * 30
        stagger = (i % 2) * 16
        x1, y1 = x + ox + dx * stagger, y + oy + dy * stagger
        x2, y2 = x1 + dx * length, y1 + dy * length
        # Slight curve via a mid point pushed sideways.
        mx, my = (x1 + x2) / 2 + px * 10, (y1 + y2) / 2 + py * 10
        d.line([sc((x1, y1))[0:2], sc((mx, my))[0:2], sc((x2, y2))[0:2]],
               fill=color, width=width * S, joint="curve")


def fur_tuft(d, x, y, size=34, flip=1):
    """A little orange tuft of shed fur: three spikes from one base."""
    for spread, hgt in ((-0.55, 0.75), (0.0, 1.0), (0.55, 0.8)):
        tip_x = x + spread * size * flip
        tip_y = y - hgt * size
        base_l = (x - 9 * flip, y)
        base_r = (x + 9 * flip, y)
        d.polygon([sc(base_l)[0:2], sc((tip_x, tip_y))[0:2], sc(base_r)[0:2]],
                  fill=CAT)
    d.ellipse(sc((x - 16, y - 8, x + 16, y + 10)), fill=CAT_DARK)


def stuffing_puff(d, x, y, r):
    for ox, oy, rr in ((0, 0, r), (-r * 0.7, r * 0.25, r * 0.65),
                       (r * 0.7, r * 0.2, r * 0.7), (0, -r * 0.45, r * 0.6)):
        d.ellipse(sc((x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr)),
                  fill=STUFFING, outline=(226, 208, 176), width=3 * S)


def draw_sofa(d):
    # Shadow under the sofa.
    d.ellipse(sc((430, 880, 1440, 965)), fill=(140, 60, 48))
    # Backrest.
    d.rounded_rectangle(sc((470, 330, 1390, 760)), radius=70 * S, fill=SOFA)
    d.rounded_rectangle(sc((470, 330, 1390, 430)), radius=70 * S, fill=SOFA_LIGHT)
    d.rectangle(sc((470, 395, 1390, 440)), fill=SOFA_LIGHT)
    # Seat base.
    d.rounded_rectangle(sc((450, 680, 1410, 900)), radius=45 * S, fill=SOFA_DARK)
    # Legs.
    for lx in (510, 1310):
        d.rectangle(sc((lx, 885, lx + 34, 945)), fill=WOOD)
    # Left seat cushion: suspiciously pristine.
    d.rounded_rectangle(sc((545, 620, 905, 790)), radius=42 * S, fill=CUSHION,
                        outline=SOFA_DARK, width=6 * S)
    # Right seat cushion: THE evidence.
    d.rounded_rectangle(sc((915, 620, 1335, 790)), radius=42 * S, fill=CUSHION,
                        outline=SOFA_DARK, width=6 * S)
    # Cat-shaped dent pressed into the right cushion: body + head + tail curve.
    d.ellipse(sc((975, 648, 1245, 768)), fill=SOFA_DARK)
    d.ellipse(sc((1010, 660, 1210, 752)), fill=(10, 68, 76))
    d.ellipse(sc((1150, 628, 1252, 712)), fill=SOFA_DARK)  # head dent
    for ex in (1172, 1218):  # ear dents
        d.polygon([sc((ex, 640))[0:2], sc((ex + 16, 606))[0:2],
                   sc((ex + 34, 642))[0:2]], fill=SOFA_DARK)
    d.arc(sc((940, 640, 1120, 800)), start=300, end=95, fill=SOFA_DARK,
          width=26 * S)  # tail groove
    # Torn slash across the dent, stuffing bursting out.
    d.polygon([sc((1005, 735))[0:2], sc((1150, 688))[0:2], sc((1265, 712))[0:2],
               sc((1140, 752))[0:2], sc((1030, 758))[0:2]], fill=(8, 52, 60))
    stuffing_puff(d, 1085, 715, 42)
    stuffing_puff(d, 1180, 725, 34)
    stuffing_puff(d, 1128, 688, 28)
    # Claw marks everywhere they shouldn't be.
    claw_marks(d, 985, 395, length=170, angle=22)
    claw_marks(d, 1225, 380, length=140, angle=-14)
    claw_marks(d, 600, 430, length=110, angle=16, width=8)
    claw_marks(d, 1290, 545, length=95, angle=28, width=8)
    # A flap of fabric peeled down the front of the right cushion.
    d.polygon([sc((1215, 768))[0:2], sc((1318, 758))[0:2], sc((1295, 858))[0:2],
               sc((1238, 838))[0:2]], fill=SOFA_LIGHT, outline=SOFA_DARK)
    claw_marks(d, 1252, 778, length=52, angle=8, width=6)
    # Armrests (drawn last so they frame the cushions).
    d.rounded_rectangle(sc((415, 500, 575, 905)), radius=60 * S, fill=SOFA)
    d.rounded_rectangle(sc((415, 500, 575, 590)), radius=60 * S, fill=SOFA_LIGHT)
    d.rounded_rectangle(sc((1285, 500, 1445, 905)), radius=60 * S, fill=SOFA)
    d.rounded_rectangle(sc((1285, 500, 1445, 590)), radius=60 * S, fill=SOFA_LIGHT)
    claw_marks(d, 452, 600, length=120, angle=12, width=8)
    claw_marks(d, 1362, 615, length=105, angle=-18, width=8)
    # Orange fur dusted over the whole crime scene.
    for fx, fy, fs, fl in ((700, 655, 30, 1), (830, 720, 26, -1),
                           (960, 640, 28, 1), (1280, 668, 30, -1),
                           (1080, 470, 26, 1), (760, 500, 24, -1),
                           (480, 585, 26, 1), (1380, 585, 26, -1),
                           (650, 765, 24, 1), (1200, 780, 24, -1)):
        fur_tuft(d, fx, fy, fs, fl)


def draw_toppled_cushion(d):
    """A throw cushion knocked onto the rug, clawed, stuffing escaping."""
    # Rotated cushion drawn on its own layer, then pasted tilted.
    layer = Image.new("RGBA", (460 * S, 360 * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle((30 * S, 30 * S, 430 * S, 330 * S), radius=55 * S,
                         fill=(224, 122, 74, 255), outline=(178, 88, 48, 255),
                         width=7 * S)
    ld.rounded_rectangle((70 * S, 70 * S, 390 * S, 290 * S), radius=40 * S,
                         outline=(240, 160, 105, 255), width=6 * S)
    # Slash + stuffing on the throw cushion too.
    ld.polygon([(150 * S, 250 * S), (300 * S, 130 * S), (345 * S, 165 * S),
                (205 * S, 285 * S)], fill=(120, 58, 34, 255))
    for ox, oy, rr in ((235, 200, 40), (185, 240, 30), (285, 165, 28)):
        ld.ellipse(((ox - rr) * S, (oy - rr) * S, (ox + rr) * S, (oy + rr) * S),
                   fill=STUFFING + (255,), outline=(226, 208, 176, 255),
                   width=3 * S)
    return layer.rotate(24, resample=Image.BICUBIC, expand=True)


def draw_cat(d):
    """The suspect. Sitting bolt upright beside the sofa, halo on,
    one paw raised in a solemn oath of innocence."""
    cx = 315  # cat centre x; sits left of the sofa, facing the viewer
    # Ground shadow.
    d.ellipse(sc((cx - 185, 1015, cx + 205, 1095)), fill=(140, 60, 48))
    # Tail curled around the side, tip twitching up.
    d.arc(sc((cx - 215, 820, cx + 60, 1075)), start=95, end=335, fill=CAT,
          width=52 * S)
    d.arc(sc((cx - 215, 820, cx + 60, 1075)), start=95, end=150, fill=CAT_DARK,
          width=52 * S)
    d.ellipse(sc((cx - 238, 838, cx - 168, 918)), fill=CAT_CREAM)
    # Body: a dignified pear.
    d.ellipse(sc((cx - 150, 640, cx + 150, 1060)), fill=CAT)
    d.ellipse(sc((cx - 88, 760, cx + 88, 1045)), fill=CAT_CREAM)  # belly
    # Body stripes.
    for sy in (700, 755, 810):
        d.arc(sc((cx - 148, sy - 60, cx - 40, sy + 60)), start=300, end=60,
              fill=CAT_DARK, width=13 * S)
        d.arc(sc((cx + 40, sy - 60, cx + 148, sy + 60)), start=120, end=240,
              fill=CAT_DARK, width=13 * S)
    # Front legs planted neatly together; one paw raised in oath.
    d.rounded_rectangle(sc((cx - 78, 880, cx - 8, 1052)), radius=34 * S, fill=CAT)
    d.ellipse(sc((cx - 92, 1018, cx + 6, 1072)), fill=CAT_CREAM)
    for tx in (-62, -38):
        d.line(sc((cx + tx, 1032, cx + tx, 1058)), fill=CAT_DARK, width=5 * S)
    # Raised paw (viewer's right): arm up, pink pads showing.
    d.line([sc((cx + 95, 800))[0:2], sc((cx + 200, 625))[0:2]], fill=CAT,
           width=64 * S)
    d.ellipse(sc((cx + 142, 535, cx + 262, 665)), fill=CAT)
    d.ellipse(sc((cx + 178, 588, cx + 226, 638)), fill=PINK)  # main pad
    for px, py in ((168, 565), (202, 550), (236, 565)):
        d.ellipse(sc((cx + px - 13, py - 13, cx + px + 13, py + 13)), fill=PINK)
    # Ears.
    d.polygon([sc((cx - 138, 520))[0:2], sc((cx - 128, 372))[0:2],
               sc((cx - 30, 452))[0:2]], fill=CAT)
    d.polygon([sc((cx + 138, 520))[0:2], sc((cx + 128, 372))[0:2],
               sc((cx + 30, 452))[0:2]], fill=CAT)
    d.polygon([sc((cx - 118, 492))[0:2], sc((cx - 112, 408))[0:2],
               sc((cx - 52, 456))[0:2]], fill=PINK)
    d.polygon([sc((cx + 118, 492))[0:2], sc((cx + 112, 408))[0:2],
               sc((cx + 52, 456))[0:2]], fill=PINK)
    # Head: big and round, built for pleading.
    d.ellipse(sc((cx - 168, 420, cx + 168, 730)), fill=CAT)
    d.ellipse(sc((cx - 105, 575, cx + 105, 725)), fill=CAT_CREAM)  # muzzle
    # Forehead stripes.
    for ox in (-58, 0, 58):
        d.line(sc((cx + ox, 438, cx + ox, 492)), fill=CAT_DARK, width=13 * S)
    # Cheek stripes.
    for side in (-1, 1):
        for i, oy in enumerate((560, 600)):
            d.line(sc((cx + side * 162, oy, cx + side * 118, oy + 14)),
                   fill=CAT_DARK, width=11 * S)
    # HUGE innocent eyes, gazing up and away from the evidence.
    for side in (-1, 1):
        ex = cx + side * 78
        d.ellipse(sc((ex - 52, 505, ex + 52, 625)), fill=(255, 255, 255))
        d.ellipse(sc((ex - 40, 515, ex + 40, 615)), fill=(52, 140, 90))
        d.ellipse(sc((ex - 27, 528, ex + 27, 602)), fill=INK)
        d.ellipse(sc((ex - 16, 532, ex + 8, 560)), fill=(255, 255, 255))
        d.ellipse(sc((ex + 8, 578, ex + 24, 594)), fill=(255, 255, 255))
        # Raised, pleading brows.
        d.arc(sc((ex - 55, 462, ex + 55, 530)), start=200, end=340, fill=INK,
              width=10 * S)
    # Tiny nose and a small, blameless mouth.
    d.polygon([sc((cx - 20, 632))[0:2], sc((cx + 20, 632))[0:2],
               sc((cx, 656))[0:2]], fill=(232, 105, 120))
    d.arc(sc((cx - 42, 640, cx + 2, 688)), start=20, end=160, fill=INK,
          width=7 * S)
    d.arc(sc((cx - 2, 640, cx + 42, 688)), start=20, end=160, fill=INK,
          width=7 * S)
    # Whiskers, perfectly still. Butter wouldn't melt.
    for side in (-1, 1):
        for i, (dy, tilt) in enumerate(((-6, -16), (14, 2), (34, 20))):
            d.line(sc((cx + side * 70, 640 + dy, cx + side * 215,
                       640 + dy + tilt)), fill=(255, 252, 245), width=6 * S)
    # The halo. Slightly crooked, but present. A dark-gold under-stroke
    # keeps it readable against the cream wall at thumbnail size, where
    # pale gold alone washes out and the innocence joke is lost.
    d.ellipse(sc((cx - 100, 306, cx + 104, 372)), outline=(176, 116, 18),
              width=26 * S)
    d.ellipse(sc((cx - 100, 306, cx + 104, 372)), outline=GOLD, width=18 * S)
    d.ellipse(sc((cx - 100, 306, cx + 104, 372)), outline=(255, 232, 150),
              width=6 * S)
    # A single incriminating tuft of sofa stuffing stuck to its ear.
    stuffing_puff(d, cx + 132, 392, 20)


def draw_scatter(d):
    """Loose stuffing and fur trailing from sofa to suspect."""
    for x, y, r in ((560, 960, 30), (700, 1010, 24), (860, 955, 34),
                    (1050, 1015, 26), (1240, 965, 30), (470, 1035, 20)):
        stuffing_puff(d, x, y, r)
    for fx, fy, fs, fl in ((620, 905, 26, 1), (940, 905, 24, -1),
                           (1150, 925, 26, 1), (520, 985, 22, -1),
                           (1350, 1020, 24, 1)):
        fur_tuft(d, fx, fy, fs, fl)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="/output/entry.png",
                        help="where to write the PNG (default /output/entry.png)")
    args = parser.parse_args()

    img = Image.new("RGB", (W * S, H * S), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")
    draw_background(d)
    draw_wall_decor(d)
    # Lamp glow layers go under the lamp itself.
    lamp_parts = list(draw_lamp(d))
    for glow, (gx, gy) in lamp_parts:
        img.paste(glow, (gx * S, gy * S), glow)
    d = ImageDraw.Draw(img, "RGBA")
    # Redraw lamp hardware over its own glow.
    d.rectangle(sc((1462, 380, 1478, 905)), fill=WOOD)
    d.ellipse(sc((1408, 888, 1532, 922)), fill=WOOD)
    d.polygon([sc((1395, 395))[0:2], sc((1545, 395))[0:2],
               sc((1505, 255))[0:2], sc((1435, 255))[0:2]], fill=LAMP_SHADE,
              outline=(214, 160, 70))
    d.ellipse(sc((1448, 372, 1492, 412)), fill=(255, 238, 180))

    draw_sofa(d)
    cushion = draw_toppled_cushion(d)
    cushion = cushion.resize((int(cushion.width * 0.8), int(cushion.height * 0.8)), Image.LANCZOS)
    img.paste(cushion, (985 * S, 815 * S), cushion)
    d = ImageDraw.Draw(img, "RGBA")
    draw_scatter(d)
    draw_cat(d)

    img = img.resize((W, H), Image.LANCZOS)
    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    img.save(args.output, "PNG")
    print(f"wrote {args.output} ({W}x{H})")


if __name__ == "__main__":
    main()
