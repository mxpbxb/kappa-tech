"""Kappa Drives' textures: the user's drive face (art/user/kappa_drive.png, also its icon) and side
(kappa_drive_side.png); the face in a rack, its green lights red; and the Upgraded (red) and Giga
(gold) ones from them: the teal frame's colours turned to red or gold, light for light."""
import colorsys, pathlib, struct, sys, zlib


def read(p):
    b = pathlib.Path(p).read_bytes(); i = 8; idat = b""; pal = None; trns = b""
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; t = b[i + 4:i + 8]; d = b[i + 8:i + 8 + n]; i += 12 + n
        if t == b"IHDR": w, h, bd, ct = struct.unpack(">IIBB", d[:10])
        elif t == b"PLTE": pal = [tuple(d[k:k + 3]) for k in range(0, len(d), 3)]
        elif t == b"tRNS": trns = d
        elif t == b"IDAT": idat += d
    assert bd == 8, bd
    raw = zlib.decompress(idat); bpp = {6: 4, 2: 3, 3: 1, 4: 2, 0: 1}[ct]; stride = w * bpp
    rows = []; prev = bytearray(stride); k = 0
    for y in range(h):
        f = raw[k]; line = bytearray(raw[k + 1:k + 1 + stride]); k += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0; c = prev[x - bpp] if x >= bpp else 0; up = prev[x]
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + up) & 255
            elif f == 3: line[x] = (line[x] + (a + up) // 2) & 255
            elif f == 4:
                p = a + up - c; pa, pb, pc = abs(p - a), abs(p - up), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
        prev = line; px = []
        for x in range(w):
            q = line[x * bpp:(x + 1) * bpp]
            if ct == 3: px.append(pal[q[0]] + ((trns[q[0]] if q[0] < len(trns) else 255),))
            elif ct == 6: px.append(tuple(q))
            elif ct == 2: px.append(tuple(q) + (255,))
            elif ct == 4: px.append((q[0],) * 3 + (q[1],))
            else: px.append((q[0],) * 3 + (255,))
        rows.append(px)
    return rows


def write(p, rows):
    h = len(rows); w = len(rows[0])
    raw = b"".join(b"\0" + bytes(c for px in r for c in px) for r in rows)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    pathlib.Path(p).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def frame_colours(rows):
    out = set()
    for r in rows:
        for px in r:
            if px[3] == 0: continue
            hh, s, v = colorsys.rgb_to_hsv(*[c / 255 for c in px[:3]])
            if v > 0.35 and s > 0.3 and 0.4 < hh < 0.6: out.add(px)
    return out


def tint(rows, frame, hue, sat):
    out = []
    for r in rows:
        line = []
        for px in r:
            if px in frame:
                _, s, v = colorsys.rgb_to_hsv(*[c / 255 for c in px[:3]])
                rr, gg, bb = colorsys.hsv_to_rgb(hue, min(1, s * sat), min(1, v * 1.05))
                px = (round(rr * 255), round(gg * 255), round(bb * 255), px[3])
            line.append(px)
        out.append(line)
    return out


def lights(rows, frame):
    """The face's green lights (its teal and green not in the frame) turned red."""
    out = []
    for r in rows:
        line = []
        for px in r:
            if px[3] and px not in frame:
                hh, sat, v = colorsys.rgb_to_hsv(*[c / 255 for c in px[:3]])
                if sat > 0.3 and 0.3 < hh < 0.6:
                    rr, gg, bb = colorsys.hsv_to_rgb(0.0, min(1, sat * 1.2), min(1, v * 1.15))
                    px = (round(rr * 255), round(gg * 255), round(bb * 255), px[3])
            line.append(px)
        out.append(line)
    return out


def textures(user, folder):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    face = read(pathlib.Path(user) / "kappa_drive.png"); side = read(pathlib.Path(user) / "kappa_drive_side.png")
    frame = frame_colours(side)
    racked = lights(face, frame)
    for name, hue, sat in (("kappa_drive", None, 1), ("upgraded_kappa_drive", 0.0, 1.35), ("giga_kappa_drive", 0.125, 1.25)):
        for suffix, rows in (("", face), ("_side", side), ("_rack", racked)):
            write(folder / f"{name}{suffix}.png", rows if hue is None else tint(rows, frame, hue, sat))


if __name__ == "__main__":
    textures(sys.argv[1], sys.argv[2])
