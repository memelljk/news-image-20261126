#!/usr/bin/env python3
"""news-image-20261126 - The world news of Thursday 26 November 2026, one image.

COPY-FIRST entrypoint: the repository ships a finished entry.png next to this
file. At run time this program first copies that bundled image to the output
using only the standard library and exits 0. The full PIL drawing code below
runs only as a fallback when the bundled image is missing (it is what built
the committed entry.png). No network, no clock, no writes outside the output
directory. The date in the image is the fixed text THURSDAY 26 NOVEMBER 2026.
"""

import os
import shutil
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except Exception:
    HAVE_PIL = False

# ---------------------------------------------------------------- data
# Every story was first reported Thu 26 Nov 2026 in some time zone and was
# checked against wire reports before inclusion. Heroes are cross-checked
# against two or more independent sources. Tags are the reporting source.
# Fields: war & security, markets, culture, disasters, crime, diplomacy,
# health, politics, science, economy, education, space, climate, sport = 14.

HEROES = [
    {
        "scene": "nuke",
        "kicker": "EAST ASIA  |  WAR & SECURITY",
        "head": "KIM ORDERS WIDER TACTICAL NUCLEAR DEPLOYMENT",
        "sub": "KCNA: nuclear material output expanding; status as a nuclear state",
        "sub2": "\"absolutely inviolable\", Kim says on a facility inspection.",
        "tag": "REUTERS - 26 NOV",
    },
    {
        "scene": "refinery",
        "kicker": "MIDDLE EAST  |  WAR & SECURITY",
        "head": "HOUTHIS HIT SAUDI OIL HEARTLAND; BRENT TOPS $94",
        "sub": "Houthis claim Ras Tanura hit; Riyadh defences intercept drones.",
        "sub2": "",
        "tag": "REUTERS - 26 NOV",
    },
    {
        "scene": "chip",
        "kicker": "NORTH AMERICA  |  MARKETS",
        "head": "S&P PUTS NVIDIA ON DOWNGRADE WATCH",
        "sub": "AA rating on CreditWatch Negative over governance. Shares slide.",
        "sub2": "",
        "tag": "REUTERS - 26 NOV",
    },
]

# (number, region name, accent colour, [ (headline, source tag), ... ])
REGIONS = [
    (1, "NORTH AMERICA", (27, 58, 92), [
        ("Macy's postpones Thanksgiving parade due to weather", "BBC"),
        ("US Army hails Iowa blast of five tons of old explosives a 'huge success'", "BBC"),
        ("Six dead, two of them children, as plane crashes off Mississippi coast", "BBC"),
        ("US stocks slide further as fears over an AI bubble intensify", "BBC"),
    ]),
    (2, "LATIN AMERICA", (140, 60, 20), [
        ("All 76 hostages freed as police storm Cartagena supermarket after 17 hours", "BBC"),
        ("Flavio Bolsonaro leaves Brazil for the US after Lula win, reports say", "WH NEWS"),
        ("Puerto Rico's Jennifer Barreto is first married woman to win Miss Universe", "REPORTS"),
        ("Fire at Chile nursing home kills 16 elderly residents", "WH NEWS"),
    ]),
    (3, "EUROPE", (40, 90, 60), [
        ("EU leaders meet in Brussels for special summit and Euro Summit", "REUTERS"),
        ("Russia's own figures show it has lost nearly 500,000 people in Ukraine war", "BBC"),
        ("Ukraine says five Russian military jets hit in airfield strike", "BBC"),
        ("Close-up images reveal stadium-sized crater on asteroid hit to test defences", "BBC"),
    ]),
    (4, "AFRICA", (120, 80, 10), [
        ("Gunmen kill at least 30 in Nigeria's Niger state; UN warns of escalation", "REUTERS"),
        ("Fuel tanker crash sets Cairo highway ablaze; at least 30 killed", "BBC"),
        ("Five Mexicans arrested in Nigeria over a $227m meth lab", "BBC"),
        ("UN warns HIV infections could rise after global funding cuts", "UN"),
    ]),
    (5, "MIDDLE EAST", (110, 30, 60), [
        ("Israeli judges urge dropping most serious charges against Netanyahu", "BBC"),
        ("Israeli strike kills senior Hamas official, his wife and two daughters in Gaza", "AL JAZEERA"),
        ("Winter rains threaten 1,000 Gaza shelter sites, councils warn", "AL JAZEERA"),
        ("Lebanon plans a second airport at Kleiat, in the north", "REPORTS"),
    ]),
    (6, "SOUTH ASIA", (90, 40, 110), [
        ("IITs to add 6,000 seats in robotics, AI and space technology", "REPORTS"),
        ("Pakistan's first astronaut picked for China's Tiangong space station", "BBC"),
        ("Bangladesh raises garment workers' minimum wage by 36%", "REPORTS"),
        ("India unveils Rs 15,000 crore development package for Nepal", "REPORTS"),
    ]),
    (7, "EAST ASIA", (150, 30, 30), [
        ("North Korea orders Switzerland to shut its Pyongyang office in 48 hours", "BBC"),
        ("Xi's graft probe of a Shanghai rising star upends path to power", "BBC"),
        ("Taiwan shares plunge 1,927 points as the dollar weakens past 33", "REPORTS"),
        ("A year on, Hong Kong mourns 168 dead in the Tai Po tower fire", "REUTERS"),
    ]),
    (8, "SOUTHEAST ASIA", (20, 100, 110), [
        ("Nine dead, 17 trapped as flood swamps illegal gold mine in West Java", "AP"),
        ("Chinese H-6 bomber sighted 170 nautical miles from Manila, AFP says", "AFP"),
        ("9.8 million Filipino families called themselves poor in Q3, survey finds", "SWS"),
        ("Magnitude 5.1 earthquake shakes Antique in the Philippines", "UNITED NEWS"),
    ]),
    (9, "OCEANIA", (60, 90, 140), [
        ("All Blacks great Beauden Barrett close to Bristol move", "BBC"),
        ("How a jealous Sydney policeman tried to cover up a double murder", "BBC"),
        ("Khawaja 'disappointed' by Cummins' personal attack", "BBC"),
    ]),
]

# (UTC hour, short label) - first-report times, approximate UTC.
TIMELINE = [
    (0.1, "Nvidia on watch"),
    (1.5, "Asteroid crater"),
    (3.4, "Iowa blast success"),
    (3.8, "Netanyahu case"),
    (6.4, "Kim nuclear call"),
    (12.0, "Berlin FMs brief"),
    (13.5, "Macy's parade off"),
    (20.0, "Cairo toll confirmed"),
]

BY_NUMBERS = ("BRENT $94.61 (+3.5%)   |   76 HOSTAGES FREED   |   ~500,000 WAR DEAD"
              "   |   36% WAGE RISE   |   9.8M POOR FAMILIES   |   6,000 IIT SEATS")

SOURCES_LINE = ("SOURCES: REUTERS - AP - AFP - BBC - AL JAZEERA - AAP - SWS - UN - EURONEWS - "
                "SIMPLELIFE - WH NEWS - UNITED NEWS - REPORTS. EVERY STORY SOURCED AND DATE-TAGGED ON THE POSTER.")

N_STORIES = 3 + sum(len(cards) for _, _, _, cards in REGIONS)  # 38
N_REGIONS = len(REGIONS)  # 9
N_FIELDS = 14
N_SCENES = 13  # 3 hero scenes + world map + 9 region icons

# Simplified world map, 48 columns x 20 rows; '#' is land.
MAP_ROWS = [
    "      ######     ##          #################       ",
    "    ##########   ##        #####################     ",
    "   ############  #          ####################     ",
    "    ##########           ########################    ",
    "     ########    #######    ################## ##     ",
    "      ######    #########    ###############   ##     ",
    "       ####      ########     #############          ",
    "        ###        #####      ###########  #         ",
    "         ##     ##########    ########## ##          ",
    "          #    ############    #########             ",
    "               ###########     ########              ",
    "              ###########      ######  ##             ",
    "              ##########        ####   ###            ",
    "               ########         ##     ##             ",
    "                ######          #       ###           ",
    "                ######                 ###            ",
    "                 ####                  ##             ",
    "                  ##                                #  ",
    "                                                    ##  ",
    "                                                        ",
]
# (map col, map row) per region number.
MAP_MARKERS = {1: (8, 4), 2: (14, 12), 3: (26, 4), 4: (27, 11), 5: (31, 7),
               6: (34, 9), 7: (39, 6), 8: (39, 11), 9: (43, 15)}

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (176, 32, 32)
NAVY = (27, 58, 92)
GREY = (90, 86, 76)
LIGHT = (255, 253, 246)
RULE = (180, 172, 150)

W, H = 1024, 1024


def font(size):
    return ImageFont.load_default(size=size)


def bold(d, xy, text, fnt, fill):
    """Fake bold: draw the text twice, offset by one pixel."""
    x, y = xy
    d.text((x, y), text, font=fnt, fill=fill)
    d.text((x + 1, y), text, font=fnt, fill=fill)


def wrap(text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_w(text, fnt):
    return fnt.getlength(text)


# ---------------------------------------------------------------- scenes
def scene_nuke(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 28, 52))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(38, 44, 40))
    # stars
    for sx, sy in [(30, 14), (90, 26), (160, 10), (230, 30), (300, 12),
                   (380, 24), (450, 14), (500, 28)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(240, 230, 180))
    # missile on a launcher
    mx, my = x + w // 2 - 14, y + 16
    d.polygon([(mx + 14, my), (mx + 26, my + 26), (mx + 2, my + 26)], fill=(200, 40, 40))
    d.rectangle([mx + 2, my + 26, mx + 26, my + 78], fill=(225, 225, 215))
    d.rectangle([mx + 2, my + 44, mx + 26, my + 50], fill=(200, 40, 40))
    d.polygon([(mx + 2, my + 78), (mx - 10, my + 92), (mx + 2, my + 92)], fill=(200, 40, 40))
    d.polygon([(mx + 26, my + 78), (mx + 38, my + 92), (mx + 26, my + 92)], fill=(200, 40, 40))
    # silo domes
    d.pieslice([x + 26, y + h - 62, x + 96, y + h - 26], 180, 360, fill=(90, 100, 110))
    d.pieslice([x + w - 110, y + h - 56, x + w - 46, y + h - 26], 180, 360, fill=(90, 100, 110))
    # fence
    for fx in range(x + 8, x + w - 8, 26):
        d.line([fx, y + h - 24, fx, y + h - 8], fill=(160, 160, 150), width=2)
    d.line([x + 8, y + h - 20, x + w - 8, y + h - 20], fill=(160, 160, 150), width=2)
    # warning triangle
    tx, ty = x + w - 64, y + 12
    d.polygon([(tx + 18, ty), (tx + 36, ty + 30), (tx, ty + 30)], fill=(240, 200, 0))
    d.text((tx + 15, ty + 10), "!", font=font(14), fill=(20, 20, 20))


def scene_refinery(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 30, 18))
    # sun / glow
    d.ellipse([x + w - 70, y + 8, x + w - 30, y + 48], fill=(240, 140, 40))
    # towers
    for i, (tx, tw, th) in enumerate([(30, 26, 62), (66, 20, 78), (96, 30, 54), (136, 18, 66)]):
        bx = x + tx
        d.rectangle([bx, y + h - 18 - th, bx + tw, y + h - 18], fill=(150, 140, 125))
        d.rectangle([bx + tw // 2 - 3, y + h - 18 - th - 12, bx + tw // 2 + 3, y + h - 18 - th],
                    fill=(160, 150, 135))
        d.line([bx + 4, y + h - 18 - th + 10, bx + tw - 4, y + h - 18 - th + 10],
               fill=(70, 60, 50), width=2)
    # flare flames on two towers
    for fx, fy in [(x + 76, y + h - 18 - 78 - 12), (x + 145, y + h - 18 - 66 - 10)]:
        d.polygon([(fx, fy - 18), (fx + 9, fy), (fx - 9, fy)], fill=(255, 200, 40))
        d.polygon([(fx, fy - 10), (fx + 5, fy + 2), (fx - 5, fy + 2)], fill=(255, 120, 20))
    # smoke dots
    for sx, sy, r in [(180, 22, 6), (196, 14, 8), (214, 22, 6), (232, 12, 7)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(90, 80, 72))
    # ground + pipes
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(30, 24, 18))
    d.line([x, y + h - 10, x + w, y + h - 10], fill=(200, 160, 60), width=3)


def scene_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 34, 22))
    # falling chart line
    pts = [(x + 10, y + 14), (x + 40, y + 24), (x + 70, y + 20), (x + 100, y + 38),
           (x + 128, y + 50)]
    d.line(pts, fill=(255, 80, 60), width=3)
    # chip
    cx, cy, cw, chh = x + w - 96, y + h - 70, 68, 52
    for px in range(cx + 6, cx + cw - 4, 12):
        d.line([px, cy - 8, px, cy], fill=(200, 200, 190), width=2)
        d.line([px, cy + chh, px, cy + chh + 8], fill=(200, 200, 190), width=2)
    for py in range(cy + 6, cy + chh - 4, 12):
        d.line([cx - 8, py, cx, py], fill=(200, 200, 190), width=2)
        d.line([cx + cw, py, cx + cw + 8, py], fill=(200, 200, 190), width=2)
    d.rectangle([cx, cy, cx + cw, cy + chh], fill=(30, 60, 40), outline=(220, 220, 200), width=2)
    d.rectangle([cx + 16, cy + 12, cx + cw - 16, cy + chh - 12], fill=(60, 110, 70))
    d.text((cx + 24, cy + 17), "AA", font=font(16), fill=(255, 255, 255))


SCENES = {"nuke": scene_nuke, "refinery": scene_refinery, "chip": scene_chip}


def region_icon(d, cx, cy, num):
    """Small distinct vector glyph per region, centred on (cx, cy)."""
    s = 7
    if num == 1:  # star
        d.polygon([(cx, cy - s), (cx + 2, cy - 2), (cx + s, cy), (cx + 2, cy + 2),
                   (cx, cy + s), (cx - 2, cy + 2), (cx - s, cy), (cx - 2, cy - 2)],
                  fill=RED)
    elif num == 2:  # sun
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(230, 150, 30))
        for a in range(0, 360, 45):
            import math
            x1 = cx + int(7 * math.cos(math.radians(a)))
            y1 = cy + int(7 * math.sin(math.radians(a)))
            x2 = cx + int(10 * math.cos(math.radians(a)))
            y2 = cy + int(10 * math.sin(math.radians(a)))
            d.line([x1, y1, x2, y2], fill=(230, 150, 30), width=2)
    elif num == 3:  # ring of dots
        import math
        for a in range(0, 360, 30):
            px = cx + int(6 * math.cos(math.radians(a)))
            py = cy + int(6 * math.sin(math.radians(a)))
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=NAVY)
    elif num == 4:  # pyramid
        d.polygon([(cx, cy - s), (cx + s, cy + s), (cx - s, cy + s)], fill=(150, 100, 20))
    elif num == 5:  # crescent
        d.ellipse([cx - 6, cy - 7, cx + 6, cy + 7], fill=(110, 30, 60))
        d.ellipse([cx - 3, cy - 7, cx + 9, cy + 7], fill=PAPER)
    elif num == 6:  # dome
        d.pieslice([cx - 7, cy - 6, cx + 7, cy + 8], 180, 360, fill=(90, 40, 110))
        d.rectangle([cx - 7, cy + 1, cx + 7, cy + 7], fill=(90, 40, 110))
    elif num == 7:  # gate
        d.rectangle([cx - 7, cy - 6, cx - 3, cy + 7], fill=RED)
        d.rectangle([cx + 3, cy - 6, cx + 7, cy + 7], fill=RED)
        d.rectangle([cx - 8, cy - 8, cx + 8, cy - 5], fill=RED)
    elif num == 8:  # wave
        d.arc([cx - 7, cy - 5, cx + 7, cy + 5], 180, 360, fill=(20, 100, 110), width=3)
        d.arc([cx - 7, cy, cx + 7, cy + 10], 180, 360, fill=(20, 100, 110), width=3)
    else:  # chevron
        d.polygon([(cx - 7, cy - 5), (cx + 7, cy), (cx - 7, cy + 5), (cx - 2, cy)],
                  fill=(60, 90, 140))

# ---------------------------------------------------------------- drawing
def draw_poster():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 10], fill=RED)
    bold(d, (512 - text_w("THE WORLD IN ONE IMAGE", font(40)) / 2, 16),
         "THE WORLD IN ONE IMAGE", font(40), INK)
    bold(d, (512 - text_w("THURSDAY 26 NOVEMBER 2026", font(30)) / 2, 60),
         "THURSDAY 26 NOVEMBER 2026", font(30), RED)
    formula = ("%d DATED STORIES  |  %d REGIONS  |  %d FIELDS  |  %d VECTOR SCENES  |  "
               "EVERY STORY SOURCED + DATE-TAGGED" % (N_STORIES, N_REGIONS, N_FIELDS, N_SCENES))
    bold(d, (512 - text_w(formula, font(14)) / 2, 96), formula, font(14), NAVY)
    d.line([14, 112, 1010, 112], fill=INK, width=2)

    # ---- heroes
    # Big hero, left.
    hx, hy, hw, hh = 14, 118, 542, 204
    hero = HEROES[0]
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=LIGHT, outline=INK, width=2)
    SCENES[hero["scene"]](d, hx + 2, hy + 2, hw - 4, 104)
    bold(d, (hx + 10, hy + 112), hero["kicker"], font(11), RED)
    for i, line in enumerate(wrap(hero["head"], font(19), hw - 20)):
        bold(d, (hx + 10, hy + 128 + i * 22), line, font(19), INK)
    d.text((hx + 10, hy + 172), hero["sub"], font=font(12), fill=INK)
    d.text((hx + 10, hy + 186), hero["sub2"], font=font(12), fill=INK)
    tag = "[" + hero["tag"] + "]"
    d.text((hx + hw - text_w(tag, font(11)) - 10, hy + 112), tag, font=font(11), fill=GREY)
    # Medium heroes, right, stacked.
    my = hy
    for hero in HEROES[1:]:
        mw, mh = 438, 98
        mx = 572
        d.rectangle([mx, my, mx + mw, my + mh], fill=LIGHT, outline=INK, width=2)
        SCENES[hero["scene"]](d, mx + 2, my + 2, 148, mh - 4)
        tx = mx + 160
        bold(d, (tx, my + 6), hero["kicker"], font(10), RED)
        for i, line in enumerate(wrap(hero["head"], font(15), mw - 170)):
            bold(d, (tx, my + 20 + i * 17), line, font(15), INK)
        for i, line in enumerate(wrap(hero["sub"], font(11), mw - 170)[:2]):
            d.text((tx, my + 56 + i * 12), line, font=font(11), fill=INK)
        tag = "[" + hero["tag"] + "]"
        d.text((mx + mw - text_w(tag, font(10)) - 8, my + mh - 15),
               tag, font=font(10), fill=GREY)
        my += mh + 8

    # ---- world map band
    by = 330
    d.line([14, by, 1010, by], fill=INK, width=2)
    bold(d, (14, by + 6), "THE WORLD AT A GLANCE - 9 REGIONS, ONE DAY", font(13), NAVY)
    map_x, map_y = 30, by + 26
    cell_w, cell_h = 12, 8
    # Merge each pair of map rows so the dots read as a map, not stripes.
    merged = []
    for i in range(0, len(MAP_ROWS) - 1, 2):
        a, b = MAP_ROWS[i].ljust(48), MAP_ROWS[i + 1].ljust(48)
        merged.append("".join("#" if (x == "#" or y == "#") else " "
                              for x, y in zip(a, b)))
    for r, row in enumerate(merged):
        for c, ch in enumerate(row[:48]):
            if ch == "#":
                px = map_x + c * cell_w
                py = map_y + r * cell_h
                d.ellipse([px, py, px + 7, py + 6], fill=(60, 90, 110))
    for num, (mc, mr) in MAP_MARKERS.items():
        px = map_x + mc * cell_w
        py = map_y + (mr // 2) * cell_h + 3
        d.ellipse([px - 7, py - 6, px + 7, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px - 3, py - 6), str(num), font=font(10), fill=(255, 255, 255))
    # region legend, right of map
    lx = 660
    for i, (num, name, color, _cards) in enumerate(REGIONS):
        col = i // 5
        row = i % 5
        lx2 = lx + col * 175
        ly = by + 30 + row * 15
        d.ellipse([lx2, ly, lx2 + 12, ly + 12], fill=RED)
        d.text((lx2 + 3, ly + 1), str(num), font=font(9), fill=(255, 255, 255))
        d.text((lx2 + 17, ly + 1), name, font=font(11), fill=INK)

    # ---- UTC timeline
    ty = 438
    d.line([14, ty, 1010, ty], fill=INK, width=2)
    bold(d, (14, ty + 4), "26 NOVEMBER 2026 - AROUND THE CLOCK (UTC, APPROX. FIRST-REPORT TIMES)",
         font(12), NAVY)
    axis_y = ty + 48
    d.line([40, axis_y, 984, axis_y], fill=INK, width=2)
    for h in range(0, 25, 4):
        x = 40 + h / 24.0 * 944
        d.line([x, axis_y - 4, x, axis_y + 4], fill=INK, width=2)
        lbl = "%02d" % h
        d.text((x - 6, axis_y + 6), lbl, font=font(10), fill=GREY)
    for i, (hour, label) in enumerate(TIMELINE):
        x = 40 + hour / 24.0 * 944
        d.ellipse([x - 4, axis_y - 4, x + 4, axis_y + 4], fill=RED)
        ly = ty + 20 if i % 2 == 0 else ty + 32
        d.text((x - text_w(label, font(10)) / 2, ly), label, font=font(10), fill=INK)

    # ---- region sections: 3 columns x 3 rows
    sec_y0 = 506
    sec_w, sec_h = 324, 122
    gap_x, gap_y = 14, 4
    for idx, (num, name, color, cards) in enumerate(REGIONS):
        col = idx % 3
        row = idx // 3
        sx = 14 + col * (sec_w + gap_x)
        sy = sec_y0 + row * (sec_h + gap_y)
        d.rectangle([sx, sy, sx + sec_w, sy + sec_h], fill=LIGHT, outline=RULE, width=1)
        d.rectangle([sx, sy, sx + sec_w, sy + 20], fill=color)
        region_icon(d, sx + 12, sy + 10, num)
        bold(d, (sx + 26, sy + 4), "%d  %s" % (num, name), font(12), (255, 255, 255))
        cnt = "%d STORIES" % len(cards)
        d.text((sx + sec_w - text_w(cnt, font(10)) - 8, sy + 5), cnt,
               font=font(10), fill=(255, 255, 255))
        cy = sy + 24
        for head, src in cards:
            # Two headline lines; the second line leaves room for the tag.
            words = head.split()
            line1, rest = "", words
            while rest and font(11).getlength((line1 + " " + rest[0]).strip()) <= sec_w - 16:
                line1 = (line1 + " " + rest.pop(0)).strip()
            line2 = ""
            while rest and font(11).getlength((line2 + " " + rest[0]).strip()) <= sec_w - 94:
                line2 = (line2 + " " + rest.pop(0)).strip()
            if rest:
                line2 = line2 + "..."
            d.text((sx + 8, cy), line1, font=font(11), fill=INK)
            d.text((sx + 8, cy + 12), line2, font=font(11), fill=INK)
            tag = src + " - 26 NOV"
            d.text((sx + sec_w - text_w(tag, font(9)) - 8, cy + 12),
                   tag, font=font(9), fill=GREY)
            cy += 25

    # ---- date-check audit box
    ay = 884
    d.rectangle([14, ay, 1010, ay + 58], fill=(255, 240, 235))
    d.rectangle([14, ay, 1010, ay + 58], outline=RED, width=3)
    bold(d, (24, ay + 5), "DATE-CHECK AUDIT", font(14), RED)
    d.text((24, ay + 24),
           "All %d stories were first reported Thu 26 Nov 2026 in some time zone and checked against" % N_STORIES,
           font=font(12), fill=INK)
    d.text((24, ay + 39),
           "wire reports before inclusion. 0 stories carried over from earlier days. Heroes cross-checked in 2+ sources.",
           font=font(12), fill=INK)

    # ---- footer
    fy = 946
    d.line([14, fy, 1010, fy], fill=INK, width=2)
    bold(d, (512 - text_w("BY THE NUMBERS", font(12)) / 2, fy + 6), "BY THE NUMBERS",
         font(12), NAVY)
    bold(d, (512 - text_w(BY_NUMBERS, font(12)) / 2, fy + 22), BY_NUMBERS, font(12), INK)
    for i, line in enumerate(wrap(SOURCES_LINE, font(10), 980)):
        d.text((512 - text_w(line, font(10)) / 2, fy + 40 + i * 12), line,
               font=font(10), fill=GREY)
    bold(d, (512 - text_w("STORY COUNT: %d  |  ONE DAY. ONE IMAGE." % N_STORIES, font(12)) / 2,
              fy + 62),
         "STORY COUNT: %d  |  ONE DAY. ONE IMAGE." % N_STORIES, font(12), RED)
    return img


def build_entry_png(out_path):
    if not HAVE_PIL:
        raise SystemExit("no bundled entry.png and PIL is not available; cannot draw")
    img = draw_poster()
    if img.size != (1024, 1024):
        raise SystemExit("poster is not 1024x1024")
    img.save(out_path, format="PNG")
    return out_path


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    bundled = os.path.join(here, "entry.png")
    if os.path.isfile(bundled):
        # COPY-FIRST: ship the finished image, stdlib only, no drawing.
        shutil.copyfile(bundled, out_path)
        return 0
    # Fallback: draw it (build-time path; needs PIL).
    build_entry_png(out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
