#!/usr/bin/env python3
"""Front page, real-newspaper style: Thursday 3 December 2026 world news.
Paper background, ink text, rule lines. The three lead stories carry strong
full colour; the ten mid panels and the also-list stay in muted newspaper
tones so the eye lands on the leads first."""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 242, 231)
PAPER_D = (238, 231, 214)
INK = (20, 18, 16)
INK_SOFT = (58, 52, 44)
RULE = (30, 27, 22)
BRICK = (158, 43, 32)
INKBLUE = (31, 58, 95)
GOLD = (146, 106, 28)
MUTED_BG = (233, 226, 207)

FD = "/usr/share/fonts/truetype/liberation"
F_SERIF_BI = f"{FD}/LiberationSerif-BoldItalic.ttf"
F_SERIF_B = f"{FD}/LiberationSerif-Bold.ttf"
F_SERIF = f"{FD}/LiberationSerif-Regular.ttf"
F_SERIF_I = f"{FD}/LiberationSerif-Italic.ttf"
F_SANS_B = f"{FD}/LiberationSans-Bold.ttf"
F_SANS = f"{FD}/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(d, text, f):
    return d.textbbox((0, 0), text, font=f)[2]


def wrap(d, text, f, maxw, max_lines):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = f"{cur} {w}".strip()
        if tw(d, t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, f"overflow {len(lines)}>{max_lines}: {text!r}"
    assert " ".join(lines).split() == words, f"words lost: {text!r}"
    return lines


def draw_wrap(d, x, y, text, f, maxw, max_lines, lh, fill=INK, align="left"):
    for ln in wrap(d, text, f, maxw, max_lines):
        xx = x if align == "left" else x + (maxw - tw(d, ln, f)) // 2
        d.text((xx, y), ln, font=f, fill=fill)
        y += lh
    return y


def pill_w(label):
    return tw_dummy(label) + 12


def tw_dummy(label):
    from PIL import ImageDraw as _ID
    _d = _ID.Draw(Image.new("RGB", (4, 4)))
    return tw(_d, label, font(F_SANS_B, 11))


def pill(d, x, y, label):
    f = font(F_SANS_B, 11)
    w = tw(d, label, f) + 12
    col = {"CONFIRMED": (28, 92, 52), "OFFICIAL": INKBLUE, "REPORTED": (150, 96, 10)}[label]
    d.rounded_rectangle([x, y, x + w, y + 16], 8, outline=col, width=1)
    d.text((x + 6, y + 2), label, font=f, fill=col)
    return w


def sup_num(d, x, y, n):
    f = font(F_SANS_B, 13)
    d.text((x, y), str(n), font=f, fill=BRICK)
    return tw(d, str(n), f)


# ---------------------------------------------------------------- scenes
def sc_kyiv(d, x, y, w, h):
    # strong colour: dusk sky, mall, missile trail, blast
    for i in range(h):
        t = i / h
        d.line([x, y + i, x + w, y + i], fill=(int(238 - 60 * t), int(120 - 40 * t), int(70 + 30 * t)))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(60, 44, 40))
    mx, my, mw, mh = x + 30, y + h - 78, w - 90, 52
    d.rectangle([mx, my, mx + mw, my + mh], fill=(226, 214, 196))
    d.rectangle([mx, my, mx + mw, my + 10], fill=(150, 40, 34))
    for i in range(5):
        d.rectangle([mx + 10 + i * 34, my + 18, mx + 30 + i * 34, my + 38], fill=(70, 90, 110))
    d.text((mx + 8, my + 40), "OASIS", font=font(F_SANS_B, 12), fill=(40, 40, 44))
    # missile trail + blast
    d.line([x + w - 14, y + 8, mx + mw - 16, my + 4], fill=(255, 246, 210), width=2)
    bx, by = mx + mw - 16, my + 4
    for a in range(0, 360, 36):
        r = 15 if a % 72 == 0 else 9
        d.line([bx, by, bx + r * math.cos(math.radians(a)), by + r * math.sin(math.radians(a))],
               fill=(255, 180, 40), width=3)
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(255, 230, 120))
    for i in range(3):
        d.ellipse([bx - 4 + i * 6, by - 20 - i * 6, bx + 8 + i * 6, by - 9 - i * 6], fill=(150, 138, 130))


def sc_hormuz(d, x, y, w, h):
    # strong colour: teal strait, orange tanker, mine, splash
    d.rectangle([x, y, x + w, y + h], fill=(16, 96, 110))
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(255, 196, 60))
    for i in range(6):
        yy = y + 30 + i * 13
        for j in range(0, w, 26):
            d.arc([x + j, yy, x + j + 18, yy + 8], 0, 180, fill=(90, 170, 180), width=2)
    tx, ty = x + 18, y + h - 44
    d.polygon([(tx, ty), (tx + w - 60, ty), (tx + w - 78, ty + 16), (tx + 12, ty + 16)], fill=(196, 52, 30))
    d.rectangle([tx + 14, ty - 12, tx + 44, ty], fill=(240, 236, 224))
    d.rectangle([tx + 60, ty - 8, tx + w - 84, ty], fill=(120, 40, 30))
    d.text((tx + 66, ty - 7), "OIL", font=font(F_SANS_B, 11), fill=(255, 240, 200))
    # mine
    cx, cy = x + w - 34, y + h - 26
    for a in range(0, 360, 45):
        d.line([cx, cy, cx + 13 * math.cos(math.radians(a)), cy + 13 * math.sin(math.radians(a))],
               fill=(24, 24, 28), width=3)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(24, 24, 28))
    for i in range(5):
        d.line([cx, cy - 8, cx - 10 + i * 5, cy - 24 - (i % 2) * 5], fill=(220, 245, 250), width=2)


def sc_elnino(d, x, y, w, h):
    # strong colour: heated globe, thermometer, split dry/flood ground
    d.rectangle([x, y, x + w, y + h], fill=(250, 214, 150))
    gx, gy, gr = x + w // 2 - 20, y + h // 2 - 6, 34
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(44, 110, 170))
    d.pieslice([gx - gr, gy - gr, gx + gr, gy + gr], 200, 340, fill=(226, 80, 40))
    d.pieslice([gx - gr, gy - gr, gx + gr, gy + gr], 20, 120, fill=(90, 160, 90))
    for a in range(0, 360, 24):
        d.line([gx + (gr + 5) * math.cos(math.radians(a)), gy + (gr + 5) * math.sin(math.radians(a)),
                gx + (gr + 13) * math.cos(math.radians(a)), gy + (gr + 13) * math.sin(math.radians(a))],
               fill=(240, 140, 30), width=3)
    tx = x + w - 34
    d.rounded_rectangle([tx, y + 12, tx + 12, y + h - 18], 6, outline=(120, 40, 30), width=2)
    d.rectangle([tx + 3, y + 26, tx + 9, y + h - 22], fill=(220, 50, 36))
    d.ellipse([tx - 2, y + h - 26, tx + 14, y + h - 10], fill=(220, 50, 36))
    d.rectangle([x, y + h - 12, x + w // 2, y + h], fill=(196, 140, 80))
    d.rectangle([x + w // 2, y + h - 12, x + w, y + h], fill=(60, 130, 180))


def sc_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MUTED_BG)
    cx, cy, s = x + w // 2, y + h // 2, 24
    d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(52, 60, 66))
    d.rectangle([cx - s + 8, cy - s + 8, cx + s - 8, cy + s - 8], fill=(84, 96, 104))
    for i in range(-2, 3):
        d.line([cx + i * 10, cy - s, cx + i * 10, cy - s - 8], fill=INK_SOFT, width=2)
        d.line([cx + i * 10, cy + s, cx + i * 10, cy + s + 8], fill=INK_SOFT, width=2)
        d.line([cx - s, cy + i * 10, cx - s - 8, cy + i * 10], fill=INK_SOFT, width=2)
        d.line([cx + s, cy + i * 10, cx + s + 8, cy + i * 10], fill=INK_SOFT, width=2)
    d.text((cx - 12, cy - 7), "AI", font=font(F_SANS_B, 14), fill=(235, 232, 220))


def sc_files(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MUTED_BG)
    for i in range(3):
        ox, oy = x + 22 + i * 7, y + 14 + i * 6
        d.rectangle([ox, oy, ox + w - 52, oy + h - 28], fill=(250, 247, 238), outline=INK_SOFT)
    for i in range(4):
        d.line([x + 42, y + 30 + i * 9, x + w - 42, y + 30 + i * 9], fill=(150, 142, 124), width=2)
    d.rectangle([x + w - 66, y + h - 30, x + w - 16, y + h - 14], outline=BRICK, width=2)
    d.text((x + w - 62, y + h - 28), "RELEASE", font=font(F_SANS_B, 10), fill=BRICK)


def sc_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MUTED_BG)
    d.polygon([(x + 14, y + 18), (x + w - 14, y + 18), (x + w // 2, y + 5)], fill=(96, 88, 72))
    d.rectangle([x + 14, y + 18, x + w - 14, y + 22], fill=(80, 72, 58))
    for i in range(5):
        cx = x + 26 + i * ((w - 52) // 4)
        d.rectangle([cx - 3, y + 24, cx + 3, y + h - 16], fill=(128, 118, 96))
        d.rectangle([cx - 5, y + 22, cx + 5, y + 25], fill=(96, 88, 72))
    d.rectangle([x + 12, y + h - 16, x + w - 12, y + h - 11], fill=(96, 88, 72))
    d.rectangle([x + 8, y + h - 11, x + w - 8, y + h - 7], fill=(110, 100, 82))


def sc_nepal(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 222, 214))
    d.polygon([(x + 6, y + h - 18), (x + 44, y + 12), (x + 82, y + h - 18)], fill=(110, 118, 112))
    d.polygon([(x + 56, y + h - 18), (x + 96, y + 20), (x + w - 8, y + h - 18)], fill=(88, 96, 92))
    d.polygon([(x + 36, y + 22), (x + 44, y + 12), (x + 52, y + 22)], fill=(245, 248, 248))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(92, 128, 140))
    for j in range(0, w, 24):
        d.arc([x + j, y + h - 16, x + j + 16, y + h - 8], 0, 180, fill=(200, 228, 236), width=2)


def sc_tents(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 214, 216))
    for i in range(7):
        rx = x + 10 + i * 14
        d.line([rx, y + 6, rx - 5, y + 20], fill=(110, 140, 160), width=2)
    for r in range(2):
        for i in range(3):
            tx, ty = x + 14 + i * 44, y + 26 + r * 20
            d.polygon([(tx, ty + 14), (tx + 16, ty), (tx + 32, ty + 14)], fill=(150, 146, 128), outline=INK_SOFT)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(96, 130, 150))


def sc_btc(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MUTED_BG)
    cx, cy, r = x + 34, y + h // 2, 20
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(176, 132, 52), outline=(120, 88, 30), width=2)
    d.text((cx - 6, cy - 10), "B", font=font(F_SERIF_B, 22), fill=(250, 240, 210))
    pts = [(x + 62, y + 14), (x + 84, y + 26), (x + 100, y + 22), (x + 118, y + 44), (x + w - 10, y + h - 12)]
    d.line(pts, fill=BRICK, width=3)
    d.polygon([(x + w - 10, y + h - 12), (x + w - 20, y + h - 14), (x + w - 12, y + h - 22)], fill=BRICK)


def sc_knesset(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MUTED_BG)
    d.rectangle([x + 18, y + 24, x + w - 18, y + h - 14], fill=(196, 186, 162), outline=INK_SOFT)
    d.rectangle([x + w // 2 - 16, y + 14, x + w // 2 + 16, y + 24], fill=(150, 140, 112))
    for i in range(4):
        d.rectangle([x + 26 + i * 26, y + 34, x + 40 + i * 26, y + 48], fill=(110, 104, 86))
    d.line([x + 20, y + h - 22, x + 44, y + h - 22], fill=BRICK, width=3)
    d.line([x + w - 44, y + h - 22, x + w - 20, y + h - 22], fill=INKBLUE, width=3)


def sc_boat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 214, 214))
    d.ellipse([x + w - 40, y + 6, x + w - 18, y + 28], fill=(214, 170, 90))
    for i in range(3):
        yy = y + h - 26 + i * 8
        for j in range(0, w, 26):
            d.arc([x + j, yy, x + j + 18, yy + 8], 0, 180, fill=(90, 130, 140), width=2)
    bx, by = x + 30, y + h - 40
    d.polygon([(bx, by), (bx + 66, by), (bx + 54, by + 12), (bx + 10, by + 12)], fill=(110, 84, 58))
    d.line([bx + 32, by, bx + 32, by - 18], fill=INK_SOFT, width=2)
    d.polygon([(bx + 32, by - 18), (bx + 32, by - 2), (bx + 46, by - 2)], fill=(238, 232, 216), outline=INK_SOFT)


def sc_shield(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MUTED_BG)
    cx, cy = x + w // 2, y + h // 2
    d.polygon([(cx - 20, cy - 24), (cx + 20, cy - 24), (cx + 20, cy + 4), (cx, cy + 26), (cx - 20, cy + 4)],
              fill=(70, 96, 128), outline=INK_SOFT)
    for a in (0, 60, 120):
        d.ellipse([cx - 14, cy - 8, cx + 14, cy + 8], outline=(240, 238, 228), width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(240, 238, 228))


def sc_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 216, 196))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(110, 140, 92))
    cx, cy = x + 40, y + h - 34
    d.ellipse([cx - 6, cy - 22, cx + 6, cy - 10], fill=(60, 48, 38))
    d.line([cx, cy - 10, cx - 2, cy + 6], fill=(150, 40, 34), width=5)
    d.line([cx - 2, cy + 6, cx + 10, cy + 14], fill=(40, 40, 44), width=4)
    d.line([cx - 2, cy + 6, cx - 10, cy + 14], fill=(40, 40, 44), width=4)
    bx, by = cx + 18, cy + 12
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=(248, 248, 244), outline=INK_SOFT)
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=INK_SOFT)
    tx = x + w - 34
    d.polygon([(tx, y + 16), (tx + 20, y + 16), (tx + 16, y + 30), (tx + 4, y + 30)], fill=GOLD)
    d.rectangle([tx + 8, y + 30, tx + 12, y + 38], fill=GOLD)


# ---------------------------------------------------------------- data
LEADS = [
    dict(n=1, scene=sc_kyiv, head="Missile hits Kyiv mall as strikes kill 25 across Ukraine",
         summ="A missile struck the Oasis mall in Obolon, killing four; Kyiv declared Friday a day of mourning. Germany summoned Russia's envoy after its embassy was damaged.",
         src="Reuters", pill="CONFIRMED", pin=(30.5, 50.4)),
    dict(n=2, scene=sc_hormuz, head="Tanker hits mine in Hormuz, Iran says; Brent nears $95",
         summ="Iran's Revolutionary Guards said another tanker struck a mine leaving the strait. The claim is unverified; Brent crude held near $95 a barrel.",
         src="Reuters / IRGC claim", pill="REPORTED", pin=(56.5, 26.5)),
    dict(n=3, scene=sc_elnino, head="Strongest El Niño on record, UN warns: seas +3.6°C",
         summ="The WMO says the 2026/27 El Niño is the strongest since 1950, peaking Dec–Jan. FAO and WFP warn 49 million more people face acute hunger by end-2027.",
         src="WMO / UN", pill="OFFICIAL", pin=(-85, -5)),
]

PANELS = [
    dict(n=4, scene=sc_chip, head="Nvidia lawyer contradicted Huang, lawmakers say",
         summ="Senators pressed CEO Jensen Huang over AI chip exports to China.", src="Reuters", pill="CONFIRMED", pin=(-77, 38.9)),
    dict(n=5, scene=sc_files, head="Senate votes to release Epstein files",
         summ="The bill ordering unredacted records released goes to President Trump.", src="AP", pill="CONFIRMED", pin=(-73, 42)),
    dict(n=6, scene=sc_court, head="Supreme Court split on assault-weapons bans",
         summ="Justices signalled scepticism toward bans on semiautomatic rifles.", src="AP", pill="CONFIRMED", pin=(-81, 35)),
    dict(n=7, scene=sc_nepal, head="Nepal declares 3,915 flood-missing dead",
         summ="August glacier-flood toll rises to 5,366, incl. 623 foreigners.", src="Govt of Nepal", pill="OFFICIAL", pin=(84, 28.2)),
    dict(n=8, scene=sc_tents, head="Storm floods 20,000 tents in Gaza",
         summ="Torrential rain inundated camps where 1.4 million people shelter.", src="UN agencies", pill="REPORTED", pin=(34.3, 31.4)),
    dict(n=9, scene=sc_btc, head="Bitcoin crashes below $53,000, 2-year low",
         summ="An NSA encryption warning sparked a sell-off; $1.6B in longs wiped.", src="Reuters", pill="CONFIRMED", pin=(-69, 44)),
    dict(n=10, scene=sc_knesset, head="Six Bennett lawmakers break to Eisenkot",
         summ="The group opens coalition talks to replace Netanyahu.", src="Reuters", pill="CONFIRMED", pin=(37.5, 28.5)),
    dict(n=11, scene=sc_boat, head="200 feared dead on migrant boat off Senegal",
         summ="224 missing; 176 reached Nouadhibou, Mauritania, the IOM says.", src="IOM", pill="REPORTED", pin=(-17.4, 14.7)),
    dict(n=12, scene=sc_shield, head="Denmark joins France's nuclear deterrence",
         summ="Copenhagen cites doubts over US reliability in Europe.", src="Reuters", pill="CONFIRMED", pin=(12.6, 55.7)),
    dict(n=13, scene=sc_football, head="Hakimi African Player of the Year again",
         summ="Morocco's Achraf Hakimi wins a second straight CAF award.", src="CAF", pill="CONFIRMED", pin=(3.4, 6.5)),
]

NUMBERS = [
    ("25", "killed in strikes across Ukraine", 1),
    ("$95", "Brent crude per barrel", 2),
    ("+3.6°C", "Pacific seas above normal", 3),
    ("3,915", "Nepal missing declared dead", 7),
    ("20,000", "Gaza tents flooded", 8),
    ("$53k", "Bitcoin, two-year low", 9),
]

ALSO = [
    "Riyadh: Houthi debris wounds four — AP",
    "Kharkiv bus station strike kills six — Reuters",
    "Odesa port strikes damage two ships — reported",
    "Ukraine drones hit Tatarstan refineries — Kyiv",
    "Russia claims 852 drones shot down — Moscow",
    "Rubio warns NATO war could spread — Reuters",
    "60 Patriots await US approval — officials",
    "Kushner, Witkoff meet Putin in Moscow — reports",
    "Spain: PP + Vox coalition talks, 186 seats — press",
    "France poverty worst in 20 yrs, 5.6M — INSEE",
    "London: two held over Iran spy links — police",
    "UK to ban hospital ransom payments — govt",
    "Canada NEXCOL breach: 125k files — press",
    "Seoul upholds Kim Keon Hee 5-yr term — Yonhap",
    "Myanmar jets hit hospitals 144× — Reuters",
    "Haiti opens new public hospital — AP",
    "Hasina return delayed, extradition row — press",
    "Brazil warns Amazon fires worsening — officials",
    "Paraguay ex-first lady in $350k case — prosecutors",
    "C. African Rep.: 7 deportees hurt in fire — reports",
    "Cape Town: 122 bodies in funeral home — police",
    "Gambia voters pin hopes on new president — Reuters",
    "Norway Labour drops Nobel chair — press",
    "MLB lockout begins as talks stall — AP",
    "Court clears Fort Hood execution — AP",
    "Two US soldiers killed in Jordan — reports",
    "California declares storm emergency — governor",
    "Indonesia reports rare-earth find — officials",
    "Japan scrambles jets vs Chinese aircraft — Tokyo",
    "US blocks World Bank, IMF from G20 — reports",
    "Senate Dems move to cut Iran funding — Reuters",
    "Canaries: record 15,754 arrivals in Nov — Spain",
]

DATECHECK = ("Left out — other days' news: Buffett dies at 96 (1 Dec) · S&P 500 closes 7,404 (1 Dec) · "
             "Kyiv daytime strike toll first reported (2 Dec) · November CPI due 10 Dec")

# simplified continent polygons in (lon, lat) -> map coords
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62), (-78, 58),
     (-65, 50), (-55, 47), (-65, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26),
     (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21),
     (-83, 9), (-79, 9), (-83, 15), (-92, 15), (-105, 20), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 46), (-130, 54), (-145, 60), (-160, 58), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -13), (-40, -21),
     (-48, -26), (-52, -33), (-58, -39), (-65, -41), (-67, -46), (-69, -50), (-68, -55),
     (-71, -54), (-73, -46), (-73, -37), (-70, -30), (-70, -20), (-75, -15), (-77, -12),
     (-80, -5), (-80, 1), (-79, 9)],
    # Africa
    [(-17, 15), (-10, 29), (-6, 35), (10, 37), (20, 32), (30, 31), (35, 24), (38, 20), (40, 15),
     (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (38, -18), (35, -24), (32, -29),
     (27, -33), (20, -35), (17, -32), (14, -22), (12, -15), (13, -5), (9, 4), (-3, 5), (-8, 5),
     (-13, 8), (-17, 15)],
    # Eurasia (Europe+Asia simplified)
    [(-9, 43), (-2, 44), (0, 46), (-2, 49), (2, 51), (5, 53), (8, 55), (8, 57), (12, 56),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (28, 66), (32, 70), (45, 68), (60, 69),
     (75, 72), (90, 75), (105, 77), (120, 73), (135, 72), (150, 70), (160, 70), (170, 66),
     (178, 65), (170, 60), (162, 58), (156, 52), (142, 50), (140, 40), (135, 35), (129, 33),
     (126, 38), (122, 38), (120, 32), (118, 25), (110, 20), (108, 12), (104, 8), (100, 6),
     (98, 10), (94, 17), (91, 22), (88, 22), (85, 19), (80, 13), (77, 8), (72, 19), (66, 25),
     (61, 25), (57, 26), (51, 28), (48, 30), (43, 12), (40, 20), (38, 24), (34, 28), (36, 36),
     (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 44), (7, 44), (3, 42), (0, 39),
     (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32), (134, -33),
     (136, -35), (139, -37), (141, -38), (145, -38), (147, -38), (150, -37), (153, -30),
     (153, -25), (151, -24), (149, -20), (146, -19), (143, -15), (142, -11), (141, -17),
     (140, -18), (136, -15), (135, -12), (132, -11), (129, -14), (125, -16), (122, -17),
     (118, -20), (113, -22)],
]


def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 230), outline=RULE, width=1)
    for i in range(1, 12):
        gx = x + w * i // 12
        d.line([gx, y, gx, y + h], fill=(196, 208, 204), width=1)
    for i in range(1, 6):
        gy = y + h * i // 6
        d.line([x, gy, x + w, gy], fill=(196, 208, 204), width=1)

    def proj(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (84 - lat) / 150 * h)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(176, 162, 128), outline=(96, 86, 62))
    f = font(F_SANS_B, 11)
    for n, (lon, lat) in pins:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=BRICK, outline=(255, 250, 240), width=1)
        t = str(n)
        d.text((px - tw(d, t, f) / 2, py - 6), t, font=f, fill=(255, 250, 240))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 26
    # ------------------------------------------------ masthead
    d.line([M, 16, W - M, 16], fill=RULE, width=3)
    d.line([M, 22, W - M, 22], fill=RULE, width=1)
    kick = font(F_SANS_B, 13)
    d.text((M, 28), "THE WORLD IN ONE DAY", font=kick, fill=BRICK)
    right = "45 STORIES · SOURCES NAMED · ALL TIMES UTC"
    d.text((W - M - tw(d, right, kick), 28), right, font=kick, fill=INK_SOFT)
    title_f = font(F_SERIF_BI, 50)
    title = "Thursday 3 December 2026"
    d.text(((W - tw(d, title, title_f)) // 2, 44), title, font=title_f, fill=INK)
    sub_f = font(F_SERIF_I, 16)
    sub = "War in Ukraine and the Gulf, a record El Niño, and a Senate that finally voted — the day in one page."
    d.text(((W - tw(d, sub, sub_f)) // 2, 100), sub, font=sub_f, fill=INK_SOFT)
    d.line([M, 124, W - M, 124], fill=RULE, width=2)

    # ------------------------------------------------ numbers strip
    ny = 132
    d.text((M, ny), "THURSDAY IN NUMBERS", font=font(F_SANS_B, 12), fill=BRICK)
    cell_w = (W - 2 * M) // 6
    num_f = font(F_SERIF_B, 30)
    lab_f = font(F_SANS, 11)
    for i, (num, lab, ref) in enumerate(NUMBERS):
        cx = M + i * cell_w
        if i:
            d.line([cx - 6, ny + 16, cx - 6, ny + 56], fill=(180, 170, 148), width=1)
        d.text((cx, ny + 14), num, font=num_f, fill=INK)
        sup_num(d, cx + tw(d, num, num_f) + 3, ny + 16, ref)
        draw_wrap(d, cx, ny + 48, lab, lab_f, cell_w - 12, 2, 12, fill=INK_SOFT)
    d.line([M, ny + 74, W - M, ny + 74], fill=RULE, width=1)

    # ------------------------------------------------ leads (strong colour)
    ly = ny + 84
    lead_w = (W - 2 * M - 16) // 3
    head_f = font(F_SERIF_BI, 19)
    summ_f = font(F_SERIF, 13)
    src_f = font(F_SANS_B, 11)
    for i, L in enumerate(LEADS):
        x = M + i * (lead_w + 8)
        d.rectangle([x, ly, x + lead_w, ly + 96], outline=RULE, width=1)
        L["scene"](d, x + 1, ly + 1, lead_w - 2, 94)
        d.ellipse([x + 6, ly + 6, x + 26, ly + 26], fill=BRICK, outline=(255, 250, 240), width=1)
        t = str(L["n"])
        d.text((x + 16 - tw(d, t, src_f) / 2, ly + 9), t, font=src_f, fill=(255, 250, 240))
        yy = draw_wrap(d, x, ly + 102, L["head"], head_f, lead_w, 2, 21)
        yy = draw_wrap(d, x, yy + 2, L["summ"], summ_f, lead_w, 4, 15, fill=INK_SOFT)
        d.text((x, yy + 3), L["src"], font=src_f, fill=INK)
        pill(d, x + tw(d, L["src"], src_f) + 8, yy + 1, L["pill"])
    lead_bottom = ly + 224
    d.line([M, lead_bottom, W - M, lead_bottom], fill=RULE, width=2)

    # ------------------------------------------------ mid panels (muted)
    my = lead_bottom + 8
    pw = (W - 2 * M - 4 * 6) // 5
    ph = 130
    phead_f = font(F_SERIF_BI, 12)
    psumm_f = font(F_SERIF, 11)
    for i, P in enumerate(PANELS):
        r, c = divmod(i, 5)
        x = M + c * (pw + 6)
        y = my + r * (ph + 6)
        d.rectangle([x, y, x + pw, y + 48], outline=RULE, width=1)
        P["scene"](d, x + 1, y + 1, pw - 2, 46)
        d.ellipse([x + 4, y + 4, x + 20, y + 20], fill=BRICK, outline=(255, 250, 240), width=1)
        t = str(P["n"])
        d.text((x + 12 - tw(d, t, src_f) / 2, y + 6), t, font=src_f, fill=(255, 250, 240))
        yy = draw_wrap(d, x, y + 52, P["head"], phead_f, pw, 2, 13)
        yy = draw_wrap(d, x, yy + 1, P["summ"], psumm_f, pw, 3, 12, fill=INK_SOFT)
        assert yy <= y + ph - 16, f"panel {P['n']} text overflows"
        d.text((x, y + ph - 13), P["src"], font=src_f, fill=INK)
        pw_ = pill_w(P["pill"])
        assert tw(d, P["src"], src_f) + 6 + pw_ <= pw, f"panel {P['n']} src/pill overlap"
        pill(d, x + pw - pw_, y + ph - 15, P["pill"])
    mid_bottom = my + 2 * ph + 6
    d.line([M, mid_bottom, W - M, mid_bottom], fill=RULE, width=2)

    # ------------------------------------------------ map + also
    by = mid_bottom + 8
    d.text((M, by), "WHERE IT HAPPENED", font=font(F_SANS_B, 12), fill=BRICK)
    pins = [(L["n"], L["pin"]) for L in LEADS] + [(P["n"], P["pin"]) for P in PANELS]
    draw_map(d, M, by + 18, 430, 120, pins)
    ax = M + 446
    d.text((ax, by), "ALSO ON THURSDAY · 32 MORE STORIES", font=font(F_SANS_B, 12), fill=BRICK)
    af = font(F_SANS, 10)
    col_w = (W - M - ax - 10) // 2
    for i, s in enumerate(ALSO):
        c, r = divmod(i, 16)
        x = ax + c * (col_w + 10)
        y = by + 20 + r * 12
        d.text((x, y), "·", font=af, fill=BRICK)
        draw_wrap(d, x + 8, y, s, af, col_w - 8, 1, 12, fill=INK)
    bottom = by + 20 + 16 * 12 + 8
    d.line([M, bottom, W - M, bottom], fill=RULE, width=1)

    # ------------------------------------------------ date check + footer
    d.text((M, bottom + 6), "DATE CHECK", font=font(F_SANS_B, 11), fill=BRICK)
    draw_wrap(d, M + 78, bottom + 6, DATECHECK, font(F_SANS, 11), W - 2 * M - 78, 2, 13, fill=INK_SOFT)
    fy = bottom + 40
    d.line([M, fy, W - M, fy], fill=RULE, width=3)
    foot = "How sure: CONFIRMED = independently verified · OFFICIAL = authority statement · REPORTED = single-source or claimed, not yet verified"
    ff = font(F_SANS, 11)
    d.text(((W - tw(d, foot, ff)) // 2, fy + 8), foot, font=ff, fill=INK_SOFT)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
