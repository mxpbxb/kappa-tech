"""The PE Apple's icon: the old golden apple (art/pe_apple/golden_apple.png) tinged toward the
red of Arcadian Dream's power item, with the power item's P on it in the power item's own colours
(art/pe_apple/power_item.png)."""
import colorsys, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from drive import read, write  # noqa: E402

HERE = pathlib.Path(__file__).parent / "pe_apple"


def tinge(px, toward=0.3):
    r, g, b, a = px
    if a == 0:
        return px
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s < 0.15:
        return px
    h = h * toward if h < 0.5 else h
    s = min(1.0, s * 1.08)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (round(r * 255), round(g * 255), round(b * 255), a)


# The power item's P, in its white, drawn on the apple's face clear of its shine.
P_MARK = [
    "WWW.",
    "W..W",
    "WWW.",
    "W...",
    "W...",
]
AT = (8, 8)


def colours(power):
    seen = {}
    for row in power:
        for p in row:
            if p[3] > 0:
                seen[p] = seen.get(p, 0) + 1
    lum = lambda p: p[0] * 0.3 + p[1] * 0.59 + p[2] * 0.11
    white = max(seen, key=lum)
    dark = min((p for p in seen if p[0] > p[1] + 40), key=lum)
    return {"W": white, "D": dark}


def make(out):
    apple = [[tinge(p) for p in row] for row in read(HERE / "golden_apple.png")]
    c = colours(read(HERE / "power_item.png"))
    for y, line in enumerate(P_MARK):
        for x, k in enumerate(line):
            if k in c and apple[AT[1] + y][AT[0] + x][3] > 0:
                apple[AT[1] + y][AT[0] + x] = c[k]
    write(out, apple)


if __name__ == "__main__":
    make(sys.argv[1])
