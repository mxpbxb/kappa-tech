"""Draws Kappa Tech's 16x16 textures, pixel by pixel, in the Kappa's colours: river green and
blue metal with rivets and gears. Pure Python: writes PNGs with zlib alone.

usage: make_art.py <out folder>   (writes block/*.png and item/*.png there)
"""
import shutil
import struct
import sys
import zlib
from pathlib import Path

T = None  # transparent

# Kappa palette
G1, G2, G3 = (46, 110, 94), (63, 145, 121), (98, 184, 152)      # green metal, dark to light
B1, B2, B3 = (36, 70, 128), (58, 108, 181), (110, 164, 224)      # blue
D1, D2 = (34, 38, 44), (62, 68, 78)                              # dark iron
RIV = (196, 206, 214)                                            # rivets
ORG, YEL, RED = (240, 128, 32), (255, 214, 64), (200, 52, 32)
PINK, PINK2 = (240, 120, 170), (255, 186, 214)
WHITE, GLASS, GLASS2 = (246, 246, 240), (190, 226, 236), (150, 196, 212)


def blank(fill=T):
    return [[fill] * 16 for _ in range(16)]


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            img[y][x] = c


def frame(img, c_out, c_in):
    """A machine casing: dark rim, metal face with a bevel, rivets in the corners."""
    rect(img, 0, 0, 15, 15, c_out)
    rect(img, 1, 1, 14, 14, c_in)
    for i in range(1, 15):
        img[1][i] = tuple(min(255, v + 30) for v in c_in)
        img[i][1] = tuple(min(255, v + 30) for v in c_in)
        img[14][i] = tuple(max(0, v - 30) for v in c_in)
        img[i][14] = tuple(max(0, v - 30) for v in c_in)
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        img[y][x] = RIV


def gear(img, cx, cy, c, hub):
    for dx, dy in ((0, -3), (0, 3), (-3, 0), (3, 0), (-2, -2), (2, -2), (-2, 2), (2, 2)):
        img[cy + dy][cx + dx] = c
    rect(img, cx - 2, cy - 1, cx + 2, cy + 1, c)
    rect(img, cx - 1, cy - 2, cx + 1, cy + 2, c)
    img[cy][cx] = hub


def save(img, path):
    raw = b"".join(b"\x00" + b"".join(bytes((*p, 255)) if p else b"\x00\x00\x00\x00" for p in row) for row in img)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def machine_side(c_in=G2):
    img = blank()
    frame(img, D1, c_in)
    rect(img, 3, 7, 12, 8, B2)  # the Kappa's blue band
    return img


def machine_top(c_in=G2):
    img = blank()
    frame(img, D1, c_in)
    gear(img, 8, 8, D2, RIV)
    return img


def extractor_front():
    img = machine_side()
    rect(img, 4, 3, 11, 11, D1)          # a window onto the press
    rect(img, 5, 4, 10, 10, GLASS2)
    rect(img, 5, 8, 10, 10, WHITE)       # milk inside
    rect(img, 6, 4, 9, 5, D2)            # the press plate
    img[6][7] = img[6][8] = D2
    rect(img, 6, 12, 9, 13, B1)          # spout
    return img


def heater_front():
    img = machine_side()
    rect(img, 4, 4, 11, 11, D1)          # a grille, glowing
    for y in (5, 7, 9, 11):
        rect(img, 5, y, 10, y, ORG if y > 6 else YEL)
    for y in (6, 8, 10):
        rect(img, 5, y, 10, y, RED)
    return img


def heater_top():
    img = machine_top()
    for x in (4, 11):
        rect(img, x, 3, x, 5, D2)        # vents
    return img


def battery_side():
    img = blank()
    frame(img, D1, B2)
    rect(img, 4, 3, 11, 12, D1)          # the gauge
    rect(img, 5, 7, 10, 11, YEL)
    rect(img, 5, 4, 10, 6, D2)
    img[13][7] = img[13][8] = RIV
    return img


def battery_top():
    img = blank()
    frame(img, D1, B2)
    rect(img, 6, 6, 9, 9, RIV)           # terminal
    rect(img, 7, 7, 8, 8, YEL)
    return img


def charger_side():
    img = machine_side(G2)
    heart = ["..XX.XX..", ".XXXXXXX.", ".XXXXXXX.", "..XXXXX..", "...XXX...", "....X...."]
    for dy, row in enumerate(heart):
        for dx, ch in enumerate(row):
            if ch == "X":
                img[4 + dy][4 + dx] = PINK
    img[5][5] = PINK2
    return img


def charger_top():
    img = machine_top(G2)
    rect(img, 6, 6, 10, 10, PINK)
    rect(img, 7, 7, 9, 9, PINK2)
    return img


def jar(fill=None, glow=None):
    img = blank()
    rect(img, 5, 2, 10, 3, D2)           # lid
    rect(img, 6, 1, 9, 1, RIV)
    rect(img, 4, 4, 11, 14, GLASS2)      # glass
    rect(img, 5, 5, 10, 13, GLASS)
    for y in range(5, 13):
        img[y][5] = WHITE                # shine
    if fill:
        rect(img, 6, 8, 10, 13, fill)
    if glow:
        rect(img, 7, 7, 9, 10, glow)     # a fairy: a glow with wings
        img[6][6] = img[6][10] = WHITE
        img[7][6] = img[7][10] = GLASS2
        img[8][8] = YEL
    return img


def bottle(liquid, shine):
    img = blank()
    rect(img, 7, 1, 8, 1, (150, 100, 60))  # cork
    rect(img, 7, 2, 8, 4, GLASS2)          # neck
    rect(img, 4, 5, 11, 14, GLASS2)
    rect(img, 5, 7, 10, 13, liquid)
    rect(img, 5, 6, 10, 6, GLASS)
    img[8][6] = img[9][6] = shine
    return img


def bloom():
    img = blank()
    stem = (60, 140, 60)
    for y in range(8, 15):
        img[y][8] = stem
    img[11][7] = img[10][6] = stem       # leaf
    img[12][9] = img[11][10] = stem
    petals = [(8, 2), (6, 3), (10, 3), (5, 5), (11, 5), (6, 7), (10, 7), (8, 8)]
    for x, y in petals:
        rect(img, x - 1 if x > 8 else x, y, x, y, PINK)
    rect(img, 6, 4, 10, 6, PINK)
    rect(img, 7, 3, 9, 7, PINK2)
    img[5][8] = YEL
    img[4][8] = img[5][7] = img[5][9] = img[6][8] = (255, 236, 140)
    img[2][12] = img[9][3] = img[1][4] = WHITE  # sparkles: it is rare
    return img


def jar_glass():
    """A Fairy Jar's glass, as vanilla glass: a rim and a glint, clear between (cutout)."""
    img = blank()
    for n in range(16):
        img[0][n] = img[15][n] = img[n][0] = img[n][15] = GLASS2
    for y in range(2, 7):
        img[y][2] = WHITE
    img[3][3] = WHITE
    img[12][13] = img[13][12] = GLASS
    return img


def jar_cork():
    c1, c2, c3 = (112, 76, 44), (146, 102, 62), (178, 134, 86)
    img = blank(c2)
    for y in range(16):
        for x in range(16):
            if (x * 7 + y * 13) % 5 == 0:
                img[y][x] = c1
            elif (x * 3 + y * 5) % 7 == 0:
                img[y][x] = c3
    return img


def pipe(c_out, c_in, band):
    """A Kappa pipe's face: a dark rim, metal between, a coloured band down the middle and rivets
    (the same on its core and its arms)."""
    img = blank(c_in)
    for n in range(16):
        img[0][n] = img[15][n] = img[n][0] = img[n][15] = c_out
    rect(img, 1, 6, 14, 9, band)
    for n in range(1, 15):
        img[6][n] = tuple(min(255, v + 40) for v in band)
        img[1][n] = tuple(min(255, v + 30) for v in c_in)
        img[14][n] = tuple(max(0, v - 30) for v in c_in)
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        img[y][x] = RIV
    return img


def wrench():
    """The Kappa Wrench: an open spanner in Kappa green, handle down to the left."""
    img = blank()
    for n in range(3, 12):
        img[15 - n][n] = G2                 # the handle
        img[15 - n][n - 1] = G1
        img[16 - n][n] = G3
    rect(img, 10, 1, 14, 5, G2)              # the head, open at the top right
    rect(img, 12, 1, 13, 3, T)
    img[1][14] = img[5][10] = G1
    img[2][10] = img[1][11] = G3
    img[13][2] = img[14][1] = RIV            # a rivet at the end
    return img


def main():
    out = Path(sys.argv[1])
    b, i = out / "block", out / "item"
    # Pipez's pipe textures (henkelmax, used with permission): art/pipez/.
    pz = Path(__file__).resolve().parent / "pipez"
    b.mkdir(parents=True, exist_ok=True)
    for kind in ("energy", "item", "gas"):
        shutil.copyfile(pz / f"{kind}_pipe.png", b / f"kappa_{kind}_pipe.png")
    # The Kappa Terminal's network cable: Pipez's pipe in purple (kappa_items.py makes it).
    shutil.copyfile(pz / "purple_pipe.png", b / "kappa_network_cable.png")
    # Iron Chests' chests and upgrades (art/ironchest/, GPL-3.0): the chests' 64 x 64 model
    # textures, their break particles and the upgrade items.
    ic = Path(__file__).resolve().parent / "ironchest"
    (b / "chest").mkdir(parents=True, exist_ok=True)
    for png in sorted((ic / "model").glob("*.png")):
        (b / "chest" / png.name).write_bytes(png.read_bytes())
    for png in sorted((ic / "block").glob("*.png")):
        (b / "chest" / png.name).write_bytes(png.read_bytes())
    for png in sorted((ic / "item").glob("*.png")):
        i.mkdir(parents=True, exist_ok=True)
        (i / png.name).write_bytes(png.read_bytes())
    # The user's own drawings (art/user/): the Kappa Cell, the boiler's face and the Kappa casing's
    # side, bottom and top, which other blocks share.
    for drawn in sorted((Path(__file__).resolve().parent / "user").glob("*.png")):
        (b / drawn.name).write_bytes(drawn.read_bytes())
    # Item textures made from others' art (art/user/items/): the Kappa Alloys, from Touhou Items'
    # star; the wrench and pipe upgrades from Pipez's and the bloom, milk and nectar from
    # Botania's (art/kappa_items.py makes them).
    for drawn in sorted((Path(__file__).resolve().parent / "user" / "items").glob("*.png")):
        (i / drawn.name).write_bytes(drawn.read_bytes())
    # Model textures drawn by a block entity (art/user/entity/): the Wind Generator's, also in
    # block/ for its model in hand (art/generators.py makes it).
    (out / "entity").mkdir(parents=True, exist_ok=True)
    for drawn in sorted((Path(__file__).resolve().parent / "user" / "entity").glob("*.png")):
        (out / "entity" / drawn.name).write_bytes(drawn.read_bytes())
        (b / drawn.name).write_bytes(drawn.read_bytes())
    save(jar_glass(), b / "fairy_jar_glass.png")
    save(jar_cork(), b / "fairy_jar_cork.png")
    save(jar(), i / "fairy_jar.png")
    save(jar(glow=(255, 240, 160)), i / "jar_of_fairy.png")


if __name__ == "__main__":
    main()
