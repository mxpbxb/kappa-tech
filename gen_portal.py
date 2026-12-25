"""The Gensokyo Portal's torii as a Horizonmatica schematic: mod/schematic/gensokyo_portal.nbt and
mod/src/portal_schematic.rs. The rows are the Gensokyo Portal mod's frame (portal.rs), facing south,
with the donation box two blocks in front of the opening's middle."""
import gzip, struct
from pathlib import Path

out = Path(__file__).parent / "mod"
ROWS = [(0, "C   C"), (1, "L   L"), (2, "L   L"), (3, "L   L"), (4, "SPSSSPS"), (5, "<PSGSP>"), (6, "TUVBBBBBWXT")]
LEFT, RIGHT = "east", "west"


def state(c):
    if c == "C":
        return "minecraft:cobbled_deepslate", {}
    if c == "L":
        return "biomesoplenty:stripped_redwood_log", {"axis": "y"}
    if c == "S":
        return "biomesoplenty:redwood_slab", {"type": "bottom"}
    if c == "P":
        return "biomesoplenty:redwood_planks", {}
    if c == "G":
        return "minecraft:gold_block", {}
    if c in "TB":
        return "minecraft:deepslate_tile_slab", {"type": "top" if c == "T" else "bottom"}
    stairs = "biomesoplenty:redwood_stairs" if c in "<>" else "minecraft:deepslate_tile_stairs"
    return stairs, {"half": "bottom" if c in "VW" else "top", "facing": LEFT if c in "<UW" else RIGHT}


def cells():
    out_cells = [((5, 0, 0), "lunatic:donation_box", {})]
    for y, row in ROWS:
        for i, c in enumerate(row):
            x = i - len(row) // 2
            if c == " ":
                out_cells.append(((x + 5, y, 2), "minecraft:air", {}))
            else:
                name, props = state(c)
                out_cells.append(((x + 5, y, 2), name, props))
    return out_cells


def _s(v):
    b = v.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _p(tag, v):
    if tag == 3:
        return struct.pack(">i", v)
    if tag == 8:
        return _s(v)
    if tag == 9:
        kind, items = v
        return bytes([kind]) + struct.pack(">i", len(items)) + b"".join(_p(kind, i) for i in items)
    if tag == 10:
        return b"".join(bytes([t]) + _s(n) + _p(t, x) for n, (t, x) in v.items()) + b"\x00"
    raise ValueError(tag)


def nbt():
    palette, blocks = [], []
    for pos, name, props in cells():
        st = (name, tuple(sorted(props.items())))
        if st not in palette:
            palette.append(st)
        blocks.append({"pos": (9, (3, list(pos))), "state": (3, palette.index(st))})
    pal = []
    for name, props in palette:
        c = {"Name": (8, name)}
        if props:
            c["Properties"] = (10, {k: (8, v) for k, v in props})
        pal.append(c)
    root = {"DataVersion": (3, 5023), "size": (9, (3, [11, 7, 3])), "palette": (9, (10, pal)),
            "blocks": (9, (10, blocks)), "entities": (9, (10, []))}
    return gzip.compress(b"\x0a" + _s("") + _p(10, root), mtime=0)


data = nbt()
(out / "schematic").mkdir(exist_ok=True)
(out / "schematic" / "gensokyo_portal.nbt").write_bytes(data)
(out / "src" / "portal_schematic.rs").write_text(
    "//! The Gensokyo Portal's torii (`gensokyo_portal.nbt`), written by gen_portal.py.\n\n"
    "pub const BYTES: &[u8] = &[\n"
    + "".join("    " + ", ".join(str(b) for b in data[i:i + 20]) + ",\n" for i in range(0, len(data), 20))
    + "];\n", encoding="utf-8")
print(len(cells()), "cells,", len(data), "bytes")
