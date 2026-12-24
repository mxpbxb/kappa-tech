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


# The power item's P, in its white with its dark red drop shadow below and to the right, in the
# middle of the apple's round body (its shine painted over).
P_MARK = [
    "WWW.",
    "W..W",
    "WWW.",
    "W...",
    "W...",
]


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
    n = len(apple)
    lum = lambda p: p[0] * 0.3 + p[1] * 0.59 + p[2] * 0.11
    # The body: its rows wider than the stem, and its commonest colour.
    rows = [y for y in range(n) if sum(p[3] > 0 for p in apple[y]) > 4]
    cols = [x for x in range(n) if any(apple[y][x][3] > 0 for y in rows)]
    seen = {}
    for y in rows:
        for p in apple[y]:
            if p[3] > 0 and lum(p) > 60:
                seen[p] = seen.get(p, 0) + 1
    body = max(seen, key=seen.get)
    for y in rows:
        for x in range(n):
            if apple[y][x][3] > 0 and lum(apple[y][x]) > 200:
                apple[y][x] = body
    w, h = len(P_MARK[0]), len(P_MARK)
    top = (rows[0] + rows[-1] + 1 - h) // 2
    left = (cols[0] + cols[-1] + 1 - w) // 2
    marks = {(left + x, top + y) for y, line in enumerate(P_MARK) for x, k in enumerate(line) if k == "W"}
    for x, y in marks:
        if (x + 1, y + 1) not in marks and apple[y + 1][x + 1][3] > 0:
            apple[y + 1][x + 1] = c["D"]
    for x, y in marks:
        apple[y][x] = c["W"]
    write(out, apple)


if __name__ == "__main__":
    make(sys.argv[1])
