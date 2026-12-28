"""Writes mod/src/recipes.rs from every recipe in mod/data: run after gen_content.py and gen_universal.py."""
import json
from pathlib import Path

NS = "kappa_tech"
out = Path(__file__).resolve().parent.parent / "mod"
od = out / "data" / NS
SYNCED = ["minecraft:crafting_shaped", "minecraft:crafting_shapeless", "minecraft:crafting_transmute",
          "minecraft:smelting", "minecraft:blasting", "minecraft:smoking", "minecraft:campfire_cooking",
          "minecraft:stonecutting", "minecraft:smithing_transform", "minecraft:smithing_trim",
          "arcadiandream:ritual_crafting"]
# The recipes, for the code to hand to the server's data load (`mod/src/recipes.rs`): a native
# package's own data/ recipes reach neither the crafting table nor JEI.
rust = ["//! This mod's recipes, written by gen_content.py: handed to the server's data load", "//! (`data_pack_files`) and their type sent to the clients (`datapack_sync`) for JEI.", "",
        "/// The recipe types the server sends its Horizon clients: the real type names (there is no",
        "/// `minecraft:crafting` recipe), every one the installed mods' recipes use. A client that",
        "/// gets a type rebuilds it from the server's recipes only, so a type left out keeps the",
        "/// client's own and one named wrongly lost every mod's recipes from JEI (0.4.0).",
        'pub const SYNCED_TYPES: &[&str] = &[' + ", ".join(f'"{t}"' for t in SYNCED) + '];', "",
        "/// `recipe/<namespace>:<path>` and the recipe's JSON.", "pub const FILES: &[(&str, &str)] = &["]
for f in sorted((od / "recipe").glob("*.json")):
    if f.stem in ("nitori_doll", "faith_shrine"):
        rust += ["    (", f'        "recipe/{NS}:{f.stem}",', f'        include_str!("../data/{NS}/recipe/{f.name}"),', "    ),"]
        continue
    rust.append(f'    ("recipe/{NS}:{f.stem}", r##"{json.dumps(json.loads(f.read_text()), separators=(",", ":"))}"##),')
rust.append("];")
(out / "src" / "recipes.rs").write_text("\n".join(rust) + "\n", encoding="utf-8")
