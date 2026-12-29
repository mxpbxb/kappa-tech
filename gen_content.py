"""Writes the `assets/` and `data/` of the mod `kappa_tech` (in `mod/`): the Kappa machines'
blocks, the jars, the flower and the extracts, their art (drawn by art/make_art.py), recipes and
names.

usage: gen_content.py

What the machines do is in `mod/src/machines.rs`.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

NS = "kappa_tech"
HERE = Path(__file__).resolve().parent
out = HERE / "mod"
for tree in ("assets", "data"):
    if (out / tree).exists():
        shutil.rmtree(out / tree)
oa, od = out / "assets" / NS, out / "data" / NS


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


subprocess.run([sys.executable, "-I", str(HERE / "art" / "make_art.py"), str(oa / "textures")], check=True)
# Horizon GUI Kit's textures (Mekanism's GUI elements, MIT; art/gui_kit/LICENSE-MEKANISM), for gui_kit.rs.
shutil.copytree(HERE / "art" / "gui_kit", oa / "textures" / "gui" / "kit", ignore=shutil.ignore_patterns("LICENSE*"))
(oa / "licenses").mkdir(parents=True, exist_ok=True)
(oa / "licenses" / "mekanism-gui.txt").write_bytes((HERE / "art" / "gui_kit" / "LICENSE-MEKANISM").read_bytes())
lang = {}

# ---- Blocks: id, name, front texture or None (a block the same all round), light ----
BLOCKS = [
    ("kappa_extractor", "Kappa Extractor", "front", 0),
    ("kappa_boiler", "Kappa Boiler", "front", 7),
    ("moisture_turbine", "Moisture Turbine", "front", 0),
    ("metallurgic_infuser", "Metallurgic Infuser", "front", 0),
    ("vexp_converter", "VEXP Converter", None, 0),
    ("kappa_terminal", "Kappa Terminal", "front", 0),
]
# Faces the user drew (art/user/), over the drawn-by-code ones. The Kappa casing's side, bottom
# and top are shared: a block that uses them names them here.
CASING = {"south": f"{NS}:block/kappa_casing_side", "east": f"{NS}:block/kappa_casing_side",
          "west": f"{NS}:block/kappa_casing_side", "up": f"{NS}:block/kappa_casing_top",
          "down": f"{NS}:block/kappa_casing_bottom", "particle": f"{NS}:block/kappa_casing_side"}
DRAWN = {
    "kappa_extractor": {**CASING, "north": f"{NS}:block/kappa_extractor_front"},
    "kappa_boiler": {**CASING, "north": f"{NS}:block/kappa_boiler_front"},
    "moisture_turbine": {**CASING, "north": f"{NS}:block/moisture_turbine_front"},
    "metallurgic_infuser": {**CASING, "north": f"{NS}:block/metallurgic_infuser_front"},
    "vexp_converter": {k: f"{NS}:block/vexp_converter" for k in ("north", "south", "east", "west", "up", "down", "particle")},
    "kappa_terminal": {**CASING, "north": f"{NS}:block/kappa_terminal_front"},
}
for block, name, front, light in BLOCKS:
    write(od / "horizon" / "block" / f"{block}.json", {
        # A block with a front faces the player who sets it down, as a carved pumpkin does.
        "template": "minecraft:carved_pumpkin" if front else "minecraft:iron_block",
        "properties": {"hardness": 3.5, "explosion_resistance": 6.0, "sounds": "minecraft:iron_block",
                       "light": light, "requires_tool": False},
        "item": True,
    })
    side, top = f"{NS}:block/{block}_side", f"{NS}:block/{block}_top"
    textures = {"north": f"{NS}:block/{block}_{front}" if front else side, "south": side, "east": side,
                "west": side, "up": top, "down": top, "particle": side}
    textures.update(DRAWN.get(block, {}))
    write(oa / "models" / "block" / f"{block}.json", {"parent": "minecraft:block/cube", "textures": textures})
    write(oa / "models" / "item" / f"{block}.json", {"parent": f"{NS}:block/{block}"})
    write(oa / "items" / f"{block}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:block/{block}"}})
    if front:
        write(oa / "blockstates" / f"{block}.json", {"variants": {
            f"facing={f}": {"model": f"{NS}:block/{block}", **({"y": y} if y else {})}
            for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))}})
    else:
        write(oa / "blockstates" / f"{block}.json", {"variants": {"": {"model": f"{NS}:block/{block}"}}})
    write(od / "loot_table" / "blocks" / f"{block}.json", {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item", "name": f"{NS}:{block}"}]}]})
    lang[f"block.{NS}.{block}"] = name
    lang[f"item.{NS}.{block}"] = name

# ---- Doll Charger: Mekanism's chargepad (MIT; model by CyanideX), in the Kappa casing ----
PAD = 1 / 16
STAND = {"north": [4 / 16, PAD, 11 / 16, 12 / 16, 12 / 16, 1.0], "south": [4 / 16, PAD, 0.0, 12 / 16, 12 / 16, 5 / 16],
         "east": [0.0, PAD, 4 / 16, 5 / 16, 12 / 16, 12 / 16], "west": [11 / 16, PAD, 4 / 16, 1.0, 12 / 16, 12 / 16]}
charger_shapes = {"properties": ["facing"],
                  "values": {f: [[0.0, 0.0, 0.0, 1.0, PAD, 1.0], box] for f, box in STAND.items()}}
write(od / "horizon" / "block" / "doll_charger.json", {
    "template": "minecraft:stonecutter",
    "properties": {"hardness": 3.5, "explosion_resistance": 6.0, "sounds": "minecraft:iron_block",
                   "light": 4, "requires_tool": False},
    "item": True,
    "shapes": charger_shapes,
    "collision_shapes": charger_shapes,
})
write(oa / "models" / "block" / "doll_charger.json", json.loads((HERE / "art" / "mekanism" / "doll_charger.json").read_text()))
write(oa / "models" / "item" / "doll_charger.json", {"parent": f"{NS}:block/doll_charger"})
write(oa / "items" / "doll_charger.json", {"model": {"type": "minecraft:model", "model": f"{NS}:block/doll_charger"}})
write(oa / "blockstates" / "doll_charger.json", {"variants": {
    f"facing={f}": {"model": f"{NS}:block/doll_charger", **({"y": y} if y else {})}
    for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))}})
write(od / "loot_table" / "blocks" / "doll_charger.json", {"type": "minecraft:block", "pools": [{
    "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
    "entries": [{"type": "minecraft:item", "name": f"{NS}:doll_charger"}]}]})
lang[f"block.{NS}.doll_charger"] = "Doll Charger"
lang[f"item.{NS}.doll_charger"] = "Doll Charger"

# ---- The Faith Shrine: Touhou Little Maid's shrine model (CC BY-NC-SA 4.0, art/littlemaid/)
# in Touhou Items' own block textures, unchanged (art/touhou-items/): Mountain of Faith's onbashira,
# shimenawa and holy stones. Its faith is its owner's pool, not the block's, so it drops as any
# block. Its menu (shrine.rs) shows the pool and sends it to other players. ----
TI_TEX = ["onbashira_pillar_side", "onbashira_pillar_end", "holy_stone_all", "rope_block_side", "rope_block_end",
          "paper_block_all", "compact_stone_all"]
(oa / "textures" / "block" / "faith").mkdir(parents=True, exist_ok=True)
for t in TI_TEX:
    shutil.copyfile(HERE / "art" / "touhou-items" / f"{t}.png", oa / "textures" / "block" / "faith" / f"{t}.png")


def faith_tex(t):
    return f"{NS}:block/faith/{t}"


def auto_faces(frm, to, tex):
    # Each face cut from its texture where the face lies, as vanilla does without uvs.
    (x0, y0, z0), (x1, y1, z1) = frm, to
    uv = {"north": [16 - x1, 16 - y1, 16 - x0, 16 - y0], "south": [x0, 16 - y1, x1, 16 - y0],
          "east": [16 - z1, 16 - y1, 16 - z0, 16 - y0], "west": [z0, 16 - y1, z1, 16 - y0],
          "up": [x0, z0, x1, z1], "down": [x0, 16 - z1, x1, 16 - z0]}
    out = {}
    for face, box in uv.items():
        t = tex[face] if isinstance(tex, dict) else tex
        a, b, c, d = box
        # Parts above the block or past its sides take the texture's nearest 16.
        if c - a > 16 or a < 0 or c > 16:
            w = min(c - a, 16); a, c = 0, w
        if d - b > 16 or b < 0 or d > 16:
            h = min(d - b, 16); b, d = 0, h
        out[face] = {"uv": [a, b, c, d], "texture": t}
    return out


# The shrine's cubes in Little Maid's model, and the texture each is now made of.
_geo = json.loads((HERE / "art" / "littlemaid" / "shrine.geo.json").read_text())["minecraft:geometry"][0]["bones"][0]["cubes"]
_wood, _end = "#wood", "#wood_end"
SHRINE_LOOK = [
    "#stone",                                                   # the plinth
    "#stone",                                                   # under the step (hidden)
    {"north": "#holy", "south": "#holy", "east": "#holy", "west": "#holy", "up": _end, "down": "#stone"},  # the step
    "#paper",                                                   # the sanctum's core (hidden)
    {"north": "#paper", "south": _wood, "east": _wood, "west": _wood, "up": _end, "down": _end},  # the sanctum
    _end,                                                       # the eaves
    _wood, _wood,                                               # the roof
    {"north": "#rope_end", "south": "#rope_end", "east": "#rope", "west": "#rope", "up": "#rope", "down": "#rope"},  # the ridge
]
elements = []
for cube, tex in zip(_geo, SHRINE_LOOK):
    ox, oy, oz = cube["origin"]; sx, sy, sz = cube["size"]
    frm, to = [ox + 8, oy, oz + 8], [ox + 8 + sx, oy + sy, oz + 8 + sz]
    e = {"from": frm, "to": to, "faces": auto_faces(frm, to, tex)}
    if "rotation" in cube:
        px, py, pz = cube["pivot"]
        # Bedrock to Java: the z turn keeps its sign.
        e["rotation"] = {"angle": cube["rotation"][2], "axis": "z", "origin": [px + 8, py, pz + 8]}
    elements.append(e)
write(oa / "models" / "block" / "faith_shrine.json", {
    "parent": "minecraft:block/block",
    "textures": {"particle": faith_tex("onbashira_pillar_side"), "wood": faith_tex("onbashira_pillar_side"),
                 "wood_end": faith_tex("onbashira_pillar_end"), "holy": faith_tex("holy_stone_all"),
                 "rope": faith_tex("rope_block_side"), "rope_end": faith_tex("rope_block_end"),
                 "paper": faith_tex("paper_block_all"), "stone": faith_tex("compact_stone_all")},
    "elements": elements,
})
write(od / "horizon" / "block" / "faith_shrine.json", {
    "template": "minecraft:iron_block",
    "properties": {"hardness": 2.0, "explosion_resistance": 6.0, "sounds": "minecraft:oak_planks", "light": 7,
                   "requires_tool": False},
    "shapes": {"default": [[0.0, 0.0, 0.0, 1.0, 1.0, 1.0]]},
    "item": True,
})
write(oa / "items" / "faith_shrine.json", {"model": {"type": "minecraft:model", "model": f"{NS}:block/faith_shrine"}})
write(oa / "blockstates" / "faith_shrine.json", {"variants": {"": {"model": f"{NS}:block/faith_shrine"}}})
write(od / "loot_table" / "blocks" / "faith_shrine.json", {"type": "minecraft:block", "pools": [{
    "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
    "entries": [{"type": "minecraft:item", "name": f"{NS}:faith_shrine"}]}]})
lang[f"block.{NS}.faith_shrine"] = lang[f"item.{NS}.faith_shrine"] = "Faith Shrine"

# ---- The Kappa Cells: the user's texture on every face, the Upgraded one's border red and the
# Giga one's gold (art/generators.py). No loot table: breaking one drops it with its energy, from
# the code. Its menu shows its energy (`mod/src/cell.rs`). ----
CELLS = [("kappa_cell", "Kappa Cell", "common"), ("upgraded_kappa_cell", "Upgraded Kappa Cell", "uncommon"),
         ("giga_kappa_cell", "Giga Kappa Cell", "epic"),
         # Creative only, no recipe: the Giga Kappa Cell's own texture.
         ("creative_kappa_cell", "Creative Kappa Cell", "epic"), ("infinite_kappa_cell", "Infinite Kappa Cell", "epic")]
CELL_TEXTURE = {"creative_kappa_cell": "giga_kappa_cell", "infinite_kappa_cell": "giga_kappa_cell"}
for cell, name, rarity in CELLS:
    write(od / "horizon" / "block" / f"{cell}.json", {
        "template": "minecraft:iron_block",
        "properties": {"hardness": 3.5, "explosion_resistance": 6.0, "sounds": "minecraft:iron_block",
                       "requires_tool": False},
        "item": True,
    })
    write(oa / "models" / "block" / f"{cell}.json",
          {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{CELL_TEXTURE.get(cell, cell)}"}})
    write(oa / "items" / f"{cell}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:block/{cell}"}})
    write(oa / "blockstates" / f"{cell}.json", {"variants": {"": {"model": f"{NS}:block/{cell}"}}})
    write(od / "horizon" / "menu" / f"{cell}.json", {"slots": 1, "data_slots": 4})
    lang[f"block.{NS}.{cell}"] = lang[f"item.{NS}.{cell}"] = lang[f"container.{NS}.{cell}"] = name

# ---- The Kappa Server: a rack of Kappa Cells, three blocks tall (art/server.py). Its lowest block
# keeps the cells; the two over it are `kappa_server_upper`. Racks beside one another facing the
# same way join: the walls between them go (`left`, `right`) and their power is one
# (`mod/src/server.rs`). ----
sys.path.insert(0, str(HERE / "art"))
import server as server_art  # noqa: E402

server_art.textures(HERE / "art" / "user" / "kappa_server_front.png", oa / "textures" / "block")
SERVER_TEX = {"side": f"{NS}:block/kappa_casing_side", "below": f"{NS}:block/kappa_casing_bottom",
              "above": f"{NS}:block/kappa_casing_top", "inside": "minecraft:block/quartz_block_side",
              "glass": "minecraft:block/glass", "particle": f"{NS}:block/kappa_casing_side"}
SERVER_PROPS = {"facing": {"type": "enum", "values": ["north", "south", "west", "east"]},
                "left": {"type": "boolean"}, "right": {"type": "boolean"}}
for block, props, default in (
    ("kappa_server", SERVER_PROPS, {"facing": "north", "left": "false", "right": "false"}),
    ("kappa_server_upper", {**SERVER_PROPS, "part": {"type": "enum", "values": ["middle", "top"]}, "drives": {"type": "boolean"}},
     {"facing": "north", "left": "false", "right": "false", "part": "middle", "drives": "false"}),
):
    write(od / "horizon" / "block" / f"{block}.json", {
        "template": "minecraft:iron_block",
        "properties": {"hardness": 3.5, "explosion_resistance": 6.0, "sounds": "minecraft:iron_block",
                       "requires_tool": False},
        "state_properties": props,
        "default_state": default,
        "shapes": {"default": [[0.0, 0.0, 0.0, 1.0, 1.0, 1.0]]},
        "item": block == "kappa_server",
        **({} if block == "kappa_server" else {"pick_item": f"{NS}:kappa_server"}),
    })
    lang[f"block.{NS}.{block}"] = "Kappa Server"
for part in server_art.PARTS:
    tex = {**SERVER_TEX, "front": f"{NS}:block/kappa_server_{part}"}
    for name, els in (("core", server_art.core(part)), ("left", server_art.wall(True)), ("right", server_art.wall(False))):
        write(oa / "models" / "block" / f"kappa_server_{part}_{name}.json",
              {"parent": "minecraft:block/block", "textures": tex, "elements": els})
    if part == "top":
        write(oa / "models" / "block" / "kappa_server_top_core_drives.json",
              {"parent": "minecraft:block/block", "textures": {**tex, "above": f"{NS}:block/kappa_casing_top_drives"},
               "elements": server_art.core(part)})


def server_states(parts):
    cases = []
    for part, when in parts:
        for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
            turn = {"y": y} if y else {}
            at = {"facing": f, **when}
            if part == "top":
                for drives, model in (("false", "top_core"), ("true", "top_core_drives")):
                    cases.append({"when": {**at, "drives": drives}, "apply": {"model": f"{NS}:block/kappa_server_{model}", **turn}})
            else:
                cases.append({"when": at, "apply": {"model": f"{NS}:block/kappa_server_{part}_core", **turn}})
            for side in ("left", "right"):
                cases.append({"when": {**at, side: "false"}, "apply": {"model": f"{NS}:block/kappa_server_{part}_{side}", **turn}})
    return {"multipart": cases}


write(oa / "blockstates" / "kappa_server.json", server_states([("bottom", {})]))
write(oa / "blockstates" / "kappa_server_upper.json", server_states([("middle", {"part": "middle"}), ("top", {"part": "top"})]))
write(oa / "models" / "item" / "kappa_server.json", {
    "parent": "minecraft:block/block",
    "textures": {**SERVER_TEX, **{f"front_{p}": f"{NS}:block/kappa_server_{p}" for p in server_art.PARTS}},
    "elements": server_art.item(),
    "display": {"gui": {"rotation": [30, 225, 0], "scale": [0.32, 0.32, 0.32]},
                "ground": {"translation": [0, 3, 0], "scale": [0.2, 0.2, 0.2]},
                "fixed": {"scale": [0.33, 0.33, 0.33]},
                "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.25, 0.25, 0.25]},
                "firstperson_righthand": {"rotation": [0, 135, 0], "scale": [0.25, 0.25, 0.25]},
                "firstperson_lefthand": {"rotation": [0, 135, 0], "scale": [0.25, 0.25, 0.25]}},
})
write(oa / "items" / "kappa_server.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/kappa_server"}})
write(od / "loot_table" / "blocks" / "kappa_server.json", {"type": "minecraft:block", "pools": [{
    "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
    "entries": [{"type": "minecraft:item", "name": f"{NS}:kappa_server"}]}]})
write(od / "loot_table" / "blocks" / "kappa_server_upper.json", {"type": "minecraft:block", "pools": []})
write(od / "horizon" / "menu" / "kappa_server.json", {"slots": 30, "data_slots": 15})
lang[f"item.{NS}.kappa_server"] = lang[f"container.{NS}.kappa_server"] = "Kappa Server"

# ---- Mekanism Generators' Solar and Wind Generators (MIT), in Kappa colours (art/generators.py).
# The solar one is CyanideX's model; the wind one's tower is drawn by its block entity
# (`mod/src/wind.rs`), and in hand is a small model of it built from the same parts. ----
FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))
GENERATORS = [
    ("solar_generator", "Solar Generator", {"default": [[0.0, 0.0, 0.0, 1.0, 0.5, 1.0]]}),
    ("wind_generator", "Wind Generator", {"default": [[0.0, 0.0, 0.0, 1.0, 2 / 16, 1.0],
                                                      [5.5 / 16, 0.0, 5.5 / 16, 10.5 / 16, 1.0, 10.5 / 16]]}),
]
for gen, name, shape in GENERATORS:
    write(od / "horizon" / "block" / f"{gen}.json", {
        "template": "minecraft:stonecutter",
        "properties": {"hardness": 3.5, "explosion_resistance": 6.0, "sounds": "minecraft:iron_block",
                       "requires_tool": False},
        "item": True,
        "shapes": shape,
        "collision_shapes": shape,
    })
    write(oa / "items" / f"{gen}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/{gen}"}})
    write(oa / "blockstates" / f"{gen}.json", {"variants": {
        f"facing={f}": {"model": f"{NS}:block/{gen}", **({"y": y} if y else {})} for f, y in FACINGS}})
    write(od / "loot_table" / "blocks" / f"{gen}.json", {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item", "name": f"{NS}:{gen}"}]}]})
    lang[f"block.{NS}.{gen}"] = lang[f"item.{NS}.{gen}"] = name
solar = json.loads((HERE / "art" / "mekanism" / "solar_generator.json").read_text())
solar["textures"] = {"particle": f"{NS}:block/solar_generator", "all": f"{NS}:block/solar_generator"}
write(oa / "models" / "block" / "solar_generator.json", solar)
write(oa / "models" / "item" / "solar_generator.json", {"parent": f"{NS}:block/solar_generator", "display": {
    "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "firstperson_righthand": {"rotation": [25, 45, 0], "scale": [0.5, 0.5, 0.5]},
    "firstperson_lefthand": {"rotation": [25, -45, 0], "scale": [0.5, 0.5, 0.5]},
    "ground": {"translation": [0, 3, 0], "scale": [0.5, 0.5, 0.5]},
    "gui": {"rotation": [25, 45, 0], "scale": [0.7, 0.7, 0.7]}}})
# The wind generator's block draws nothing itself (its block entity draws the tower).
write(oa / "models" / "block" / "wind_generator.json", {"textures": {"particle": f"{NS}:block/kappa_casing_side"}})


def wind_item_elements():
    """Mekanism's wind generator parts (from `mod/src/wind.rs`) as model elements, a quarter size:
    each part's box placed as Mekanism's renderer places it (turned half round about z, so x and
    y flip), on the 256 x 256 texture's box layout. The small leans are left out; the blades are
    set at 45 degrees from straight down, the nearest a model element turns to their 60."""
    import re
    src = (out / "src" / "wind.rs").read_text()
    num = r"(-?[\d.]+)"
    row = re.compile(r'\("(\w+)", \[(\d+), (\d+)\], \[' + r", ".join([num] * 3) + r"\], \[" + r", ".join([num] * 3)
                     + r"\], \[" + r", ".join([num] * 3) + r"\], \[" + r", ".join([num] * 3) + r"\]\)")
    s, els = 0.27, []
    for m in row.finditer(src):
        name, u, v = m.group(1), int(m.group(2)), int(m.group(3))
        ox, oy, oz, w, h, d, px, py, pz, rx, ry, rz = map(float, m.groups()[3:])
        lo = [8 - (px + ox + w), 24 - (py + oy + h), 8 + pz + oz]
        hi = [8 - (px + ox), 24 - (py + oy), 8 + pz + oz + d]
        sc = lambda p: [round(8 + (p[0] - 8) * s, 4), round(p[1] * s, 4), round(8 + (p[2] - 8) * s, 4)]
        k = 1 / 16
        faces = {
            "north": [u + d, v + d, u + d + w, v + d + h], "east": [u, v + d, u + d, v + d + h],
            "south": [u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h], "west": [u + d + w, v + d, u + 2 * d + w, v + d + h],
            "up": [u + d + w, v + d, u + d, v], "down": [u + d + 2 * w, v, u + d + w, v + d],
        }
        el = {"from": sc(lo), "to": sc(hi),
              "faces": {f: {"uv": [round(c * k, 4) for c in uv], "texture": "#all"} for f, uv in faces.items()}}
        if name.startswith("blade") and abs(rz) > 0.5:
            el["rotation"] = {"angle": 45 if rz > 0 else -45, "axis": "z", "origin": sc([8 - px, 24 - py, 8 + pz])}
        els.append(el)
    assert len(els) == 21, len(els)
    return els


write(oa / "models" / "item" / "wind_generator.json", {
    "textures": {"all": f"{NS}:block/wind_generator", "particle": f"{NS}:block/kappa_casing_side"},
    "elements": wind_item_elements(),
    "display": {"gui": {"rotation": [30, 225, 0], "translation": [0, -3.5, 0], "scale": [0.6, 0.6, 0.6]},
                "ground": {"translation": [0, 3, 0], "scale": [0.5, 0.5, 0.5]},
                "fixed": {"translation": [0, -3.5, 0], "scale": [0.9, 0.9, 0.9]},
                "thirdperson_righthand": {"rotation": [25, 45, 0], "translation": [0, 2.5, 0], "scale": [0.7, 0.7, 0.7]},
                "thirdperson_lefthand": {"rotation": [25, 45, 0], "translation": [0, 2.5, 0], "scale": [0.7, 0.7, 0.7]},
                "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, -2.5, 0], "scale": [0.4, 0.4, 0.4]},
                "firstperson_lefthand": {"rotation": [0, 45, 0], "translation": [0, -2.5, 0], "scale": [0.4, 0.4, 0.4]}},
})
write(od / "horizon" / "menu" / "metallurgic_infuser.json", {"slots": 3, "data_slots": 5})
lang[f"container.{NS}.metallurgic_infuser"] = "Metallurgic Infuser"
write(od / "horizon" / "menu" / "vexp_converter.json", {"slots": 2, "data_slots": 4})
lang[f"container.{NS}.vexp_converter"] = "VEXP Converter"
# The Kappa Terminal's menu: a crafting table's grid (0 to 8) and result (9); the network's items
# are drawn over its screen by the code (`mod/src/terminal.rs`).
write(od / "horizon" / "menu" / "kappa_terminal.json", {"slots": 16, "crafting": {"grid": 0, "result": 9}})
lang[f"container.{NS}.kappa_terminal"] = "Kappa Terminal"

# ---- Iron Chests' chests (their textures, GPL-3.0): a chest model over the 64 x 64 chest texture,
# facing the player as a stonecutter does. Upgraded in place by the code (`mod/src/chests.rs`). ----
CHESTS = [
    # id, name, slots, hardness, explosion resistance, particle
    ("iron_chest", "Iron Chest", 54, 3.0, 6.0, f"{NS}:block/chest/iron_break"),
    ("gold_chest", "Gold Chest", 81, 3.0, 6.0, f"{NS}:block/chest/gold_break"),
    ("diamond_chest", "Diamond Chest", 108, 3.0, 6.0, f"{NS}:block/chest/diamond_break"),
    ("obsidian_chest", "Obsidian Chest", 108, 10.0, 1200.0, "minecraft:block/obsidian"),
    ("netherite_chest", "Netherite Chest", 108, 10.0, 1200.0, "minecraft:block/netherite_block"),
]


def chest_uv(u1, v1, u2, v2):
    """A face of the 64 x 64 chest texture, in the model's 16ths."""
    return [u1 / 4, v1 / 4, u2 / 4, v2 / 4]


def chest_elements():
    """Vanilla's chest (base, lid and lock) facing north. The chest texture is drawn upside down
    (the entity model is turned over), so the sides read it turned half round."""
    def faces(spec):
        return {f: {"uv": chest_uv(*uv), "texture": "#chest"} for f, uv in spec.items()}
    base = faces({"down": (14, 19, 28, 33), "north": (56, 43, 42, 33), "south": (28, 43, 14, 33),
                  "west": (14, 43, 0, 33), "east": (42, 43, 28, 33)})
    # The lid's sides lose the row the base's top overlaps in the entity model.
    lid = faces({"up": (28, 0, 42, 14), "north": (56, 19, 42, 15), "south": (28, 19, 14, 15),
                 "west": (14, 19, 0, 15), "east": (42, 19, 28, 15)})
    lock = faces({"north": (6, 5, 4, 1), "east": (4, 5, 3, 1), "west": (1, 5, 0, 1), "up": (1, 0, 3, 1),
                  "down": (3, 0, 5, 1)})
    return [{"from": [1, 0, 1], "to": [15, 10, 15], "faces": base},
            {"from": [1, 10, 1], "to": [15, 14, 15], "faces": lid},
            {"from": [7, 7, 0], "to": [9, 11, 1], "faces": lock}]


CHEST_SHAPE = {"default": [[1 / 16, 0.0, 1 / 16, 15 / 16, 14 / 16, 15 / 16]]}
for chest, name, slots, hardness, resistance, particle in CHESTS:
    write(od / "horizon" / "block" / f"{chest}.json", {
        "template": "minecraft:stonecutter",
        "properties": {"hardness": hardness, "explosion_resistance": resistance, "sounds": "minecraft:iron_block",
                       "requires_tool": False},
        "item": True,
        "shapes": CHEST_SHAPE,
        "collision_shapes": CHEST_SHAPE,
    })
    write(oa / "models" / "block" / f"{chest}.json", {
        "parent": "minecraft:block/block",
        "textures": {"chest": f"{NS}:block/chest/{chest}", "particle": particle},
        "elements": chest_elements(),
    })
    write(oa / "models" / "item" / f"{chest}.json", {"parent": f"{NS}:block/{chest}"})
    write(oa / "items" / f"{chest}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/{chest}"}})
    write(oa / "blockstates" / f"{chest}.json", {"variants": {
        f"facing={f}": {"model": f"{NS}:block/{chest}", **({"y": y} if y else {})}
        for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))}})
    write(od / "loot_table" / "blocks" / f"{chest}.json", {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item", "name": f"{NS}:{chest}"}]}]})
    write(od / "horizon" / "menu" / f"{chest}.json", {"slots": slots})
    lang[f"block.{NS}.{chest}"] = lang[f"item.{NS}.{chest}"] = lang[f"container.{NS}.{chest}"] = name

# Double chests: a left block with all the slots and a right one (`mod/src/chests.rs`). Their wide
# faces are the single chest's, cut at the inner edge and carried on; the ends and lock are its own.
import drive as png  # noqa: E402  (its PNG reader and writer)


def chest_tile(rows, u1, v1, u2, v2):
    """A face of the chest texture as it is seen: `chest_uv`'s corners, turned the right way."""
    xs = range(u1, u2) if u1 < u2 else range(u1 - 1, u2 - 1, -1)
    ys = range(v1, v2) if v1 < v2 else range(v1 - 1, v2 - 1, -1)
    return [[rows[y][x] for x in xs] for y in ys]


def widen(tile, inner_right, front=None):
    """A 14-wide face as half of a double chest's 30: its outer edge kept, its middle carried on to
    the seam. `front`'s two middle columns (the lock's shadow) go against the seam."""
    out = []
    for i, row in enumerate(tile):
        r = row if inner_right else row[::-1]
        wide = r[:11] + r[7:11][::-1]
        if front:
            f = front[i] if inner_right else front[i][::-1]
            wide[13:15] = f[5:7]
        out.append(wide if inner_right else wide[::-1])
    return out


# Where each wide face is in a half's texture.
WIDE = {"up": (0, 0, 14), "down": (16, 0, 14), "south_base": (32, 0, 10), "south_lid": (48, 0, 4), "north_base": (32, 16, 10),
        "north_lid": (48, 16, 4)}


def chest_half(texture, left, to):
    rows = png.read(texture)
    back_base, back_lid = chest_tile(rows, 28, 43, 14, 33), chest_tile(rows, 28, 19, 14, 15)
    tiles = {
        "up": widen(chest_tile(rows, 28, 0, 42, 14), left), "down": widen(chest_tile(rows, 14, 19, 28, 33), left),
        "south_base": widen(back_base, left), "south_lid": widen(back_lid, left),
        "north_base": widen(back_base, not left, chest_tile(rows, 56, 43, 42, 33)),
        "north_lid": widen(back_lid, not left, chest_tile(rows, 56, 19, 42, 15)),
    }
    out = [[(0, 0, 0, 0)] * 64 for _ in range(64)]
    for name, (x, y, _) in WIDE.items():
        for i, row in enumerate(tiles[name]):
            out[y + i][x:x + 15] = row
    png.write(to, out)


def half_elements(left):
    def wide(name):
        x, y, h = WIDE[name]
        return {"uv": chest_uv(x, y, x + 15, y + h), "texture": "#wide"}

    def own(*uv):
        return {"uv": chest_uv(*uv), "texture": "#chest"}
    x1, x2 = (1, 16) if left else (0, 15)
    end = "west" if left else "east"
    base = {"down": wide("down"), "north": wide("north_base"), "south": wide("south_base"),
            end: own(14, 43, 0, 33) if left else own(42, 43, 28, 33)}
    lid = {"up": wide("up"), "north": wide("north_lid"), "south": wide("south_lid"),
           end: own(14, 19, 0, 15) if left else own(42, 19, 28, 15)}
    lock = {"north": own(5, 5, 4, 1) if left else own(6, 5, 5, 1), "up": own(1, 0, 2, 1) if left else own(2, 0, 3, 1),
            "down": own(3, 0, 4, 1) if left else own(4, 0, 5, 1), end: own(1, 5, 0, 1) if left else own(4, 5, 3, 1)}
    return [{"from": [x1, 0, 1], "to": [x2, 10, 15], "faces": base},
            {"from": [x1, 10, 1], "to": [x2, 14, 15], "faces": lid},
            {"from": [15 if left else 0, 7, 0], "to": [16 if left else 1, 11, 1], "faces": lock}]


def half_shape(left):
    """Its box for each way it faces: open to its other half."""
    a, b = 1 / 16, 15 / 16
    x1, x2 = (a, 1.0) if left else (0.0, b)
    return {"properties": ["facing"], "values": {
        "north": [[x1, 0.0, a, x2, 14 / 16, b]], "east": [[a, 0.0, x1, b, 14 / 16, x2]],
        "south": [[1 - x2, 0.0, a, 1 - x1, 14 / 16, b]], "west": [[a, 0.0, 1 - x2, b, 14 / 16, 1 - x1]]}}


for chest, name, slots, hardness, resistance, particle in CHESTS:
    for block, left in ((f"double_{chest}", True), (f"double_{chest}_right", False)):
        write(od / "horizon" / "block" / f"{block}.json", {
            "template": "minecraft:stonecutter",
            "properties": {"hardness": hardness, "explosion_resistance": resistance, "sounds": "minecraft:iron_block",
                           "requires_tool": False},
            "item": False,
            "pick_item": f"{NS}:{chest}",
            "shapes": half_shape(left),
            "collision_shapes": half_shape(left),
        })
        chest_half(oa / "textures" / "block" / "chest" / f"{chest}.png", left, oa / "textures" / "block" / "chest" / f"{block}.png")
        write(oa / "models" / "block" / f"{block}.json", {
            "parent": "minecraft:block/block",
            "textures": {"chest": f"{NS}:block/chest/{chest}", "wide": f"{NS}:block/chest/{block}", "particle": particle},
            "elements": half_elements(left),
        })
        write(oa / "blockstates" / f"{block}.json", {"variants": {
            f"facing={f}": {"model": f"{NS}:block/{block}", **({"y": y} if y else {})}
            for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))}})
        # The left block drops both chests; it goes with the right one.
        write(od / "loot_table" / "blocks" / f"{block}.json", {"type": "minecraft:block", "pools": [{
            "rolls": 2, "entries": [{"type": "minecraft:item", "name": f"{NS}:{chest}"}]}] if left else []})
        lang[f"block.{NS}.{block}"] = lang[f"container.{NS}.{block}"] = f"Double {name}"
    write(od / "horizon" / "menu" / f"double_{chest}.json", {"slots": slots * 2})

# ---- Kappa pipes, after Pipez: six-way pipe blocks, 6 pixels across. Each
# side is `false` (no arm), `true` (an arm: to a pipe, or giving) or `pulling` (the arm with Pipez's
# plate). What they join is found by what the block can do, not by a list.
# What they pull from and where it goes is the code's (`mod/src/pipes.rs`). ----
PIPES = [
    ("kappa_energy_pipe", "Kappa Energy Pipe"),
    ("kappa_item_pipe", "Kappa Item Pipe"),
    ("kappa_gas_pipe", "Kappa Gas Pipe"),
    # The Kappa Terminal's network cable joins it to containers (`mod/src/terminal.rs`).
    ("kappa_network_cable", "Kappa Network Cable"),
]
# The pipes drawn with Pipez's models and textures (the cable keeps its own).
PIPEZ = ("kappa_energy_pipe", "kappa_item_pipe", "kappa_gas_pipe", "kappa_network_cable")
PIPEZ_DISPLAY = {
    "thirdperson_righthand": {"translation": [0, 1.5, 0], "scale": [0.5, 0.5, 0.5]},
    "thirdperson_lefthand": {"translation": [0, 1.5, 0], "scale": [0.5, 0.5, 0.5]},
    "firstperson_righthand": {"scale": [0.75, 0.75, 0.75]}, "firstperson_lefthand": {"scale": [0.75, 0.75, 0.75]},
    "ground": {"translation": [0, 3, 0], "scale": [0.5, 0.5, 0.5]},
    "gui": {"rotation": [30, -135, 0], "scale": [1.4, 1.4, 1.4]},
    "head": {"scale": [2.5, 2.5, 2.5]}, "fixed": {"scale": [1.4, 1.4, 1.4]},
}


def drawn_pipe_models(pipe, tex, every):
    """The network cable's own model, over its drawn texture."""
    write(oa / "models" / "block" / f"{pipe}_core.json", {"parent": "minecraft:block/block", "textures": tex, "elements": [
        {"from": [5, 5, 5], "to": [11, 11, 11], "faces": {f: {"uv": [5, 5, 11, 11], "texture": "#pipe"} for f in every}}]})
    # An arm to the north; the blockstate turns it to each joined side, as vanilla's chorus plant.
    arm = {f: {"uv": [0, 5, 5, 11], "texture": "#pipe"} for f in ("east", "west")}
    arm.update({f: {"uv": [5, 0, 11, 5], "texture": "#pipe"} for f in ("up", "down")})
    arm["north"] = {"uv": [5, 5, 11, 11], "texture": "#pipe", "cullface": "north"}
    write(oa / "models" / "block" / f"{pipe}_side.json", {"parent": "minecraft:block/block", "textures": tex,
          "elements": [{"from": [5, 5, 0], "to": [11, 11, 5], "faces": arm}]})
    # In hand: a straight length of pipe.
    straight = {f: {"uv": [0, 5, 16, 11], "texture": "#pipe"} for f in ("north", "south", "up", "down")}
    straight.update({f: {"uv": [5, 5, 11, 11], "texture": "#pipe"} for f in ("east", "west")})
    write(oa / "models" / "item" / f"{pipe}.json", {"parent": "minecraft:block/block", "textures": tex,
          "elements": [{"from": [0, 5, 5], "to": [16, 11, 11], "faces": straight}]})


def pipez_models(pipe, tex):
    """Pipez's pipe models (henkelmax, used with permission): its core and its arm, over its
    16 x 16 pipe texture (art/pipez/), and the core in hand as Pipez shows it."""
    every = ("north", "south", "east", "west", "up", "down")
    core = {f: {"uv": [10, 0, 16, 6], "texture": "#pipe"} for f in every}
    write(oa / "models" / "block" / f"{pipe}_core.json", {"parent": "minecraft:block/block", "textures": tex, "elements": [
        {"from": [5, 5, 5], "to": [11, 11, 11], "shade": False, "faces": core}], "display": PIPEZ_DISPLAY})
    arm = {"north": {"uv": [10, 0, 16, 6], "texture": "#pipe", "cullface": "north"},
           "south": {"uv": [10, 0, 16, 6], "texture": "#pipe"},
           "east": {"uv": [0, 0, 5, 6], "texture": "#pipe"}, "west": {"uv": [0, 0, 5, 6], "texture": "#pipe"},
           "up": {"uv": [0, 0, 5, 6], "rotation": 90, "texture": "#pipe"},
           "down": {"uv": [0, 0, 5, 6], "rotation": 90, "texture": "#pipe"}}
    write(oa / "models" / "block" / f"{pipe}_side.json", {"parent": "minecraft:block/block", "textures": tex,
          "elements": [{"from": [5, 5, 0], "to": [11, 11, 5], "shade": False, "faces": arm}]})
    write(oa / "models" / "item" / f"{pipe}.json", {"parent": f"{NS}:block/{pipe}_core"})


PIPE_ARMS = ("north", "south", "west", "east", "down", "up")


def pipe_shapes(values):
    """The boxes of each state, for the outline, the collision and the clicks: the 6 pixel middle
    and arms, one box along each axis with an arm, and the 8 pixel plate of each pulling end. The
    game wants every state listed, 3 to the 6th for a pipe that pulls; `write_block` packs them."""
    import itertools
    out = {}
    for ends in itertools.product(values, repeat=6):
        boxes = []
        for n, axis in enumerate((2, 0, 1)):
            low, high = ends[2 * n], ends[2 * n + 1]
            if low != "false" or high != "false":
                box = [5, 5, 5, 11, 11, 11]
                box[axis], box[axis + 3] = 0 if low != "false" else 5, 16 if high != "false" else 11
                boxes.append(box)
            for end, a, b in ((low, 0, 1), (high, 15, 16)):
                if end == "pulling":
                    plate = [4, 4, 4, 12, 12, 12]
                    plate[axis], plate[axis + 3] = a, b
                    boxes.append(plate)
        out[",".join(ends)] = [[v / 16 for v in b] for b in boxes or [[5, 5, 5, 11, 11, 11]]]
    return {"properties": list(PIPE_ARMS), "values": out}


def write_block(path, block):
    """A block's file, its table of shapes on one line."""
    shapes = block.pop("shapes")
    write(path, {**block, "shapes": "SHAPES"})
    packed = json.dumps(shapes, separators=(",", ":")).replace(".0,", ",").replace(".0]", "]")
    path.write_text(path.read_text(encoding="utf-8").replace('"SHAPES"', packed), encoding="utf-8")


for pipe, name in PIPES:
    values = ["false", "true", "pulling"] if pipe in ("kappa_energy_pipe", "kappa_item_pipe") else ["false", "true"]
    write_block(od / "horizon" / "block" / f"{pipe}.json", {
        "template": "minecraft:iron_block",
        "properties": {"hardness": 0.5, "explosion_resistance": 3.0, "sounds": "minecraft:iron_block",
                       "requires_tool": False},
        "state_properties": {s: {"type": "enum", "values": values} for s in PIPE_ARMS},
        "default_state": {s: "false" for s in PIPE_ARMS},
        "shapes": pipe_shapes(values),
        "item": True,
    })
    tex = {"pipe": f"{NS}:block/{pipe}", "particle": f"{NS}:block/{pipe}"}
    every = ("north", "south", "east", "west", "up", "down")
    if pipe in PIPEZ:
        pipez_models(pipe, tex)
    else:
        drawn_pipe_models(pipe, tex, every)
    write(oa / "items" / f"{pipe}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/{pipe}"}})
    turns = {"north": {}, "east": {"y": 90}, "south": {"y": 180}, "west": {"y": 270}, "up": {"x": 270}, "down": {"x": 90}}
    write(oa / "blockstates" / f"{pipe}.json", {"multipart": [{"apply": {"model": f"{NS}:block/{pipe}_core"}}] + [
        {"when": {side: v}, "apply": {"model": f"{NS}:block/{pipe}_{model}", **t}} for side, t in turns.items()
        for v, model in (("true", "side"), ("pulling", "side"), ("pulling", "pull")) if v in values]})
    if "pulling" in values:
        plate = {f: {"uv": [0, 6, 1, 14], "texture": "#pipe", **({"rotation": 90} if f in ("up", "down") else {})}
                 for f in ("east", "west", "up", "down")}
        plate.update({f: {"uv": [8, 6, 16, 14], "texture": "#pipe"} for f in ("north", "south")})
        write(oa / "models" / "block" / f"{pipe}_pull.json", {"parent": "minecraft:block/block", "textures": tex,
              "elements": [{"from": [4, 4, 0], "to": [12, 12, 1], "shade": False, "faces": plate}]})
    write(od / "loot_table" / "blocks" / f"{pipe}.json", {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item", "name": f"{NS}:{pipe}"}]}]})
    lang[f"block.{NS}.{pipe}"] = lang[f"item.{NS}.{pipe}"] = name


# Every block drops whatever breaks it (no requires_tool); these break faster with a pickaxe,
# and faster the better the pickaxe, as vanilla's mining speed goes.
# The heart's texture is Vault Hunters' Giant's Heart (Iskall85's, used with permission).
(oa / "textures" / "item").mkdir(parents=True, exist_ok=True)
shutil.copyfile(HERE / "art" / "heart" / "heart.png", oa / "textures" / "item" / "heart.png")

write(out / "data" / "minecraft" / "tags" / "block" / "mineable" / "pickaxe.json",
      {"replace": False, "values": [f"{NS}:{b[0]}" for b in BLOCKS] + [f"{NS}:doll_charger", f"{NS}:kappa_server", f"{NS}:kappa_server_upper"] + [f"{NS}:{c[0]}" for c in CELLS]
       + [f"{NS}:{g[0]}" for g in GENERATORS] + [f"{NS}:{p[0]}" for p in PIPES] + [f"{NS}:{c[0]}" for c in CHESTS] + [f"{NS}:double_{c[0]}{r}" for c in CHESTS for r in ("", "_right")] + [f"{NS}:faith_shrine"]})

# The machines' screens (mod/src/screens.rs): one slot and their numbers, in 16-bit halves.
for machine in ("kappa_extractor", "kappa_boiler", "moisture_turbine", "solar_generator", "wind_generator", "doll_charger"):
    write(od / "horizon" / "menu" / f"{machine}.json", {"slots": 1, "data_slots": 18})

# ---- Items: id, name, stack size, rarity ----
ITEMS = [
    # Vault Hunters' Giant's Heart: everyone's own, in Curios' Heart slot (mod/src/hearts.rs).
    ("heart", "Heart", 1, "epic"),
    ("fairy_jar", "Fairy Jar", 16, "common"),
    # Touhou Items' faith item, its art in art/touhou-items: a Max Doll Point given 100 faith (mod/src/shrine.rs).
    ("faith_point", "Faith Energy Point", 16, "rare"),
    ("jar_of_fairy", "Jar of Fairies", 1, "uncommon"),
    ("gensokyo_bloom", "Gensokyo Bloom", 64, "rare"),
    ("fairy_milk", "Fairy Milk", 64, "common"),
    ("bloom_nectar", "Bloom Nectar", 64, "rare"),
    ("kappa_wrench", "Kappa Wrench", 1, "common"),
    # Nitori's (mod/src/wrench.rs): the wrench in orange (art/upgraded_kappa_wrench.png).
    ("upgraded_kappa_wrench", "Upgraded Kappa Wrench", 1, "rare"),
    ("building_gadget", "Building Gadget", 1, "uncommon"),
    # Nitori's PE Generators, for her slots (Alice Dolls fills and spends them): one look, three kinds.
    ("pe_generator_recharge", "PE Generator", 1, "uncommon"),
    ("pe_generator_balanced", "PE Generator", 1, "uncommon"),
    ("pe_generator_capacity", "PE Generator", 1, "uncommon"),
    # Creative only, no recipe: always full (Alice Dolls' pe.rs).
    ("pe_generator_creative", "Max PE Generator", 1, "epic"),
    ("kappa_guide", "Kappa Guide", 1, "uncommon"),
    # Alice Dolls' Nitori answers these (its remote.rs); the textures are in art/remote/.
    ("remote_controller", "Remote Controller", 1, "uncommon"),
    ("remote_receiver", "Remote Receiver", 1, "uncommon"),
    ("camera_extension", "Camera Extension", 1, "uncommon"),
    ("basic_pipe_upgrade", "Basic Pipe Upgrade", 16, "common"),
    ("improved_pipe_upgrade", "Improved Pipe Upgrade", 16, "uncommon"),
    ("advanced_pipe_upgrade", "Advanced Pipe Upgrade", 16, "rare"),
    ("ultimate_pipe_upgrade", "Ultimate Pipe Upgrade", 16, "epic"),
    ("infinity_pipe_upgrade", "Infinity Pipe Upgrade", 16, "epic"),
    ("kappa_alloy", "Kappa Alloy", 64, "common"),
    ("upgraded_kappa_alloy", "Upgraded Kappa Alloy", 64, "uncommon"),
    ("giga_kappa_alloy", "Giga Kappa Alloy", 64, "epic"),
    ("wood_to_iron_chest_upgrade", "Wood to Iron Chest Upgrade", 64, "common"),
    ("iron_to_gold_chest_upgrade", "Iron to Gold Chest Upgrade", 64, "common"),
    ("gold_to_diamond_chest_upgrade", "Gold to Diamond Chest Upgrade", 64, "common"),
    ("diamond_to_obsidian_chest_upgrade", "Diamond to Obsidian Chest Upgrade", 64, "common"),
    ("netherite_chest_upgrade", "Obsidian to Netherite Chest Upgrade", 64, "uncommon"),
    # Kappa Drives (mod/src/drive.rs): never set down, they go on a Kappa Server's shelves, in racks
    # of drives alone. The user's drive (art/user/kappa_drive.png); art/drive.py the red and gold.
    ("kappa_drive", "Kappa Drive", 1, "rare"),
    ("upgraded_kappa_drive", "Upgraded Kappa Drive", 1, "rare"),
    ("giga_kappa_drive", "Giga Kappa Drive", 1, "epic"),
]
# The PE Apple: eaten like a golden apple (mod/src/pe_apple.rs).
write(od / "horizon" / "item" / "pe_apple.json", {
    "template": "minecraft:paper", "max_stack_size": 16, "rarity": "rare",
    "components": {
        "minecraft:item_name": {"translate": f"item.{NS}.pe_apple"},
        "minecraft:food": {"nutrition": 4, "saturation": 9.6, "can_always_eat": True},
        "minecraft:consumable": {"consume_seconds": 1.6, "animation": "eat", "sound": "minecraft:entity.generic.eat",
                                 "on_consume_effects": []},
    },
})
write(oa / "items" / "pe_apple.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/pe_apple"}})
write(oa / "models" / "item" / "pe_apple.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/pe_apple"}})
# Its icon: the old golden apple tinged red, with a power item on it (art/pe_apple.py).
import pe_apple as pe_apple_art  # noqa: E402

(oa / "textures" / "item").mkdir(parents=True, exist_ok=True)
pe_apple_art.make(oa / "textures" / "item" / "pe_apple.png")
lang[f"item.{NS}.pe_apple"] = "PE Apple"

# The upgrades' textures are Iron Chests' own (art/ironchest/item/).
UPGRADE_TEXTURES = {"wood_to_iron_chest_upgrade": "wood_iron_upgrade", "iron_to_gold_chest_upgrade": "iron_gold_upgrade",
                    "gold_to_diamond_chest_upgrade": "gold_diamond_upgrade",
                    "diamond_to_obsidian_chest_upgrade": "diamond_obsidian_upgrade",
                    "netherite_chest_upgrade": "diamond_netherite_upgrade",
                    "pe_generator_recharge": "pe_generator", "pe_generator_balanced": "pe_generator",
                    "pe_generator_capacity": "pe_generator", "pe_generator_creative": "pe_generator"}
for item, name, stack, rarity in ITEMS:
    write(od / "horizon" / "item" / f"{item}.json", {
        "template": "minecraft:paper", "max_stack_size": stack, "rarity": rarity,
        "components": {"minecraft:item_name": {"translate": f"item.{NS}.{item}"}},
    })
    write(oa / "items" / f"{item}.json", {"model": {"type": "minecraft:model", "model": f"{NS}:item/{item}"}})
    texture = UPGRADE_TEXTURES.get(item, item)
    write(oa / "models" / "item" / f"{item}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{texture}"}})
    lang[f"item.{NS}.{item}"] = name
# The PE Generator's icon (art/pe_generator.py): a Kappa Cell's face in the point item's blues, with
# Arcadian Dream's power item inside.
sys.path.insert(0, str(HERE / "art"))
import drive as drive_art  # noqa: E402

drive_art.textures(HERE / "art" / "user", oa / "textures" / "item")
# A server of drives shows red on its top (`drives` on its top block, set by mod/src/server.rs).
drive_art.rack_top(HERE / "art" / "user" / "kappa_casing_top.png", oa / "textures" / "block" / "kappa_casing_top_drives.png")
shutil.copyfile(HERE / "art" / "upgraded_kappa_wrench.png", oa / "textures" / "item" / "upgraded_kappa_wrench.png")
for part in ("remote_controller", "remote_receiver", "camera_extension", "pe_generator"):
    shutil.copyfile(HERE / "art" / "remote" / f"{part}.png", oa / "textures" / "item" / f"{part}.png")

# ---- The Fairy Jar set down: a glass jar whose block entity draws its fairies ----
sys.path.insert(0, str(HERE / "art"))
import jar_models  # noqa: E402

JAR = "fairy_jar_block"
write(od / "horizon" / "block" / f"{JAR}.json", {
    "template": "minecraft:glass",
    "properties": {"hardness": 0.3, "explosion_resistance": 0.3, "sounds": "minecraft:glass"},
    "item": False,
    "shapes": {"default": [[0.1875, 0, 0.1875, 0.8125, 0.875, 0.8125]]},
})
jar_textures = {"glass": f"{NS}:block/fairy_jar_glass", "cork": f"{NS}:block/fairy_jar_cork",
                "particle": f"{NS}:block/fairy_jar_glass"}
write(oa / "models" / "block" / f"{JAR}.json",
      {"parent": "minecraft:block/block", "textures": jar_textures, "elements": jar_models.jar_elements()})
write(oa / "blockstates" / f"{JAR}.json", {"variants": {"": {"model": f"{NS}:block/{JAR}"}}})
lang[f"block.{NS}.{JAR}"] = "Jar of Fairies"
# (No loot table: breaking it drops the jar with its fairies, from the code.)

# The empty jar in hand is the jar block; a full one shows its fairy, by the kind it holds.
write(oa / "items" / "fairy_jar.json", {"model": {"type": "minecraft:model", "model": f"{NS}:block/{JAR}"}})
snap = jar_models.snapshot()
(oa / "textures" / "block" / "fairy").mkdir(parents=True, exist_ok=True)
cases = []
for kind, f in snap["fairies"].items():
    shutil.copyfile(HERE / "art" / "fairies" / f"{kind}.png", oa / "textures" / "block" / "fairy" / f"{kind}.png")
    model = f"{NS}:item/jar_of_fairy/{kind}"
    write(oa / "models" / "item" / "jar_of_fairy" / f"{kind}.json", {
        "parent": "minecraft:block/block",
        "textures": {**jar_textures, "fairy": f"{NS}:block/fairy/{kind}"},
        "elements": jar_models.fairy_elements(snap["models"][f["model"]]) + jar_models.jar_elements(),
    })
    cases.append({"when": kind, "model": {"type": "minecraft:model", "model": model}})
write(oa / "items" / "jar_of_fairy.json", {"model": {
    "type": "minecraft:select", "property": "minecraft:custom_model_data", "index": 0, "cases": cases,
    # A jar from before jars held kinds holds one Fairy.
    "fallback": {"type": "minecraft:model", "model": f"{NS}:item/jar_of_fairy/fairy"},
}})

# ---- Recipes ----
def shaped(result, pattern, key, count=1):
    write(od / "recipe" / f"{result}.json", {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": pattern, "key": key,
        "result": {"id": f"{NS}:{result}", "count": count},
    })


I, R = "minecraft:iron_ingot", "minecraft:redstone"

# The PE Apple (mod/src/pe_apple.rs): a golden apple ringed with Arcadian Dream's big power items.
shaped("pe_apple", ["PPP", "PAP", "PPP"], {"P": "arcadiandream:big_power_item", "A": "minecraft:golden_apple"})

# ---- The Faith Altar's schematic (Little Maid's altar layout in Touhou Items' blocks) ----
import gzip, struct  # noqa: E402,E401


def _nbt_str(v):
    b = v.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _nbt_payload(tag, v):
    if tag == 3:
        return struct.pack(">i", v)
    if tag == 8:
        return _nbt_str(v)
    if tag == 9:
        kind, items = v
        return bytes([kind]) + struct.pack(">i", len(items)) + b"".join(_nbt_payload(kind, i) for i in items)
    if tag == 10:
        out = b""
        for name, (t, val) in v.items():
            out += bytes([t]) + _nbt_str(name) + _nbt_payload(t, val)
        return out + b"\x00"
    raise ValueError(tag)


def altar_cells():
    """`altar_north`: x across, y up, z from the front; the torii at the back (z 7)."""
    post, top, torii = "arcadiandream:onbashira_pillar", "arcadiandream:onbashira", "thkaguyamod:onbashira_pillar"
    cells = []
    for x, z in [(2, 0), (5, 0), (0, 2), (7, 2), (0, 5), (7, 5)]:
        cells += [((x, y, z), post, {}) for y in range(2)] + [((x, 2, z), top, {})]
    for x in (2, 5):
        cells += [((x, y, 7), torii, {}) for y in (0, 1, 2, 4)]
    for y in (3, 5):
        cells += [((x, y, 7), torii, {}) for x in range(1, 7)]
    return cells


def altar_nbt():
    palette, blocks = [], []
    for pos, name, props in altar_cells():
        state = (name, tuple(sorted(props.items())))
        if state not in palette:
            palette.append(state)
        blocks.append({"pos": (9, (3, list(pos))), "state": (3, palette.index(state))})
    pal = []
    for name, props in palette:
        c = {"Name": (8, name)}
        if props:
            c["Properties"] = (10, {k: (8, v) for k, v in props})
        pal.append(c)
    root = {
        "DataVersion": (3, 5023),
        "size": (9, (3, [8, 6, 8])),
        "palette": (9, (10, pal)),
        "blocks": (9, (10, blocks)),
        "entities": (9, (10, [])),
    }
    raw = b"\x0a" + _nbt_str("") + _nbt_payload(10, root)
    return gzip.compress(raw, mtime=0)


assert len(altar_cells()) == 38
(out / "schematic").mkdir(exist_ok=True)
(out / "schematic" / "kappa_faith_altar.nbt").write_bytes(altar_nbt())
# The same bytes in the code: the native package carries src/ but not schematic/.
_bytes = altar_nbt()
(out / "src" / "altar_schematic.rs").write_text(
    "//! The Faith Altar's schematic (`kappa_faith_altar.nbt`), written by gen_content.py.\n\n"
    "pub const BYTES: &[u8] = &[\n"
    + "".join("    " + ", ".join(str(b) for b in _bytes[i:i + 20]) + ",\n" for i in range(0, len(_bytes), 20))
    + "];\n", encoding="utf-8")

# The Kappa Guide: a written book that teaches the mod, crafted from a book and a Kappa Alloy.
# The guide is its own item, so JEI lists it as the Kappa Guide; its book is mod/src/guide_book.rs.
write(od / "recipe" / "kappa_guide.json", {
    "type": "minecraft:crafting_shapeless", "category": "misc",
    "ingredients": ["minecraft:book", f"{NS}:kappa_alloy"],
    "result": {"id": f"{NS}:kappa_guide", "count": 1},
})

shaped("fairy_jar", ["GNG", "G G", "GGG"], {"G": "minecraft:glass", "N": "minecraft:iron_nugget"}, 2)
shaped("kappa_extractor", ["IGI", "IPI", "IRI"], {"I": I, "G": "minecraft:glass", "P": "minecraft:piston", "R": R})
shaped("kappa_boiler", ["III", "IFI", "IRI"], {"I": I, "F": "minecraft:furnace", "R": R})
shaped("moisture_turbine", ["III", "BRB", "III"], {"I": I, "B": "minecraft:bucket", "R": R})
shaped("metallurgic_infuser", ["IFI", "RBR", "IFI"], {"I": I, "F": "minecraft:furnace", "R": R, "B": "minecraft:iron_block"})
shaped("vexp_converter", ["AGA", "LCL", "AGA"], {"A": f"{NS}:upgraded_kappa_alloy", "G": "minecraft:glass", "L": "minecraft:lapis_block", "C": f"{NS}:kappa_cell"})
# Kappa Alloy: an iron ingot and a gold ingot, in any order.
write(od / "recipe" / "kappa_alloy.json", {
    "type": "minecraft:crafting_shapeless", "category": "misc",
    "ingredients": ["minecraft:iron_ingot", "minecraft:gold_ingot"],
    "result": {"id": f"{NS}:kappa_alloy", "count": 1},
})
# The Nitori Doll (Alice Dolls) is crafted from Upgraded Kappa Alloy round a doll core, the way
# Alice Dolls crafts its dolls. Without Alice Dolls the game skips this recipe.
# Written as upstream's 0.4.1 has it (conditions first, two-space indent), and read by
# recipes.rs with include_str!: only loaded when Alice Dolls has both items.
(od / "recipe").mkdir(parents=True, exist_ok=True)
(od / "recipe" / "nitori_doll.json").write_text(json.dumps({
    "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["UWU", "WHW", "UWU"],
    "key": {"U": f"{NS}:upgraded_kappa_alloy", "W": "#minecraft:wool", "H": "alice_dolls:doll_core"},
    "result": {"id": "alice_dolls:nitori_doll"},
}, indent=2) + chr(10), encoding="utf-8")
shaped("kappa_cell", ["GRG", "RAR", "GRG"], {"G": "minecraft:gold_ingot", "R": "minecraft:redstone_block", "A": f"{NS}:kappa_alloy"})
shaped("kappa_energy_pipe", ["IRI"], {"I": I, "R": R}, 8)
shaped("kappa_item_pipe", ["IAI"], {"I": I, "A": f"{NS}:upgraded_kappa_alloy"}, 16)
shaped("kappa_gas_pipe", ["IBI"], {"I": I, "B": "minecraft:bucket"}, 8)
shaped("upgraded_kappa_wrench", ["DUD", "UWU", "RCR"], {"D": "minecraft:diamond", "U": f"{NS}:upgraded_kappa_alloy", "W": f"{NS}:kappa_wrench", "R": "minecraft:redstone_block", "C": f"{NS}:kappa_cell"})
shaped("kappa_wrench", ["I I", " G ", " I "], {"I": I, "G": "minecraft:green_dye"})
# The Faith Shrine has no recipe for now (creative tab only).
# The Building Gadget, crafted as in Building Gadgets 2.
shaped("building_gadget", ["IRI", "DRD", "ILI"], {"I": I, "R": R, "D": "minecraft:diamond", "L": "minecraft:lapis_lazuli"})
# Nitori's Remote Controller and the two parts for her extension row.
shaped("remote_controller", [" E ", "ABA", "ARA"], {"E": "minecraft:ender_pearl", "A": f"{NS}:kappa_alloy", "B": "minecraft:stone_button", "R": R})
shaped("remote_receiver", [" E ", "RAR", " A "], {"E": "minecraft:ender_pearl", "A": f"{NS}:kappa_alloy", "R": R})
shaped("camera_extension", ["AGA", "RSR", "AAA"], {"A": f"{NS}:kappa_alloy", "G": "minecraft:glass_pane", "S": "minecraft:glass", "R": R})
for _id, _name in (("gadget_menu", "Building Gadget menu"), ("gadget_range", "Building Gadget range"),
                   ("gadget_undo", "Building Gadget undo"), ("gadget_anchor", "Building Gadget anchor")):
    lang[f"key.{NS}.{_id}"] = _name
# Pipe upgrades, as Pipez's are crafted, each from the one before; Kappa Alloy in the first and
# Upgraded Kappa Alloy in the third. The Infinity Upgrade is creative only, as in Pipez.
A, UA = f"{NS}:kappa_alloy", f"{NS}:upgraded_kappa_alloy"
shaped("basic_pipe_upgrade", ["ANA", "NRN", "ANA"], {"A": A, "N": "minecraft:iron_nugget", "R": R})
shaped("improved_pipe_upgrade", ["GRG", "RUR", "GRG"], {"G": "minecraft:gold_ingot", "R": R, "U": f"{NS}:basic_pipe_upgrade"})
shaped("advanced_pipe_upgrade", ["DRD", "RUR", "DRD"], {"D": UA, "R": "minecraft:redstone_block", "U": f"{NS}:improved_pipe_upgrade"})
shaped("ultimate_pipe_upgrade", ["NRN", "RUR", "NRN"], {"N": "minecraft:netherite_ingot", "R": "minecraft:redstone_block", "U": f"{NS}:advanced_pipe_upgrade"})
# Chest upgrades: eight of the tier's material round an Upgraded Kappa Alloy.
for upgrade, material in (("wood_to_iron_chest_upgrade", I), ("iron_to_gold_chest_upgrade", "minecraft:gold_ingot"),
                          ("gold_to_diamond_chest_upgrade", "minecraft:diamond"),
                          ("diamond_to_obsidian_chest_upgrade", "minecraft:obsidian"),
                          ("netherite_chest_upgrade", "minecraft:netherite_ingot")):
    shaped(upgrade, ["MMM", "MUM", "MMM"], {"M": material, "U": f"{NS}:upgraded_kappa_alloy"})
shaped("kappa_terminal", ["IGI", "ACA", "IRI"], {"I": I, "G": "minecraft:glass", "A": f"{NS}:kappa_alloy", "C": "minecraft:chest", "R": R})
shaped("kappa_network_cable", [" A ", "RGR", " A "], {"A": f"{NS}:kappa_alloy", "R": R, "G": "minecraft:glass"}, 8)
# The higher tiers and the generators: dear, each needing Upgraded Kappa Alloy. The Giga Kappa
# Alloy takes a netherite ingot and gold blocks.
UA, GA, RB = f"{NS}:upgraded_kappa_alloy", f"{NS}:giga_kappa_alloy", "minecraft:redstone_block"
# Giga Kappa Alloy is the Metallurgic Infuser's (infuser.rs): Upgraded Kappa Alloy and diamond.
# Every cell has a Kappa Alloy in the middle; the cell it comes from goes over it.
shaped("upgraded_kappa_cell", ["UCU", "RAR", "URU"], {"U": UA, "R": RB, "C": f"{NS}:kappa_cell", "A": f"{NS}:kappa_alloy"})
shaped("giga_kappa_cell", ["GCG", "RAR", "GRG"], {"G": GA, "R": RB, "C": f"{NS}:upgraded_kappa_cell", "A": f"{NS}:kappa_alloy"})
# The Kappa Drives: very dear, eight cells of their tier round a Diamond Chest Upgrade, or round the
# drive before (its items carried over: mod/src/drive.rs).
for _drive, _cell, _centre in (("kappa_drive", "kappa_cell", "gold_to_diamond_chest_upgrade"),
                               ("upgraded_kappa_drive", "upgraded_kappa_cell", "kappa_drive"),
                               ("giga_kappa_drive", "giga_kappa_cell", "upgraded_kappa_drive")):
    shaped(_drive, ["CCC", "CUC", "CCC"], {"C": f"{NS}:{_cell}", "U": f"{NS}:{_centre}"})
# The Kappa Server: quartz inside, a glass front, round a Kappa Cell.
shaped("kappa_server", ["QGQ", "UCU", "QGQ"], {"Q": "minecraft:quartz_block", "G": "minecraft:glass", "U": UA, "C": f"{NS}:kappa_cell"})
shaped("solar_generator", ["DDD", "UBU", "URU"], {"D": "minecraft:daylight_detector", "U": UA, "B": "minecraft:diamond_block", "R": RB})
shaped("wind_generator", [" U ", "UNU", "BRB"], {"U": UA, "N": "minecraft:netherite_ingot", "B": "minecraft:iron_block", "R": RB})
# PE Generators: point items and power items round a Kappa Cell, and what sets the kind.
for _kind, _x in (("recharge", "minecraft:redstone_block"), ("balanced", "minecraft:gold_block"), ("capacity", "minecraft:diamond_block")):
    shaped(f"pe_generator_{_kind}", ["PXP", "WCW", "PXP"], {"P": "thkaguyamod:point_item", "X": _x, "W": "arcadiandream:power_item", "C": f"{NS}:kappa_cell"})
shutil.copyfile(HERE / "art" / "touhou-items" / "faith_item.png", oa / "textures" / "item" / "faith_point.png")
shaped("faith_shrine", ["OFO", "OEO", "AAA"], {"O": "thkaguyamod:onbashira_pillar", "F": f"{NS}:faith_point", "E": "minecraft:ender_eye", "A": UA})
shaped("doll_charger", ["GAG", "IRI", "III"], {"G": "minecraft:gold_ingot", "A": "minecraft:golden_apple", "I": I, "R": R})


# The recipes go into the code from tools/gen_recipes.py, once every one is written.

# What Curios lets no one take out of its slot, or lose by dying.

write(od / "horizon" / "creative_tab" / "kappa_tech.json", {
    "title": "Kappa Tech", "icon": f"{NS}:kappa_boiler",
    "items": [f"{NS}:{b[0]}" for b in BLOCKS] + [f"{NS}:doll_charger"] + [f"{NS}:{c[0]}" for c in CELLS] + [f"{NS}:kappa_server"]
             + [f"{NS}:{g[0]}" for g in GENERATORS] + [f"{NS}:{p[0]}" for p in PIPES]
             + [f"{NS}:{c[0]}" for c in CHESTS] + [f"{NS}:faith_shrine"] + [f"{NS}:{i[0]}" for i in ITEMS if i[0] != "heart"],
})
lang[f"itemGroup.{NS}.kappa_tech"] = "Kappa Tech"
write(oa / "lang" / "en_us.json", lang)
print("wrote", out / "assets", "and", out / "data")
