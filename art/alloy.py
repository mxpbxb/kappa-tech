"""Kappa Alloy from Touhou Items' star item: its shading mapped onto the Kappa Cell's teals.
The Upgraded Kappa Alloy is the same with a green border round the star.
Usage: alloy.py star.png kappa_alloy.png upgraded_kappa_alloy.png"""
import subprocess, sys

src, out, out2 = sys.argv[1:4]


def load(path):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                     "stream=width,height", "-of", "csv=p=0", path],
                                    capture_output=True, text=True, check=True).stdout.strip().split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         capture_output=True, check=True).stdout
    return w, h, bytearray(raw)


def save(path, w, h, raw):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}",
                    "-i", "-", "-pix_fmt", "rgba", path], input=bytes(raw), check=True)


# The cell's teals, dark to light.
RAMP = [(0x1c, 0x27, 0x28), (0x2f, 0x62, 0x63), (0x4b, 0x9a, 0x9c), (0x4d, 0xa5, 0xa8), (0x8f, 0xcf, 0xc9), (0xc9, 0xdf, 0xd0)]
GREEN = (0x32, 0x95, 0x50)


def ramp(t):
    t = max(0.0, min(1.0, t)) * (len(RAMP) - 1)
    i = min(int(t), len(RAMP) - 2)
    f = t - i
    return tuple(round(a + (b - a) * f) for a, b in zip(RAMP[i], RAMP[i + 1]))


w, h, px = load(src)
lums = [0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2] for i in range(0, len(px), 4) if px[i + 3]]
lo, hi = min(lums), max(lums)
for i in range(0, len(px), 4):
    if px[i + 3]:
        l = 0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2]
        px[i:i + 3] = bytes(ramp((l - lo) / ((hi - lo) or 1)))
save(out, w, h, px)

up = bytearray(px)
step = max(1, w // 16)   # one texture pixel on a 16-pixel grid
for y in range(h):
    for x in range(w):
        i = (y * w + x) * 4
        if px[i + 3]:
            continue
        near = any(0 <= x + dx < w and 0 <= y + dy < h and px[((y + dy) * w + x + dx) * 4 + 3]
                   for dx in (-step, 0, step) for dy in (-step, 0, step))
        if near:
            up[i:i + 4] = bytes((*GREEN, 255))
save(out2, w, h, up)
print("star", w, h, "lum", round(lo), round(hi))
