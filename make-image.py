#!/usr/bin/env python3
"""Draw THE WORLD TODAY — Thursday 3 December 2026 — as one 1024x1024 PNG.

Every story was verified by web search in this session (see
news-image-20261203-research.md): each happened or was first reported on
3 December 2026 in some time zone. Near-misses are listed in the DATE CHECK
box with their true dates, never presented as 3 December news.
Layout (winner template): masthead + date line + numbers strip + UTC timeline
+ region bar + 3 illustrated leads + 10 illustrated secondaries + numbered
world map + 22 briefs + DATE CHECK + sources. Pure PIL vector drawing, no
photos, no downloaded art. Deterministic: same bytes on every run.
"""
import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (25, 25, 25)
RED = (168, 35, 42)
NAVY = (30, 74, 110)
GRAY = (107, 98, 87)
BAND = (233, 223, 201)
PANEL = (250, 246, 236)
SKY = (214, 226, 232)
LAND = (216, 205, 180)
SEA = (222, 231, 230)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, max_w):
    """Greedy word wrap to lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def center(d, y, text, f, fill=INK, x0=0, x1=W):
    w = d.textlength(text, font=f)
    d.text(((x0 + x1 - w) / 2, y), text, font=f, fill=fill)


def text_block(d, x, y, lines, f, fill=INK, lh=None):
    if lh is None:
        lh = int(f.size * 1.25)
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- stories
LEADS = [
    dict(kicker="FORT HOOD  •  TEXAS", scene="court",
         head="COURT CLEARS TODAY'S FIRING SQUAD",
         deck="Appeals court lifts the stay on Nidal Hasan, set to die at 1 pm "
              "Central for the 2009 killing of 13. First US military execution "
              "since 1961 — if the Army proceeds.",
         src="AP  •  NBC  •  10TH CIRCUIT"),
    dict(kicker="WASHINGTON", scene="capitol",
         head="EPSTEIN FILES BILL GOES TO TRUMP",
         deck="Senate passes it unanimously, a day after the House voted 419–4. "
              "States and victims could sue for files the Justice Dept. still holds.",
         src="NPR  •  AP  •  REUTERS"),
    dict(kicker="NEW DELHI", scene="parliament",
         head="RAJYA SABHA VOTES TODAY ON BIGGER, 1/3-WOMEN HOUSE",
         deck="Upper house decides delimitation and the women's quota after the "
              "Lok Sabha passed the package 363–166 on 1 December.",
         src="THE HINDU  •  SCC TIMES"),
]

SECONDARIES = [
    dict(scene="chess", head="GUKESH DRAWS GAME 7, STILL TRAILS",
         deck="Sindarov still leads the match.",
         src="INDIA TODAY"),
    dict(scene="defect", head="TWO AAP MLAs QUIT, JOIN BJP",
         deck="Defections before Punjab 2027.",
         src="THE HINDU"),
    dict(scene="spacefruit", head="NASA GROWS FRUIT IN SPACE CHAMBERS",
         deck="Strawberries, melons — off Earth.",
         src="TIMES OF INDIA"),
    dict(scene="storm", head="STORM DROWNS LOS ANGELES",
         deck="Mudslides and rescues in the rain.",
         src="BBC  •  NBC"),
    dict(scene="train", head="KIM HEADS HOME AFTER XI SUMMIT",
         deck="First state visit since 1982 ends.",
         src="REUTERS"),
    dict(scene="satellite", head="PENTAGON: CHINA TESTED SPACE WEAPON",
         deck="A test in orbit in October, US says.",
         src="REUTERS  •  NBC"),
    dict(scene="phone", head="TRUMP PHONES SCHUMER",
         deck="Call after Schumer's Senate win.",
         src="NBC"),
    dict(scene="ship", head="EU BOARDS 'SHADOW FLEET' SHIP",
         deck="Suspected Russian oil ship stopped.",
         src="NBC"),
    dict(scene="hospital", head="HAITI OPENS NEW HOSPITAL",
         deck="A rare win over the gangs.",
         src="AP"),
    dict(scene="food", head="TRUMP TARGETS ULTRA-PROCESSED FOOD",
         deck="New definition; school meals change.",
         src="NBC"),
]

ALSO_ON = [
    "KARNATAKA — Activist shot dead at a wedding; MLA's son accused",
    "DELHI — Kharge alleges coercion on bills; Shah hits back",
    "TECH — Google Pixel 11 gets cheaper in India",
    "CRICKET — India–New Zealand Test series ends in a draw",
    "BOXING — Four Indian women reach World Cup finals",
    "MARKETS — Rupee near a two-week low; RBI decision watched",
    "GOLD — Prices in focus ahead of the Fed meeting",
    "COURTS — Nick Reiner to sue psychiatrist over parents' deaths",
    "AI — Google workers protest AI pushed into classrooms",
    "CONGRESS — Stock-trading curbs for lawmakers gain life",
    "MUSIC — Maceo Parker, James Brown's sax man, dies at 83",
    "FILM — 'Gunmaaster G9' box office, day 6",
    "BIHAR — Anant Singh backs the delimitation bills",
    "LONDON — Parliament bans smart glasses on its grounds",
    "PACIFIC — PNG rejects Bougainville independence bid",
    "COURTS — Judge fired after photo with Joan Baez",
    "TV — ESPN chair silent on Aikman–Buck booth",
    "COLLEGE — Miami, Notre Dame top signing-day rankings",
    "DIPLOMACY — Rubio warns Ukraine war could spread",
    "IRAN — WaPo: Tehran used Starlink in attacks on US forces",
    "NEW YORK — Rockefeller tree lights up tonight",
    "TODAY — International Day of Persons with Disabilities",
]

DATE_CHECK = ("DATE CHECK — NOT 3 DECEMBER, SO NOT ABOVE: Warren Buffett died 1 Dec  •  "
              "Mauritania boat capsized 1 Dec (toll 224 on 2 Dec)  •  Alaska quake 29 Nov  •  "
              "Mexico quake 30 Nov  •  Kim–Xi summit 1–2 Dec  •  Kyiv embassy strike 2 Dec  •  "
              "Lok Sabha passed bills 1 Dec  •  UN Lebanon report 1 Dec")

MAP_POINTS = [  # (lon, lat, number, label, grey?)
    (-97, 31, "1", "Fort Hood, Texas — execution due", False),
    (-77, 39, "2", "Washington — Epstein bill", False),
    (77, 29, "3", "New Delhi — Rajya Sabha vote", False),
    (116, 40, "4", "Beijing — Kim's visit ends", False),
    (30, 50, "5", "Kyiv — strike 2 Dec (checked out)", True),
    (0, 51, "6", "London — smart glasses ban", False),
    (147, -9, "7", "Port Moresby — Bougainville vote", False),
    (-72, 19, "8", "Port-au-Prince — new hospital", False),
    (-118, 34, "9", "Los Angeles — storm floods", False),
    (69, 41, "10", "Tashkent — boxing finals", False),
    (51, 36, "11", "Tehran — Starlink claim", False),
    (175, -41, "12", "Wellington — Test draw", False),
]

# Simplified continent outlines (lon, lat) — stylised, drawn by code.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-60, 52), (-55, 47), (-60, 43),
     (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 29),
     (-97, 26), (-97, 22), (-94, 18), (-90, 14), (-86, 12), (-83, 9),
     (-80, 8), (-92, 15), (-105, 20), (-110, 23), (-117, 32), (-124, 40),
     (-124, 48), (-130, 55), (-145, 60), (-158, 58), (-165, 60)],
    # South America
    [(-80, 8), (-75, 10), (-70, 12), (-62, 10), (-55, 6), (-52, 4),
     (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-40, -15), (-40, -22),
     (-48, -28), (-52, -33), (-58, -38), (-65, -41), (-68, -50), (-70, -54),
     (-73, -50), (-73, -40), (-72, -30), (-70, -20), (-78, -10), (-80, -3)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (10, 37), (20, 32),
     (30, 31), (35, 28), (38, 22), (43, 12), (51, 11), (48, 5),
     (42, -2), (40, -10), (36, -18), (33, -26), (28, -33), (19, -35),
     (15, -27), (12, -18), (9, -1), (6, 4), (-8, 5), (-13, 8)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70),
     (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 59), (142, 55), (140, 48), (135, 43), (130, 42), (127, 38),
     (122, 38), (120, 32), (122, 28), (118, 24), (110, 20), (108, 12),
     (105, 9), (100, 7), (97, 10), (94, 16), (91, 22), (88, 22),
     (85, 19), (80, 15), (77, 8), (73, 16), (70, 20), (66, 25),
     (61, 25), (57, 26), (52, 28), (48, 30), (44, 29), (40, 31),
     (36, 36), (33, 36), (30, 36), (27, 37), (23, 36), (19, 40),
     (15, 44), (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (136, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (150, -22), (146, -19), (142, -15), (142, -11), (137, -12),
     (135, -15), (130, -13), (126, -14), (122, -17), (117, -20)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74),
     (-25, 77), (-35, 78), (-50, 76), (-58, 74), (-60, 70), (-58, 64)],
    # UK + Japan + NZ blobs (small polygons)
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)],
    [(130, 31), (132, 34), (135, 35), (138, 37), (140, 39), (142, 42),
     (144, 44), (141, 44), (139, 38), (136, 35), (133, 33)],
    [(167, -45), (170, -42), (173, -40), (176, -38), (174, -41), (170, -44)],
]

# ---------------------------------------------------------------- scenes
def scene_bg(d, x, y, w, h, sky=SKY):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=sky, outline=INK, width=1)


def scene_court(d, x, y, w, h):
    scene_bg(d, x, y, w, h)
    # courthouse: pediment + columns + steps
    d.polygon([(x + 8, y + 34), (x + w - 8, y + 34), (x + w / 2, y + 12)], fill=NAVY)
    d.rectangle([x + 8, y + 34, x + w - 8, y + 40], fill=(200, 195, 180))
    for i in range(5):
        cx = x + 22 + i * (w - 44) / 4
        d.rectangle([cx - 7, y + 40, cx + 7, y + h - 18], fill=(240, 238, 230),
                    outline=INK)
    d.rectangle([x + 8, y + h - 18, x + w - 8, y + h - 12], fill=INK)
    d.rectangle([x + 4, y + h - 12, x + w - 4, y + h - 6], fill=INK)
    # clock showing 1 o'clock
    cx, cy, r = x + w - 30, y + 16, 11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=INK)
    d.line([cx, cy, cx, cy - 7], fill=INK, width=2)
    d.line([cx, cy, cx + 5, cy + 2], fill=INK, width=2)
    d.rectangle([x + 8, y + h - 30, x + 66, y + h - 16], fill=(255, 255, 255),
                outline=INK)
    d.text((x + 11, y + h - 28), "1 PM CST", font=font(SANS_B, 11), fill=RED)


def scene_capitol(d, x, y, w, h):
    scene_bg(d, x, y, w, h)
    # capitol dome silhouette
    cx = x + w / 2
    d.polygon([(cx - 74, y + h - 14), (cx - 74, y + 56), (cx - 50, y + 56),
               (cx - 50, y + 44), (cx - 24, y + 30), (cx - 12, y + 20),
               (cx + 12, y + 20), (cx + 24, y + 30), (cx + 50, y + 44),
               (cx + 50, y + 56), (cx + 74, y + 56), (cx + 74, y + h - 14)],
              fill=NAVY)
    d.rectangle([cx - 4, y + 10, cx + 4, y + 20], fill=NAVY)
    d.ellipse([cx - 7, y + 4, cx + 7, y + 14], fill=NAVY)
    d.rectangle([x + 6, y + h - 14, x + w - 6, y + h - 8], fill=INK)
    # document with lines + stamp
    d.rectangle([x + w - 58, y + 4, x + w - 10, y + 40], fill=(255, 255, 255),
                outline=INK)
    for i in range(3):
        d.line([x + w - 52, y + 11 + i * 6, x + w - 16, y + 11 + i * 6],
               fill=GRAY, width=2)
    d.text((x + w - 54, y + 29), "FILES II", font=font(SANS_B, 9), fill=RED)


def scene_parliament(d, x, y, w, h):
    scene_bg(d, x, y, w, h)
    # round parliament: dome + ring of columns
    cx = x + w / 2
    d.pieslice([cx - 34, y + 8, cx + 34, y + 44], 180, 360, fill=RED, outline=INK)
    d.rectangle([cx - 38, y + 26, cx + 38, y + 32], fill=(200, 195, 180),
                outline=INK)
    for i in range(7):
        px = x + 20 + i * (w - 40) / 6
        d.rectangle([px - 5, y + 32, px + 5, y + h - 20], fill=NAVY,
                    outline=INK)
    d.rectangle([x + 10, y + h - 20, x + w - 10, y + h - 14], fill=(200, 195, 180),
                outline=INK)
    # ballot box with the vote
    d.rectangle([x + w - 78, y + h - 34, x + w - 14, y + h - 8], fill=(255, 255, 255),
                outline=INK, width=2)
    d.text((x + w - 72, y + h - 30), "363–166", font=font(SANS_B, 12), fill=RED)


def scene_chess(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(232, 222, 200))
    s = 9
    ox, oy = x + 8, y + 4
    for r in range(4):
        for c in range(4):
            fill = INK if (r + c) % 2 == 0 else (250, 246, 236)
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s - 1,
                         oy + (r + 1) * s - 1], fill=fill)
    # knight (N) and king (K) pieces
    d.ellipse([ox + 2 * s - 2, oy - 1, ox + 3 * s + 2, oy + s + 3],
              fill=RED, outline=INK)
    d.text((ox + 2 * s + 1, oy + 1), "N", font=font(SANS_B, 10), fill=(255, 255, 255))
    d.ellipse([ox + 1 * s - 2, oy + 3 * s - 1, ox + 2 * s + 2, oy + 4 * s + 3],
              fill=NAVY, outline=INK)
    d.text((ox + 1 * s + 1, oy + 3 * s + 1), "K", font=font(SANS_B, 10),
           fill=(255, 255, 255))
    d.text((x + w - 54, y + 4), "GAME 7", font=font(SANS_B, 10), fill=RED)


def scene_defect(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(235, 228, 210))
    d.ellipse([x + 14, y + 8, x + 46, y + 40], fill=NAVY, outline=INK)
    d.text((x + 20, y + 17), "AAP", font=font(SANS_B, 11), fill=(255, 255, 255))
    d.ellipse([x + w - 46, y + 8, x + w - 14, y + 40], fill=RED, outline=INK)
    d.text((x + w - 40, y + 17), "BJP", font=font(SANS_B, 11), fill=(255, 255, 255))
    d.line([x + 50, y + 24, x + w - 50, y + 24], fill=INK, width=3)
    d.polygon([(x + w - 50, y + 18), (x + w - 50, y + 30), (x + w - 38, y + 24)],
              fill=INK)


def scene_spacefruit(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(24, 28, 48))
    for sx, sy in [(12, 10), (w - 18, 8), (w // 2, 6), (20, h - 20), (w - 26, h - 14)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    # greenhouse dome
    cx = x + w / 2
    d.pieslice([cx - 40, y + 10, cx + 40, y + h - 6], 180, 360,
               fill=(180, 220, 190), outline=INK)
    # strawberry: red heart + seeds
    d.polygon([(cx - 12, y + 26), (cx + 12, y + 26), (cx, y + 44)], fill=RED,
              outline=INK)
    d.polygon([(cx - 6, y + 20), (cx, y + 14), (cx + 6, y + 20)], fill=(40, 140, 60))
    d.text((x + 8, y + 1), "GROWN IN ORBIT", font=font(SANS_B, 9), fill=(255, 255, 255))


def scene_storm(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(120, 128, 140))
    d.ellipse([x + 10, y + 6, x + 46, y + 26], fill=(70, 76, 88))
    d.ellipse([x + 34, y + 2, x + 76, y + 26], fill=(70, 76, 88))
    d.ellipse([x + 62, y + 8, x + 92, y + 26], fill=(70, 76, 88))
    for i in range(6):
        rx = x + 14 + i * 14
        d.line([rx, y + 30, rx - 5, y + 42], fill=(200, 215, 230), width=2)
    # half-submerged car
    d.rectangle([x + 22, y + h - 18, x + 76, y + h - 8], fill=RED, outline=INK)
    d.rectangle([x + 30, y + h - 26, x + 66, y + h - 18], fill=RED, outline=INK)
    d.rectangle([x + 10, y + h - 8, x + w - 10, y + h - 4], fill=NAVY)
    d.text((x + w - 34, y + 6), "LA", font=font(SANS_B, 12), fill=(255, 255, 255))


def scene_train(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(222, 226, 214))
    # armoured train: green engine + cars
    for i in range(3):
        tx = x + 10 + i * 30
        d.rectangle([tx, y + 8, tx + 28, y + 30], fill=(46, 110, 62),
                    outline=INK)
        d.rectangle([tx + 5, y + 13, tx + 12, y + 21], fill=(255, 255, 255),
                    outline=INK)
        d.rectangle([tx + 16, y + 13, tx + 23, y + 21], fill=(255, 255, 255),
                    outline=INK)
    d.text((x + 10, y + 36), "BEIJING → PYONGYANG",
           font=font(SANS_B, 9), fill=INK)


def scene_satellite(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(24, 28, 48))
    for sx, sy in [(10, 8), (w - 14, 12), (w // 2, 4), (16, h - 12)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    cx, cy = x + w / 2, y + h / 2 + 2
    d.ellipse([x + 6, y + 8, x + w - 6, y + h - 4], outline=(120, 140, 170), width=1)
    d.rectangle([cx - 26, cy - 6, cx - 8, cy + 6], fill=NAVY, outline=(255, 255, 255))
    d.rectangle([cx - 8, cy - 10, cx + 8, cy + 10], fill=(200, 200, 200),
                outline=INK)
    d.rectangle([cx + 8, cy - 6, cx + 26, cy + 6], fill=NAVY,
                outline=(255, 255, 255))
    d.text((x + 8, y + h - 14), "ORBIT TEST", font=font(SANS_B, 9),
           fill=(255, 255, 255))


def scene_phone(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(235, 228, 210))
    d.rectangle([x + 12, y + 6, x + 34, y + 34], fill=INK)
    d.rectangle([x + 15, y + 10, x + 31, y + 27], fill=(255, 255, 255))
    d.rectangle([x + w - 34, y + 6, x + w - 12, y + 34], fill=RED)
    d.rectangle([x + w - 31, y + 10, x + w - 15, y + 27], fill=(255, 255, 255))
    d.line([x + 38, y + 13, x + w - 38, y + 13], fill=INK, width=2)
    d.line([x + 38, y + 23, x + w - 38, y + 23], fill=INK, width=2)
    d.text((x + 8, y + 36), "TRUMP ⇄ SCHUMER", font=font(SANS_B, 9), fill=INK)


def scene_ship(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(190, 210, 222))
    d.rectangle([x + 8, y + h - 16, x + w - 8, y + h - 8], fill=NAVY)
    d.polygon([(x + 16, y + h - 16), (x + w - 16, y + h - 16),
               (x + w - 26, y + h - 30), (x + 26, y + h - 30)], fill=(90, 90, 90),
              outline=INK)
    d.rectangle([x + w / 2 - 4, y + 8, x + w / 2 + 4, y + h - 30], fill=INK)
    d.polygon([(x + w / 2 + 4, y + 10), (x + w / 2 + 26, y + 18),
               (x + w / 2 + 4, y + 26)], fill=RED)
    # EU stars ring
    for i in range(6):
        import math
        a = i * math.pi / 3
        sx = x + w - 26 + 8 * math.cos(a)
        sy = y + 14 + 8 * math.sin(a)
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 220, 0))


def scene_hospital(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(214, 226, 232))
    d.ellipse([x + w - 26, y + 6, x + w - 10, y + 22], fill=(255, 220, 0),
              outline=INK)
    d.rectangle([x + 16, y + 16, x + w - 16, y + h - 8], fill=(255, 255, 255),
                outline=INK)
    d.rectangle([x + w / 2 - 3, y + 20, x + w / 2 + 3, y + 32], fill=RED)
    d.rectangle([x + w / 2 - 8, y + 25, x + w / 2 + 8, y + 29], fill=RED)
    d.rectangle([x + 24, y + h - 18, x + 40, y + h - 8], fill=NAVY)
    d.rectangle([x + w - 40, y + h - 18, x + w - 24, y + h - 8], fill=NAVY)


def scene_food(d, x, y, w, h):
    scene_bg(d, x, y, w, h, sky=(240, 230, 205))
    # tray with burger + apple
    d.ellipse([x + 8, y + 12, x + w - 8, y + h - 6], fill=(255, 255, 255),
              outline=INK)
    d.pieslice([x + 22, y + 12, x + 62, y + 30], 180, 360, fill=(210, 140, 60),
               outline=INK)
    d.rectangle([x + 22, y + 24, x + 62, y + 30], fill=(90, 140, 60))
    d.ellipse([x + w - 34, y + 12, x + w - 14, y + 30], fill=RED, outline=INK)
    d.line([x + w - 24, y + 12, x + w - 20, y + 6], fill=(40, 140, 60), width=2)
    d.text((x + 10, y + 2), "UPF = ?", font=font(SANS_B, 10), fill=RED)


SCENES = dict(court=scene_court, capitol=scene_capitol, parliament=scene_parliament,
              chess=scene_chess, defect=scene_defect, spacefruit=scene_spacefruit,
              storm=scene_storm, train=scene_train, satellite=scene_satellite,
              phone=scene_phone, ship=scene_ship, hospital=scene_hospital,
              food=scene_food)

# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.line([0, 8, W - 1, 8], fill=INK, width=2)
    d.line([0, 12, W - 1, 12], fill=INK, width=1)
    center(d, 18, "THE WORLD TODAY", font(SERIF, 52))
    center(d, 76, "THURSDAY  3  DECEMBER  2026   •   35 STORIES FROM ONE DAY",
           font(SANS_B, 17))
    d.line([14, 100, W - 15, 100], fill=INK, width=1)
    center(d, 106, "EVERY STORY FIRST REPORTED ON 3 DECEMBER 2026 — IN SOME TIME ZONE",
           font(SANS_B, 12), fill=RED)
    d.rectangle([14, 124, W - 15, 146], fill=BAND)
    center(d, 129, "35 STORIES  —  3 LEADS  —  10 IN PICTURES  —  22 MORE  —  8 CHECKED OUT",
           font(SANS_B, 14))
    center(d, 152, "TIMELINE (UTC) — 19:11 UTC on 2 DEC is already 3 DEC in Jakarta, Delhi and Tokyo.",
           font(SANS, 11), fill=GRAY)
    d.line([60, 170, 964, 170], fill=INK, width=1)
    for x, lab in [(120, "2 DEC 19:11"), (512, "3 DEC 00:00"), (904, "3 DEC 19:00 UTC")]:
        d.ellipse([x - 4, 166, x + 4, 174], fill=RED, outline=INK)
        center(d, 176, lab, font(SANS_B, 10), x0=x - 90, x1=x + 90)
    for x, lab in [(120, "EPSTEIN VOTE"), (512, "FORT HOOD RULING"),
                   (904, "EXECUTION DUE 1 PM CST")]:
        center(d, 188, lab, font(SANS, 9), fill=GRAY, x0=x - 110, x1=x + 110)
    center(d, 204, "NORTH AMERICA 16  •  ASIA 11  •  EUROPE 2  •  OCEANIA 2  •  "
                    "MIDDLE EAST 1  •  WORLD 3", font(SANS_B, 13))
    d.line([14, 222, W - 15, 222], fill=INK, width=2)


def draw_leads(d):
    xs = [14, 352, 690]
    wcol = 320
    for x, lead in zip(xs, LEADS):
        SCENES[lead["scene"]](d, x, 230, wcol, 80)
        d.text((x, 316), lead["kicker"], font=font(SANS_B, 12), fill=RED)
        hf = font(SERIF, 20)
        lines = wrap(d, lead["head"], hf, wcol)[:3]
        y = text_block(d, x, 332, lines, hf, lh=22)
        df = font(SANS, 11)
        dlines = wrap(d, lead["deck"], df, wcol)[:3]
        y = text_block(d, x, y + 4, dlines, df, lh=13)
        d.text((x, 444), lead["src"], font=font(SANS_B, 9), fill=GRAY)
    d.line([14, 458, W - 15, 458], fill=INK, width=1)


def draw_secondaries(d):
    d.text((14, 466), "IN PICTURES — TEN MORE FROM 3 DECEMBER",
           font=font(SANS_B, 14), fill=INK)
    cw, ch, gx, gy = 196, 104, 6, 6
    for i, s in enumerate(SECONDARIES):
        r, c = divmod(i, 5)
        x = 14 + c * (cw + gx)
        y = 488 + r * (ch + gy)
        SCENES[s["scene"]](d, x, y, cw, 46)
        hf = font(SANS_B, 12)
        lines = wrap(d, s["head"], hf, cw)[:2]
        yy = text_block(d, x, y + 50, lines, hf, lh=15)
        df = font(SANS, 10)
        dlines = wrap(d, s["deck"], df, cw)[:1]
        yy = text_block(d, x, yy + 1, dlines, df, lh=12)
        d.text((x, y + 93), s["src"], font=font(SANS_B, 8), fill=GRAY)
    d.line([14, 708, W - 15, 708], fill=INK, width=1)


def draw_map(d):
    d.text((14, 716), "ON THE MAP — WHERE 3 DECEMBER HAPPENED",
           font=font(SANS_B, 13), fill=INK)
    mx0, my0, mw, mh = 14, 732, 626, 88
    d.rectangle([mx0, my0, mx0 + mw - 1, my0 + mh - 1], fill=SEA, outline=INK)
    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (75 - lat) / 130 * mh)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(138, 127, 104))
    for lon, lat, num, _lab, grey in MAP_POINTS:
        px, py = proj(lon, lat)
        col = GRAY if grey else RED
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=col, outline=(255, 255, 255))
        tf = font(SANS_B, 10)
        tw = d.textlength(num, font=tf)
        d.text((px - tw / 2, py - 7), num, font=tf, fill=(255, 255, 255))
    # legend, two columns
    lx = [652, 838]
    for i, (_lon, _lat, num, lab, grey) in enumerate(MAP_POINTS):
        col, row = divmod(i, 6)
        x = lx[col]
        y = 734 + row * 13
        d.ellipse([x, y + 1, x + 11, y + 12], fill=GRAY if grey else RED)
        tf = font(SANS_B, 9)
        tw = d.textlength(num, font=tf)
        d.text((x + (11 - tw) / 2, y + 1), num, font=tf, fill=(255, 255, 255))
        d.text((x + 15, y), lab, font=font(SANS, 10), fill=INK)
    d.line([14, 826, W - 15, 826], fill=INK, width=1)


def draw_also_on(d):
    d.text((14, 832), "ALSO ON 3 DECEMBER — 22 MORE", font=font(SANS_B, 13), fill=INK)
    f = font(SANS, 10)
    for i, item in enumerate(ALSO_ON):
        col, row = divmod(i, 11)
        x = 14 if col == 0 else 520
        y = 848 + int(row * 10.5)
        d.text((x, y), "•  " + item, font=f, fill=INK)


def draw_date_check(d):
    box = [14, 968, W - 15, 1004]
    d.rectangle(box, outline=RED, width=2)
    f = font(SANS_B, 11)
    lines = wrap(d, DATE_CHECK, f, box[2] - box[0] - 16)
    y = box[1] + 5
    for ln in lines[:2]:
        d.text((box[0] + 8, y), ln, font=f, fill=RED)
        y += 14


def draw_footer(d):
    center(d, 1008, "Sources: AP  •  Reuters  •  BBC  •  NPR  •  The Hindu  •  NYT  •  "
                    "NBC  •  OHCHR — Drawn by code; no photographs.",
           font(SANS, 10), fill=GRAY)


def main():
    # The counts are the entry's promise: 3 leads + 10 in pictures + 22 more
    # = 35 stories, 12 numbered map points, 8 items in DATE CHECK.
    assert len(LEADS) == 3, f"leads: {len(LEADS)}"
    assert len(SECONDARIES) == 10, f"secondaries: {len(SECONDARIES)}"
    assert len(ALSO_ON) == 22, f"also-on: {len(ALSO_ON)}"
    assert len(LEADS) + len(SECONDARIES) + len(ALSO_ON) == 35
    assert len(MAP_POINTS) == 12, f"map points: {len(MAP_POINTS)}"
    assert DATE_CHECK.count("•") == 7, "DATE CHECK must list 8 items"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_leads(d)
    draw_secondaries(d)
    draw_map(d)
    draw_also_on(d)
    draw_date_check(d)
    draw_footer(d)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    data = open(out, "rb").read()
    assert len(data) <= 1048576, f"entry.png {len(data)} bytes > 1 MiB"
    print(f"wrote {out}: {len(data)} bytes, 1024x1024, "
          f"sha256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
