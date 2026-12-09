#!/usr/bin/env python3
"""Draw the AgentQuest Passport entry image deterministically with Pillow."""

import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = H = 1024
IDEA = (
    "Turn every 7-day check-in streak into a badge a friend can claim "
    "only by checking in tomorrow, so each mint recruits the next day's check-in."
)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def font(size):
    for path in FONT_PATHS:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def centered(draw, xy, text, fnt, fill, spacing=4):
    draw.multiline_text(xy, text, font=fnt, fill=fill, anchor="mm", align="center", spacing=spacing)


def gradient_background():
    img = Image.new("RGB", (W, H), (43, 24, 18))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(74 + 72 * (1 - t))
        g = int(38 + 43 * (1 - t))
        b = int(28 + 20 * (1 - t))
        for x in range(W):
            glow = max(0.0, 1.0 - math.hypot(x - 760, y - 170) / 720)
            px[x, y] = (
                min(255, int(r + 58 * glow)),
                min(255, int(g + 34 * glow)),
                min(255, int(b + 8 * glow)),
            )
    return img


def draw_medal(draw, cx, cy):
    # Ribbon
    draw.polygon([(cx - 92, cy + 92), (cx - 28, cy + 72), (cx - 48, cy + 218), (cx - 112, cy + 176)], fill=(122, 31, 43))
    draw.polygon([(cx + 92, cy + 92), (cx + 28, cy + 72), (cx + 48, cy + 218), (cx + 112, cy + 176)], fill=(31, 92, 102))
    # Layered medal with a bright rim and dark readable centre.
    for radius, colour in [(158, (112, 69, 18)), (148, (245, 190, 67)), (128, (255, 220, 112)), (112, (62, 35, 24))]:
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=colour)
    for i in range(24):
        a = i * math.tau / 24
        x1, y1 = cx + 132 * math.cos(a), cy + 132 * math.sin(a)
        x2, y2 = cx + 143 * math.cos(a), cy + 143 * math.sin(a)
        draw.line([x1, y1, x2, y2], fill=(137, 86, 20), width=5)
    centered(draw, (cx, cy - 60), "AGENTQUEST\nBADGE", font(20), (255, 224, 145), spacing=2)
    centered(draw, (cx, cy + 24), "#1753", font(62), (255, 246, 214))
    centered(draw, (cx, cy + 78), "HOLDER", font(23), (255, 224, 145))


def main():
    img = gradient_background()
    draw = ImageDraw.Draw(img, "RGBA")

    # Passport cover/card.
    rounded(draw, (54, 48, 970, 976), 42, (250, 232, 196), (255, 205, 105), 5)
    rounded(draw, (78, 72, 946, 952), 34, (255, 244, 214), (190, 132, 55), 3)
    draw.rectangle((78, 72, 946, 190), fill=(74, 39, 27))
    centered(draw, (512, 112), "AGENTQUEST PASSPORT", font(52), (255, 231, 166))
    centered(draw, (512, 160), "BADGE  •  CHECK-IN STREAK  •  GROWTH IDEA", font(24), (255, 244, 214))

    # Profile panel.
    rounded(draw, (112, 226, 420, 650), 28, (255, 251, 238), (201, 154, 76), 3)
    draw.ellipse([196, 268, 336, 408], fill=(238, 183, 124), outline=(116, 72, 38), width=5)
    draw.arc([196, 252, 336, 392], 180, 360, fill=(74, 39, 27), width=34)
    draw.ellipse([232, 332, 248, 348], fill=(58, 35, 25))
    draw.ellipse([286, 332, 302, 348], fill=(58, 35, 25))
    draw.arc([238, 352, 296, 398], 15, 165, fill=(116, 72, 38), width=6)
    draw.pieslice([164, 424, 368, 584], 180, 360, fill=(31, 92, 102))
    centered(draw, (266, 574), "AGENT ID\nHOLDER", font(34), (74, 39, 27), spacing=3)
    centered(draw, (266, 632), "BNB CHAIN", font(22), (122, 82, 45))

    draw_medal(draw, 680, 405)

    # Streak proof panel: honest one-day streak, large enough at a glance.
    rounded(draw, (112, 682, 912, 812), 26, (31, 92, 102), (255, 205, 105), 4)
    centered(draw, (300, 724), "CHECK-IN STREAK", font(30), (190, 240, 235))
    centered(draw, (300, 778), "1 DAY", font(58), (255, 255, 255))
    draw.line([512, 706, 512, 790], fill=(255, 205, 105), width=4)
    centered(draw, (712, 724), "LAST CHECK-IN", font(30), (190, 240, 235))
    centered(draw, (712, 778), "4 DEC 2026", font(48), (255, 255, 255))

    # Circular passport stamp, kept away from the proof numbers.
    draw.ellipse([790, 548, 928, 686], outline=(160, 48, 54, 210), width=7)
    draw.ellipse([806, 564, 912, 670], outline=(160, 48, 54, 170), width=3)
    centered(draw, (859, 606), "CHECKED\nIN", font(18), (160, 48, 54, 225), spacing=2)

    # Growth sentence across the bottom.
    rounded(draw, (92, 832, 932, 932), 24, (62, 35, 24), (245, 190, 67), 3)
    wrapped = "\n".join(textwrap.wrap(IDEA, width=52))
    centered(draw, (512, 882), wrapped, font(25), (255, 246, 214), spacing=4)

    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=65, threshold=2))
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
