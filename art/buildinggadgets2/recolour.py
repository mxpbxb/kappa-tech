"""Recolours Building Gadgets 2's gadget_building.png in Kappa Tech's colours:
the grey casing takes Kappa Alloy's pale teal, the green screen turns Nitori blue.
gadget_recolour.py IN OUT"""
import colorsys, sys, zlib, struct
sys.path.insert(0, '/home/mxpbx/horizon-dev'); import png

r = png.read(sys.argv[1]); rows = r[2] if isinstance(r, tuple) else r
H, W = len(rows), len(rows[0])
out = []
for y in range(H):
    row = []
    for x in range(W):
        p = rows[y][x]
        c = tuple(p) if len(p) == 4 else tuple(p) + (255,)
        R, G, B, A = c
        h, l, s = colorsys.rgb_to_hls(R / 255, G / 255, B / 255)
        if A == 0:
            row.append(c); continue
        if s < 0.12:  # the casing: grey to Kappa Alloy's teal, same lightness
            h, s = 0.47, 0.28 + 0.2 * (1 - l)
        elif 0.18 < h < 0.42:  # the green screen to Nitori blue
            h, s = 0.55, min(1.0, s * 1.05)
        nr, ng, nb = colorsys.hls_to_rgb(h, l, s)
        row.append((round(nr * 255), round(ng * 255), round(nb * 255), A))
    out.append(row)
raw = b''.join(b'\0' + bytes(v for p in row for v in p) for row in out)
def ch(t, c): return struct.pack('>I', len(c)) + t + c + struct.pack('>I', zlib.crc32(t + c))
open(sys.argv[2], 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
print(W, H)
