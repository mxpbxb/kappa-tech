"""The art of Kappa Tech's higher tiers and its generators, made from art already here or from
Mekanism Generators' (MIT; art/mekanism/), recoloured to the Kappa's colours. Pure Python; writes
art/user/ (which make_art.py copies as it is).

- giga_kappa_alloy: the Kappa Alloy with a gold border round the star (the Upgraded one's is green).
- upgraded_kappa_cell and giga_kappa_cell: the user's Kappa Cell, its outer ring turned red and gold.
- solar_generator: Mekanism's solar generator texture (model by CyanideX), its greys turned the
  Kappa casing's and its blue cells the Kappa teal.
- entity/wind_generator: Mekanism's wind generator texture, the same way: white turned pale Kappa
  teal, dark grey the casing's, the blue wire teal.

usage: generators.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kappa_items import lum, ramp, read, write  # noqa: E402

USER = HERE / "user"
MEK = HERE / "mekanism"

GOLD = [(122, 82, 10), (196, 148, 30), (236, 196, 58), (255, 234, 140)]
RED = [(84, 12, 14), (150, 28, 30), (204, 54, 48), (240, 118, 100)]
# Pale Kappa teal for Mekanism's white, the casing's dark teal-greys for its greys, deep teal for blue.
PALE = [(40, 104, 106), (77, 165, 168), (150, 214, 206), (214, 244, 236)]
CASING = [(14, 22, 22), (28, 42, 42), (44, 62, 60), (70, 94, 90)]
DEEP = [(8, 26, 30), (18, 56, 62), (36, 100, 102), (77, 165, 168)]


def border(src, dst, colour):
    """`src` with a one-pixel border of `colour` round what it draws (as art/alloy.py's green)."""
    w, h, px = read(src)
    out = [list(r) for r in px]
    for y in range(h):
        for x in range(w):
            if px[y][x][3]:
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and px[y + dy][x + dx][3]
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                out[y][x] = colour + (255,)
    write(dst, w, h, out)


def ring(src, dst, stops):
    """`src` with its outermost ring of pixels shaded along `stops` by their lightness."""
    w, h, px = read(src)
    edge = [(x, y) for y in range(h) for x in range(w) if x in (0, w - 1) or y in (0, h - 1)]
    ls = [lum(px[y][x]) for x, y in edge]
    lo, hi = min(ls), max(ls)
    out = [list(r) for r in px]
    for x, y in edge:
        c = px[y][x]
        out[y][x] = ramp(stops, (lum(c) - lo) / ((hi - lo) or 1)) + (c[3],)
    write(dst, w, h, out)


def kappa(src, dst):
    """Mekanism's machine art in Kappa colours: greys by lightness to pale teal or casing, blues to
    deep teal; the green lights stay."""
    w, h, px = read(src)
    out = []
    for row in px:
        line = []
        for c in row:
            if not c[3]:
                line.append(c)
                continue
            l = lum(c)
            spread = max(c[:3]) - min(c[:3])
            if c[2] > c[0] + 20 and c[2] >= c[1]:
                line.append(ramp(DEEP, (l - 10) / 110) + (c[3],))
            elif c[1] > c[0] + 40 and c[1] > c[2] + 40:
                line.append(c)
            elif spread <= 30 and l >= 150:
                line.append(ramp(PALE, (l - 160) / 95) + (c[3],))
            elif spread <= 30:
                line.append(ramp(CASING, (l - 20) / 110) + (c[3],))
            else:
                line.append(c)
        out.append(line)
    write(dst, w, h, out)


def main():
    items = USER / "items"
    border(items / "kappa_alloy.png", items / "giga_kappa_alloy.png", (236, 190, 48))
    ring(USER / "kappa_cell.png", USER / "upgraded_kappa_cell.png", RED)
    ring(USER / "kappa_cell.png", USER / "giga_kappa_cell.png", GOLD)
    kappa(MEK / "solar_generator.png", USER / "solar_generator.png")
    (USER / "entity").mkdir(exist_ok=True)
    kappa(MEK / "wind_generator.png", USER / "entity" / "wind_generator.png")


if __name__ == "__main__":
    main()
