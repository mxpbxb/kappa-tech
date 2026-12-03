"""Recolours Mekanism's chargepad textures: grey pixels take the Kappa casing side, tiled per
pixel, shaded by the grey's lightness. Uses ffmpeg for PNG <-> raw RGBA."""
import subprocess, sys, os, tempfile

MEK = sys.argv[1]      # .../assets/mekanism/textures/block
CASING = sys.argv[2]   # kappa_casing_side.png
OUT = sys.argv[3]      # art/user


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


cw, ch, cas = load(CASING)
assert (cw, ch) == (16, 16)


def grey(r, g, b, a):
    return a > 0 and max(r, g, b) - min(r, g, b) <= 22


def lum(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


for src, dst, recolour in [
    ("models/chargepad.png", "doll_charger_pad.png", True),
    ("models/chargepad_elements.png", "doll_charger_elements.png", True),
    ("models/ports.png", "doll_charger_port.png", True),
    ("models/ports_led.png", "doll_charger_port_led.png", False),
    ("bottom.png", "doll_charger_bottom.png", True),
]:
    w, h, px = load(os.path.join(MEK, src))
    if recolour:
        greys = [lum(*px[i:i + 3]) for i in range(0, len(px), 4) if grey(*px[i:i + 4])]
        mean = sum(greys) / len(greys) if greys else 1
        n = 0
        for y in range(h):
            for x in range(w):
                i = (y * w + x) * 4
                r, g, b, a = px[i:i + 4]
                if not grey(r, g, b, a):
                    continue
                k = min(1.4, max(0.6, lum(r, g, b) / mean)) if mean else 1
                cx, cy = (x * 16 // w) % 16, (y * 16 // h) % 16
                j = (cy * 16 + cx) * 4
                for c in range(3):
                    px[i + c] = max(0, min(255, round(cas[j + c] * k)))
                n += 1
        print(dst, f"{w}x{h}", "recoloured", n, "of", sum(1 for i in range(3, len(px), 4) if px[i]))
    save(os.path.join(OUT, dst), w, h, px)
