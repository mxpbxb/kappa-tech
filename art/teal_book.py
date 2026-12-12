"""Recolour a book texture's cover teal (hue 182), keeping the pages and dark outline.
Usage: teal_book.py in.png out.png big.png  (big = 16x nearest-neighbour preview)"""
import colorsys, subprocess, sys

src, out, big = sys.argv[1:4]
w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=width,height", "-of", "csv=p=0", src],
                               capture_output=True, text=True, check=True).stdout.strip().split(","))
raw = bytearray(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                               capture_output=True, check=True).stdout)
for i in range(0, len(raw), 4):
    r, g, b, a = raw[i:i + 4]
    if a == 0:
        continue
    _, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s < 0.25:
        continue
    r2, g2, b2 = colorsys.hsv_to_rgb(182 / 360, s, v)
    raw[i:i + 3] = bytes((round(r2 * 255), round(g2 * 255), round(b2 * 255)))
for path, scale in ((out, ""), (big, "scale=256:256:flags=neighbor")):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-i", "-"]
    if scale:
        cmd += ["-vf", scale]
    subprocess.run(cmd + ["-pix_fmt", "rgba", path], input=bytes(raw), check=True)
print("ok")
