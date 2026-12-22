"""The Kappa Guide's crafting grids (`mod/src/guide_recipes.rs`), read from the mod's recipes.

Run from the repo root, or by gen_content.py once it has written the recipes.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RECIPES = ROOT / "mod" / "data" / "kappa_tech" / "recipe"
OUT = ROOT / "mod" / "src" / "guide_recipes.rs"

# A tag's ingredient is shown as one of its items.
TAG_SHOWN = {"#minecraft:wool": "minecraft:white_wool"}


def item(ingredient):
    if isinstance(ingredient, list):
        ingredient = ingredient[0]
    if isinstance(ingredient, dict):
        ingredient = ingredient.get("item") or ingredient.get("tag", "")
    if ingredient.startswith("#"):
        return TAG_SHOWN.get(ingredient, "")
    return ingredient


def grid(recipe):
    cells = [""] * 9
    if recipe["type"] == "minecraft:crafting_shaped":
        pattern = recipe["pattern"]
        top = (3 - len(pattern)) // 2
        for r, row in enumerate(pattern):
            left = (3 - len(row)) // 2 if len(pattern) < 3 or len(row) < 3 else 0
            for c, ch in enumerate(row):
                if ch != " ":
                    cells[(top + r) * 3 + left + c] = item(recipe["key"][ch])
    else:
        for i, ingredient in enumerate(recipe["ingredients"][:9]):
            cells[i] = item(ingredient)
    return cells


def main():
    rows = []
    for f in sorted(RECIPES.glob("*.json")):
        recipe = json.loads(f.read_text())
        if recipe.get("type") not in ("minecraft:crafting_shaped", "minecraft:crafting_shapeless"):
            continue
        result = recipe["result"]
        cells = ", ".join(json.dumps(c) for c in grid(recipe))
        shapeless = "true" if recipe["type"] == "minecraft:crafting_shapeless" else "false"
        rows.append(f'    ({json.dumps(result["id"])}, {result.get("count", 1)}, {shapeless}, [{cells}]),')
    OUT.write_text(
        "// Made by tools/gen_guide_recipes.py from the mod's recipes: do not edit.\n\n"
        "/// Each crafting recipe: its result, how many, whether shapeless, and its 3 by 3 grid\n"
        "/// (\"\" for an empty cell).\n"
        "pub const RECIPES: &[(&str, u32, bool, [&str; 9])] = &[\n" + "\n".join(rows) + "\n];\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
