"""The PE Generator's icon: a Kappa Cell's face, its green ring in the point item's blues, and
Arcadian Dream's power item inside. usage: pegen.py <cell> <point> <power> <out> [<preview>]"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import kappa_items as k
cell, point, power, out = sys.argv[1:5]
_, _, c = k.read(cell)
_, _, p = k.read(point)
_, _, w = k.read(power)
img = [[tuple(px) for px in row] for row in c]
# The point item's frame colours: its darkest and its corner blue.
frame = [tuple(px) for row in p for px in row if px[3] > 0]
dark = min(frame, key=lambda q: sum(q[:3]))
light = sorted({q for q in frame if q[2] > 200 and q[0] > 100 and q[0] < 200}, key=lambda q: q[0])
corner = light[0] if light else (136, 136, 255, 255)
for y in range(16):
    for x in range(16):
        r, g, b, a = img[y][x]
        if a and g > r + 40 and g > b and 1 <= x <= 14 and 1 <= y <= 14:
            ring_corner = x in (2, 13) and y in (2, 13)
            img[y][x] = corner if ring_corner else dark
# The power item, its 12 px face to 8, inside.
for y in range(8):
    for x in range(8):
        sx, sy = 2 + (x * 12 + 6) // 8, 2 + (y * 12 + 6) // 8
        px = tuple(w[sy][sx])
        if px[3] > 0:
            img[4 + y][4 + x] = px
k.write(out, 16, 16, img)
if len(sys.argv) > 5:
    k.write(sys.argv[5], 256, 256, [[img[y // 16][x // 16] for x in range(256)] for y in range(256)])
print("dark", dark, "corner", corner)
