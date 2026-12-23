"""The Kappa Server's three front textures from the user's one (art/user/kappa_server_front.png): the
bottom is it as drawn, the middle is it without the ridge along its bottom, the top is it upside
down. And the server's model parts, facing north."""
import struct
import zlib


def _read(path):
    d = path.read_bytes()
    w, h, depth, kind = struct.unpack(">IIBB", d[16:26])
    assert (w, h, depth, kind) == (16, 16, 8, 6), path
    i, raw = 8, b""
    while i < len(d):
        n, tag = struct.unpack(">I4s", d[i:i + 8])
        if tag == b"IDAT":
            raw += d[i + 8:i + 8 + n]
        i += 12 + n
    raw, rows, prev, st = zlib.decompress(raw), [], bytes(w * 4), w * 4
    for y in range(h):
        f, r = raw[y * (st + 1)], bytearray(raw[y * (st + 1) + 1:(y + 1) * (st + 1)])
        for x in range(st):
            a, b, c = (r[x - 4] if x >= 4 else 0), prev[x], (prev[x - 4] if x >= 4 else 0)
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            paeth = a if pa <= pb and pa <= pc else b if pb <= pc else c
            r[x] = (r[x] + [0, a, b, (a + b) // 2, paeth][f]) & 255
        rows.append(bytes(r))
        prev = r
    return rows


def _write(path, rows):
    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + r for r in rows), 9)) + chunk(b"IEND", b""))


def textures(src, folder):
    rows = _read(src)
    _write(folder / "kappa_server_bottom.png", rows)
    _write(folder / "kappa_server_middle.png", [r[:8] + bytes(48) + r[56:] if y >= 14 else r for y, r in enumerate(rows)])
    _write(folder / "kappa_server_top.png", rows[::-1])


# The shelves' boards over the whole 48 pixels: the top of each, where its cells stand.
SHELVES = (3, 14, 25, 36)
PARTS = ("bottom", "middle", "top")


def _face(frm, to, face, tex):
    (x0, y0, z0), (x1, y1, z1) = frm, to
    uv = {"north": [16 - x1, 16 - y1, 16 - x0, 16 - y0], "south": [x0, 16 - y1, x1, 16 - y0],
          "east": [16 - z1, 16 - y1, 16 - z0, 16 - y0], "west": [z0, 16 - y1, z1, 16 - y0],
          "up": [x0, z0, x1, z1], "down": [x0, 16 - z1, x1, 16 - z0]}[face]
    return {"uv": uv, "texture": tex}


def _box(frm, to, **faces):
    return {"from": frm, "to": to, "faces": {f: _face(frm, to, f, t) for f, t in faces.items()}}


def core(part):
    """All but the side walls: the back, the floor or roof, the shelves and the glass."""
    n = PARTS.index(part)
    els = [_box([0, 0, 14], [16, 16, 16], north="#inside", south="#side")]
    if part == "bottom":
        els.append(_box([0, 0, 0], [16, 2, 14], north="#front", up="#inside", down="#below"))
        els.append(_box([0, 0, 14], [16, 1, 16], down="#below"))
    if part == "top":
        els.append(_box([0, 14, 0], [16, 16, 14], north="#front", down="#inside", up="#above"))
        els.append(_box([0, 15, 14], [16, 16, 16], up="#above"))
    for top in SHELVES:
        y = top - 16 * n
        if 0 < y <= 16:
            els.append(_box([0, y - 1, 3], [16, y, 14], north="#side", up="#side", down="#side"))
    lo, hi = (2 if part == "bottom" else 0), (14 if part == "top" else 16)
    # The glass between the walls, floor and roof, the whole glass texture on it, border and all,
    # so each block's window looks as a glass block does.
    pane = _box([2, lo, 1], [14, hi, 1.02], north="#glass", south="#glass")
    for face in pane["faces"].values():
        face["uv"] = [0, 0, 16, 16]
    els.append(pane)
    return els


def wall(left):
    """The wall on the viewer's left (the block's east when it faces north) or right."""
    x0, x1 = (14, 16) if left else (0, 2)
    outer, inner = ("east", "west") if left else ("west", "east")
    return [_box([x0, 0, 0], [x1, 16, 14], **{"north": "#front", outer: "#side", inner: "#inside"}),
            _box([x0, 0, 14], [x1, 16, 16], **{outer: "#side"})]


def item():
    """The three pieces on one another, for the hand and the inventory."""
    els = []
    for n, part in enumerate(PARTS):
        for e in core(part) + wall(True) + wall(False):
            lift = 16 * n - 16
            faces = {f: {**v, "texture": f"#front_{part}" if v["texture"] == "#front" else v["texture"]}
                     for f, v in e["faces"].items()}
            els.append({"from": [e["from"][0], e["from"][1] + lift, e["from"][2]],
                        "to": [e["to"][0], e["to"][1] + lift, e["to"][2]], "faces": faces})
    return els
