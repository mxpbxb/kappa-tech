"""Pulls the boiler-family textures towards the Kappa Cell's palette, colour by colour:
dark casing a touch lighter (the cell's #242f30 body), vivid teal muted to the cell's #4da5a8,
bright green to the cell's #329550, pale greys tinted the cell's pale green. Reds and the
near-black holes stay. Usage: remap.py in.png out.png [in out ...]"""
import subprocess, sys, colorsys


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


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def remap(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    deg = h * 360
    if l < 0.07:                                   # holes and deep shadow
        pass
    elif 165 <= deg <= 200 and s >= 0.45:          # vivid teal -> the cell's muted teal
        h, s, l = 182 / 360, clamp(s * 0.52), clamp(0.48 + (l - 0.40) * 0.9)
    elif 110 <= deg <= 150 and s >= 0.40:          # bright green -> the cell's green
        h, s, l = 138 / 360, clamp(s * 0.8), clamp(l * 0.76)
    elif 110 <= deg <= 150 and s >= 0.25:          # mid green
        h, s, l = 138 / 360, clamp(s * 1.1), l
    elif l >= 0.55 and s < 0.2:                    # pale greys -> the cell's pale green
        h, s, l = 138 / 360, clamp(s + 0.10, 0, 0.26), clamp(l * 1.04)
    elif l < 0.30 and s < 0.45 and (160 <= deg <= 200 or s < 0.1):   # dark casing -> the cell's body
        l = clamp(l * 1.14)
    r2, g2, b2 = colorsys.hls_to_rgb(h, l, s)
    return round(r2 * 255), round(g2 * 255), round(b2 * 255)


args = sys.argv[1:]
for src, dst in zip(args[::2], args[1::2]):
    w, h, px = load(src)
    for i in range(0, len(px), 4):
        if px[i + 3]:
            px[i:i + 3] = bytes(remap(*px[i:i + 3]))
    save(dst, w, h, px)
    print("remapped", dst.rsplit("/", 1)[-1])
