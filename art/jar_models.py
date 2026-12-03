"""Builds the Fairy Jar's block model and a held-jar item model for each of Touhou Mobs' fairies.

A placed jar's fairies are drawn by its block entity with Touhou Mobs' own models. A jar in the hand
or the inventory can't draw an entity, so each kind gets a block model of its fairy made of boxes:
Touhou Mobs' model (snapshotted in fairies/models.json by fairy_snapshot.py), shrunk to fit in the
jar, with each part's turn snapped to what a block model allows (one axis, steps of 22.5 degrees).

Used by gen_content.py.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE / "fairies" / "models.json"

GLASS_FROM, GLASS_TO = [3, 0, 3], [13, 12, 13]
CORK_FROM, CORK_TO = [5, 12, 5], [11, 14, 11]


def jar_elements():
    """The glass and the cork, as block model elements."""
    glass = {f: {"uv": [0, 0, 16, 16], "texture": "#glass"} for f in ("north", "south", "east", "west", "up")}
    glass["down"] = {"uv": [0, 0, 16, 16], "texture": "#glass", "cullface": "down"}
    side = {"uv": [5, 2, 11, 4], "texture": "#cork"}
    cork = {f: dict(side) for f in ("north", "south", "east", "west")}
    cork["up"] = {"uv": [5, 5, 11, 11], "texture": "#cork"}
    cork["down"] = {"uv": [5, 5, 11, 11], "texture": "#cork"}
    return [
        {"from": GLASS_FROM, "to": GLASS_TO, "faces": glass},
        {"from": CORK_FROM, "to": CORK_TO, "faces": cork},
    ]


def _norm(a):
    """An angle in radians, brought into (-pi, pi]."""
    a = math.fmod(a, 2 * math.pi)
    if a > math.pi:
        a -= 2 * math.pi
    elif a <= -math.pi:
        a += 2 * math.pi
    return a


def _snap(deg):
    return max(-45.0, min(45.0, round(deg / 22.5) * 22.5))


def _parts(model):
    """Each part with its pivot and turn in the model's own space (a child's pivot is its parent's
    plus its own; the fairies' parents don't turn)."""
    by_name = {p["name"]: p for p in model["parts"]}

    def pivot(p):
        own = list(p["pivot"])
        if p["parent"]:
            up = pivot(by_name[p["parent"]])
            own = [a + b for a, b in zip(own, up)]
        return own

    for p in model["parts"]:
        rot = [_norm(r) for r in p["rot"]]
        if p["parent"]:
            rot = [a + _norm(b) for a, b in zip(rot, by_name[p["parent"]]["rot"])]
        yield p, pivot(p), rot


def fairy_elements(model, inside=(9.0, 10.5, 9.0), k_max=0.36):
    """The fairy of Touhou Mobs model `model`, facing north (the face an item shows), standing on
    the jar's floor and as big as fits `inside` (x, y, z pixels)."""
    tw, th = model["tex"]
    su, sv = 16.0 / tw, 16.0 / th
    boxes = []
    for p, piv, rot in _parts(model):
        for c in p["cubes"]:
            g = c["grow"]
            lo = [piv[i] + c["origin"][i] - g for i in range(3)]
            hi = [piv[i] + c["origin"][i] + c["size"][i] + g for i in range(3)]
            boxes.append((p, piv, rot, c, lo, hi))
    mn = [min(b[4][i] for b in boxes) for i in range(3)]
    mx = [max(b[5][i] for b in boxes) for i in range(3)]
    k = min(k_max, *(inside[i] / (mx[i] - mn[i]) for i in range(3)))
    # Model space has y down and the fairy facing -z; turned to face north in a block that is
    # (x, y, z) -> (-x, -y, z), a half turn about z.
    cx, cz = 8 + k * (mn[0] + mx[0]) / 2, 8 - k * (mn[2] + mx[2]) / 2
    by = 1.0 + k * mx[1]

    def at(v):
        return [round(cx - k * v[0], 4), round(by - k * v[1], 4), round(cz + k * v[2], 4)]

    out = []
    for p, piv, rot, c, lo, hi in boxes:
        a, b = at(lo), at(hi)
        frm = [min(a[i], b[i]) for i in range(3)]
        to = [max(a[i], b[i]) for i in range(3)]
        u, v = c["tex"]
        dx, dy, dz = c["size"]
        faces = {
            "east": [u, v + dz, u + dz, v + dz + dy],                       # its right side
            "north": [u + dz, v + dz, u + dz + dx, v + dz + dy],            # its front
            "west": [u + dz + dx, v + dz, u + 2 * dz + dx, v + dz + dy],    # its left side
            "south": [u + 2 * dz + dx, v + dz, u + 2 * dz + 2 * dx, v + dz + dy],
            "up": [u + dz + dx, v + dz, u + dz, v],
            "down": [u + dz + 2 * dx, v, u + dz + dx, v + dz],
        }
        if c["mirror"]:
            faces["east"], faces["west"] = faces["west"], faces["east"]
            faces = {f: [q[2], q[1], q[0], q[3]] for f, q in faces.items()}
        el = {
            "from": frm,
            "to": to,
            "faces": {f: {"uv": [round(q[0] * su, 4), round(q[1] * sv, 4), round(q[2] * su, 4), round(q[3] * sv, 4)],
                          "texture": "#fairy"} for f, q in faces.items()},
        }
        # The block's turn of each model axis under the half turn about z: x and y flip, z stays.
        axis = max(range(3), key=lambda i: abs(rot[i]))
        deg = math.degrees(rot[axis]) * (-1, -1, 1)[axis]
        angle = _snap(deg)
        if abs(rot[axis]) > math.radians(5) and angle != 0:
            el["rotation"] = {"origin": at(piv), "axis": "xyz"[axis], "angle": angle}
        out.append(el)
    return out


def snapshot():
    return json.loads(SNAPSHOT.read_text(encoding="utf-8"))
