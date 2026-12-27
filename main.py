#!/usr/bin/env python3
"""One original square image: a tiny flour-dusted kitchen robot proudly
holding up a hilariously lopsided loaf of sourdough.

Deterministic, PIL-only drawing. No downloaded assets, no image model.
Renders a 1024x1024 RGB PNG to /output/entry.png (fallback ./entry.png).
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
S = 2  # supersample factor for smooth edges
random.seed(20261227)

# Palette
WALL = (250, 231, 199)
WALL_LOW = (244, 214, 172)
TILE = (238, 205, 164)
COUNTER = (166, 106, 66)
COUNTER_DARK = (132, 80, 48)
WOOD_LINE = (146, 90, 54)
TEAL = (84, 178, 172)
TEAL_DARK = (47, 128, 128)
TEAL_LIGHT = (151, 216, 208)
CREAM_METAL = (245, 240, 226)
INK = (58, 48, 44)
CRUST = (196, 116, 52)
CRUST_DARK = (156, 82, 38)
CRUST_LIGHT = (232, 164, 92)
CRUMB = (250, 226, 178)
FLOUR = (255, 252, 244)
CHEEK = (244, 150, 138)
RED = (214, 84, 72)
YELLOW = (250, 199, 84)


def sc(box):
    return [v * S for v in box]


def pts(points):
    return [(x * S, y * S) for x, y in points]


def chaikin(points, iterations=3):
    """Smooth a closed polygon so blobs look hand drawn, not faceted."""
    for _ in range(iterations):
        out = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            out.append((0.75 * x1 + 0.25 * x2, 0.75 * y1 + 0.25 * y2))
            out.append((0.25 * x1 + 0.75 * x2, 0.25 * y1 + 0.75 * y2))
        points = out
    return points


def blob(d, points, fill, outline=None, width=1):
    d.polygon(pts(chaikin(points)), fill=fill, outline=outline, width=width * S)


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)


def rrect(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(sc(box), radius=radius * S, fill=fill,
                        outline=outline, width=width * S)


def line(d, points, fill, width=1, joint="curve"):
    d.line(pts(points), fill=fill, width=width * S, joint=joint)


def arc(d, box, start, end, fill, width=1):
    d.arc(sc(box), start, end, fill=fill, width=width * S)


def draw_background(img):
    d = ImageDraw.Draw(img, "RGBA")
    # Warm wall with a soft vertical falloff.
    for y in range(H):
        t = y / H
        col = tuple(int(WALL[i] + (WALL_LOW[i] - WALL[i]) * t) for i in range(3))
        d.line([(0, y * S), (W * S, y * S)], fill=col, width=S)
    # Faint kitchen tiles.
    for x in range(64, W, 128):
        line(d, [(x, 0), (x, 860)], TILE + (120,), 3)
    for y in range(64, 860, 128):
        line(d, [(0, y), (W, y)], TILE + (120,), 3)
    # Big soft arch of light behind the hero.
    ellipse(d, [132, 40, 892, 900], fill=(255, 243, 214, 150))
    # Round window, upper left, with a sleepy sun.
    ellipse(d, [52, 66, 252, 266], fill=(190, 226, 224), outline=(150, 98, 62), width=12)
    ellipse(d, [96, 104, 176, 184], fill=YELLOW)
    line(d, [(152, 72), (152, 260)], (150, 98, 62), 8)
    line(d, [(58, 166), (246, 166)], (150, 98, 62), 8)
    # Shelf with jars, upper right.
    rrect(d, [742, 238, 986, 262], 8, fill=COUNTER_DARK)
    for jx, jw, jh, lid in [(762, 52, 78, RED), (830, 44, 60, TEAL_DARK),
                            (888, 58, 88, YELLOW)]:
        rrect(d, [jx, 238 - jh, jx + jw, 238], 12, fill=(255, 248, 232, 220),
              outline=(196, 160, 120), width=4)
        rrect(d, [jx - 3, 238 - jh - 16, jx + jw + 3, 238 - jh + 4], 8, fill=lid)
        ellipse(d, [jx + 8, 238 - jh + 22, jx + jw - 8, 230], fill=(236, 196, 138, 200))
    # Hanging utensils, right side.
    line(d, [(928, 330), (928, 430)], INK, 7)
    ellipse(d, [902, 428, 954, 492], outline=INK, width=7)
    line(d, [(968, 330), (968, 452)], INK, 7)
    rrect(d, [946, 450, 990, 520], 10, fill=(120, 120, 128))
    # Countertop the tiny robot stands on.
    d.rectangle(sc([0, 862, W, H]), fill=COUNTER)
    d.rectangle(sc([0, 862, W, 884]), fill=(190, 128, 80))
    for y in (916, 962):
        line(d, [(0, y), (W, y)], WOOD_LINE, 4)
    for x in range(90, W, 210):
        line(d, [(x, 890), (x + 120, 890)], WOOD_LINE, 3)


def draw_loaf(img):
    """The star: one huge, gloriously lopsided sourdough."""
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    blob(sd, [(250, 330), (430, 380), (650, 385), (800, 350), (760, 420),
              (520, 445), (300, 420)], (120, 70, 40, 90))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14 * S)))

    d = ImageDraw.Draw(img, "RGBA")
    # Main body: tall proud dome on the left, sad droopy tail on the right.
    body = [(212, 300), (218, 205), (300, 128), (440, 88), (575, 104),
            (672, 158), (748, 156), (824, 206), (858, 282), (838, 372),
            (762, 438), (696, 392), (600, 392), (452, 400), (322, 382),
            (238, 352)]
    blob(d, body, CRUST)
    # Golden belly light.
    blob(d, [(258, 300), (300, 190), (430, 128), (580, 140), (660, 205),
             (600, 300), (450, 348), (320, 340)], CRUST_LIGHT + (170,))
    # Droopy right end gets its own darker, heavier shading.
    blob(d, [(706, 196), (806, 222), (842, 306), (812, 398), (742, 424),
             (700, 350), (690, 252)], CRUST_DARK + (150,))
    # Crisp bottom edge.
    line(d, [(252, 352), (400, 392), (580, 388), (716, 396), (820, 356)],
         CRUST_DARK, 10)
    # Sourdough scoring: three pale slashes leaning with the loaf.
    for cx, cy, ang in [(360, 196, -24), (492, 168, -16), (612, 196, -6)]:
        slash = Image.new("RGBA", (220 * S, 90 * S), (0, 0, 0, 0))
        sld = ImageDraw.Draw(slash)
        sld.ellipse([8 * S, 30 * S, 212 * S, 62 * S], fill=CRUMB)
        sld.ellipse([30 * S, 38 * S, 190 * S, 56 * S], fill=(255, 240, 205))
        slash = slash.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(slash, (int((cx - 110) * S), int((cy - 45) * S)))
    d = ImageDraw.Draw(img, "RGBA")
    # A brave little ear of crust sticking up, plus flour dusting on top.
    blob(d, [(452, 108), (500, 52), (540, 66), (522, 116), (478, 126)],
         CRUST_DARK)
    for _ in range(90):
        x = random.gauss(470, 190)
        y = random.gauss(150, 46)
        r = random.uniform(3, 11)
        if 215 < x < 845 and 80 < y < 300:
            ellipse(d, [x - r, y - r * 0.6, x + r, y + r * 0.6],
                    fill=FLOUR + (random.randint(90, 200),))
    # Steam curls, one shaped almost like a heart.
    for cx, top in [(350, 44), (560, 30), (720, 66)]:
        wave = [(cx + 26 * math.sin(t / 34.0), top + t) for t in range(0, 92, 6)]
        line(d, wave, (255, 255, 255, 190), 9)


def draw_robot(img):
    d = ImageDraw.Draw(img, "RGBA")
    # Soft shadow on the counter.
    ellipse(d, [322, 884, 706, 934], fill=(110, 62, 34, 110))

    # Legs buckling under the weight, big round feet.
    line(d, [(452, 800), (420, 856)], TEAL_DARK, 34)
    line(d, [(578, 800), (614, 856)], TEAL_DARK, 34)
    ellipse(d, [356, 850, 486, 906], fill=RED, outline=INK, width=6)
    ellipse(d, [552, 850, 682, 906], fill=RED, outline=INK, width=6)
    ellipse(d, [380, 858, 440, 878], fill=(238, 130, 116))

    # Arms raised high, gripping the loaf from underneath.
    line(d, [(404, 640), (318, 520), (300, 398)], TEAL, 46)
    line(d, [(624, 640), (714, 530), (724, 404)], TEAL, 46)
    line(d, [(404, 640), (318, 520), (300, 398)], TEAL_DARK, 46)
    # redraw thinner bright core so arms read as metal, not outline
    line(d, [(404, 640), (318, 520), (300, 398)], TEAL, 34)
    line(d, [(624, 640), (714, 530), (724, 404)], TEAL, 34)
    # Mitten hands squished flat under the crust.
    ellipse(d, [248, 352, 356, 424], fill=CREAM_METAL, outline=INK, width=6)
    ellipse(d, [672, 360, 780, 432], fill=CREAM_METAL, outline=INK, width=6)
    for fx in (282, 312):
        line(d, [(fx, 362), (fx, 398)], INK, 5)
    for fx in (706, 736):
        line(d, [(fx, 370), (fx, 406)], INK, 5)

    # Body: round teal belly with a cream apron panel.
    blob(d, [(398, 596), (630, 596), (668, 700), (648, 822), (560, 852),
             (462, 852), (380, 822), (360, 700)], TEAL, outline=INK, width=6)
    blob(d, [(440, 640), (588, 640), (606, 740), (580, 824), (448, 824),
             (422, 740)], CREAM_METAL)
    # Apron pocket and a glowing heart light.
    rrect(d, [468, 752, 560, 818], 16, outline=TEAL_DARK, width=6)
    heart = [(514, 736), (486, 706), (466, 716), (466, 742), (514, 776),
             (562, 742), (562, 716), (542, 706)]
    blob(d, heart, RED)
    ellipse(d, [488, 716, 508, 732], fill=(255, 170, 158))
    # Rivets and a waist dial.
    for rx, ry in [(404, 660), (624, 660), (404, 792), (624, 792)]:
        ellipse(d, [rx - 9, ry - 9, rx + 9, ry + 9], fill=YELLOW, outline=INK, width=4)
    ellipse(d, [492, 612, 536, 656], fill=YELLOW, outline=INK, width=5)
    line(d, [(514, 634), (528, 620)], INK, 6)

    # Neck rings.
    rrect(d, [476, 566, 552, 606], 12, fill=TEAL_DARK)
    line(d, [(482, 586), (546, 586)], TEAL_LIGHT, 6)

    # Head: big rounded square, cream face screen.
    rrect(d, [340, 356, 688, 584], 86, fill=TEAL, outline=INK, width=7)
    rrect(d, [374, 390, 654, 552], 64, fill=CREAM_METAL)
    # Ear dials.
    ellipse(d, [306, 442, 366, 522], fill=YELLOW, outline=INK, width=6)
    ellipse(d, [662, 442, 722, 522], fill=YELLOW, outline=INK, width=6)
    ellipse(d, [326, 466, 346, 498], fill=RED)
    ellipse(d, [682, 466, 702, 498], fill=RED)
    # Antenna with a cherry on top.
    line(d, [(610, 362), (646, 300)], INK, 9)
    ellipse(d, [622, 262, 676, 316], fill=RED, outline=INK, width=5)
    ellipse(d, [636, 274, 654, 290], fill=(255, 190, 178))

    # Eyes looking up at the loaf, full of pride.
    for ex in (452, 576):
        ellipse(d, [ex - 42, 428, ex + 42, 512], fill=(255, 255, 255),
                outline=INK, width=6)
        ellipse(d, [ex - 24, 434, ex + 24, 486], fill=INK)
        ellipse(d, [ex - 14, 440, ex + 4, 458], fill=(255, 255, 255))
        ellipse(d, [ex + 8, 462, ex + 18, 474], fill=(255, 255, 255))
    # Raised happy brows.
    arc(d, [404, 392, 500, 448], 200, 330, INK, 9)
    arc(d, [528, 392, 624, 448], 210, 340, INK, 9)
    # Open delighted smile with a little tongue.
    blob(d, [(466, 502), (562, 502), (548, 548), (514, 560), (480, 548)], INK)
    blob(d, [(490, 534), (538, 534), (530, 554), (498, 554)], (240, 130, 140))
    # Rosy cheeks.
    ellipse(d, [392, 492, 452, 528], fill=CHEEK + (190,))
    ellipse(d, [576, 492, 636, 528], fill=CHEEK + (190,))


def draw_chef_hat(img):
    """A chef hat knocked sideways by the effort, perched on one corner."""
    hat = Image.new("RGBA", (360 * S, 300 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(hat)
    for box in [(60, 92, 190, 212), (130, 52, 262, 192), (196, 96, 318, 216)]:
        d.ellipse(sc(box), fill=FLOUR, outline=(205, 192, 172), width=5 * S)
    d.rounded_rectangle(sc([78, 188, 300, 252]), radius=22 * S, fill=FLOUR,
                        outline=(205, 192, 172), width=5 * S)
    for x in (128, 178, 228):
        d.line(pts([(x, 198), (x, 242)]), fill=(222, 210, 192), width=6 * S)
    hat = hat.rotate(24, resample=Image.BICUBIC, expand=True)
    # Keep it small and perched on the corner so both eyes stay visible.
    hat = hat.resize((int(hat.width * 0.62), int(hat.height * 0.62)),
                     Image.LANCZOS)
    img.alpha_composite(hat, (int(258 * S), int(232 * S)))


def draw_flour_chaos(img):
    """Flour everywhere: on the robot, in the air, spilled on the counter."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Dusting settled on head, shoulders, belly and feet.
    zones = [(514, 372, 150, 26), (420, 620, 90, 40), (610, 630, 90, 40),
             (514, 668, 130, 44), (420, 862, 64, 14), (618, 862, 64, 14),
             (300, 386, 60, 30), (726, 394, 60, 30)]
    for cx, cy, rx, ry in zones:
        for _ in range(30):
            x = random.gauss(cx, rx / 2.2)
            y = random.gauss(cy, ry / 2.2)
            r = random.uniform(4, 17)
            ellipse(d, [x - r, y - r * 0.62, x + r, y + r * 0.62],
                    fill=FLOUR + (random.randint(120, 235),))
    # A small flour handprint smear on the forehead corner.
    for dx, dy, r in [(0, 0, 17), (-20, -16, 8), (-6, -24, 8),
                      (10, -23, 8), (23, -13, 7)]:
        ellipse(d, [612 + dx - r, 420 + dy - r, 612 + dx + r, 420 + dy + r],
                fill=FLOUR + (200,))
    # Puffs still hanging in the air around the loaf.
    for cx, cy, r in [(196, 356, 44), (842, 330, 50), (250, 470, 34),
                      (792, 486, 38), (150, 250, 30), (884, 220, 34)]:
        for _ in range(14):
            x = random.gauss(cx, r / 1.8)
            y = random.gauss(cy, r / 2.4)
            rr = random.uniform(10, 30)
            ellipse(d, [x - rr, y - rr * 0.7, x + rr, y + rr * 0.7],
                    fill=FLOUR + (random.randint(70, 150),))
    # Spilled flour drifts and tiny footprints on the counter.
    for cx, cy, rx in [(250, 902, 150), (790, 912, 170), (514, 930, 190)]:
        for _ in range(40):
            x = random.gauss(cx, rx / 2.0)
            y = random.gauss(cy, 13)
            r = random.uniform(6, 24)
            ellipse(d, [x - r, y - r * 0.4, x + r, y + r * 0.4],
                    fill=FLOUR + (random.randint(110, 220),))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1.2 * S)))

    d = ImageDraw.Draw(img, "RGBA")
    # Tipped flour sack, right side, still spilling.
    blob(d, [(806, 800), (906, 786), (946, 852), (920, 918), (820, 922),
             (786, 862)], (238, 220, 190), outline=(176, 142, 104), width=6)
    ellipse(d, [812, 776, 922, 830], fill=FLOUR, outline=(176, 142, 104), width=6)
    blob(d, [(856, 846), (884, 846), (884, 874), (856, 874)], RED)
    # Rolling pin abandoned on the left.
    pin = Image.new("RGBA", (330 * S, 110 * S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin)
    pd.rounded_rectangle(sc([70, 22, 260, 88]), radius=30 * S, fill=(222, 176, 120),
                         outline=(160, 110, 66), width=5 * S)
    pd.rounded_rectangle(sc([14, 40, 78, 70]), radius=14 * S, fill=RED)
    pd.rounded_rectangle(sc([252, 40, 316, 70]), radius=14 * S, fill=RED)
    for _ in range(26):
        x = random.uniform(84, 246)
        y = random.uniform(30, 80)
        r = random.uniform(4, 13)
        pd.ellipse(sc([x - r, y - r * 0.6, x + r, y + r * 0.6]),
                   fill=FLOUR + (200,))
    pin = pin.rotate(-14, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(pin, (int(28 * S), int(884 * S)))
    # Sparkles of pure pride.
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, r in [(168, 430, 26), (868, 452, 30), (884, 140, 22),
                      (120, 620, 20), (906, 640, 24)]:
        star = [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
                (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
                (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
                (cx - r * 0.28, cy - r * 0.28)]
        d.polygon(pts(star), fill=YELLOW + (235,))


def render():
    img = Image.new("RGBA", (W * S, H * S), WALL + (255,))
    draw_background(img)
    draw_robot(img)
    draw_loaf(img)  # loaf overlaps the raised hands, as if truly held
    # Redraw fingertips over the crust so the grip reads clearly.
    d = ImageDraw.Draw(img, "RGBA")
    for fx in (272, 302, 332):
        ellipse(d, [fx - 17, 338, fx + 17, 392], fill=CREAM_METAL,
                outline=INK, width=5)
    for fx in (692, 722, 752):
        ellipse(d, [fx - 17, 346, fx + 17, 400], fill=CREAM_METAL,
                outline=INK, width=5)
    draw_chef_hat(img)
    draw_flour_chaos(img)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    return out


def self_check(img, path):
    assert img.size == (1024, 1024), img.size
    assert img.mode == "RGB", img.mode
    size = os.path.getsize(path)
    assert size <= 1024 * 1024, size
    colors = img.getcolors(maxcolors=1 << 22)
    assert colors and len(colors) > 500, "image looks blank"
    print(f"self_check ok: {path} {img.size} {img.mode} {size} bytes "
          f"{len(colors)} colors")


def main():
    img = render()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        img.save(path, optimize=True)
    except OSError:
        path = "./entry.png"
        img.save(path, optimize=True)
    self_check(img, path)


if __name__ == "__main__":
    main()
