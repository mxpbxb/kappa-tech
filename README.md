# Kappa Tech Beta

A Touhou power and storage mod for [Horizon](https://playhorizon.dev): Kappa machines that make power (FE) out of fairies and flowers, Mekanism-like storage, Pipez-like pipes, Iron Chests' bigger chests and a Refined Storage-like terminal. Beta: everything works, but expect changes.

## What it has

- **Fairy Jars.** Catch [Touhou Mobs](https://playhorizon.dev/mods/thmobs_native)' fairies in them: up to 8 of one kind per jar. The Kappa Extractor milks a jar into Fairy Milk and presses the rare Gensokyo Bloom into Bloom Nectar.
- **Kappa Boiler.** It boils Fairy Milk into steam and a little power, and Bloom Nectar into a lot of power (6,000 FE, more than the heat costs). It is heated free by burning furnaces, blast furnaces or smokers on Kappa Gas Pipes, by lava or fire charges, or by its own power. A Fairy Jar set on top is milked straight into it.
- **Moisture Turbine.** It turns a boiler's steam into power, and each side in water gives a little more.
- **Kappa Cell.** Holds 6,400,000 FE, like Mekanism's Advanced Energy Cube.
- **Doll Charger.** Spends power to look after [Alice Dolls Restringed](https://playhorizon.dev/mods/alice_dolls_native)' dolls nearby.
- **Metallurgic Infuser.** Works like Mekanism's. Infuse Kappa Alloy (an iron ingot and a gold ingot) with diamond to get Upgraded Kappa Alloy.
- **Kappa pipes**, after Pipez: energy, item and gas pipes. The Kappa Wrench tells them what to pull from.
- **Iron Chests**: iron (54 slots), gold (81), diamond, obsidian and netherite (108 each). They aren't crafted. A chest upgrade (8 of the tier's material around an Upgraded Kappa Alloy), used on a chest, turns it into the next tier in place with its items kept. The chain is wood → iron → gold → diamond → obsidian → netherite.
- **Kappa Terminal and Network Cable.** Every container the cables reach (and those beside the terminal) shows as one store you can search (`@mod` too), sort, take from and put away into.
  - Its crafting grid crafts from the store, and the recipe book and JEI's "+" fill the grid from it.

## Building

`tools/build.sh` writes the art and data (`gen_content.py`), runs the tests and packages `mod/` with Horizon's `cargo-horizon-mod`, pinned to Horizon `1db5e59`.

## Licence and credits

The code is MIT (`LICENSE`). The Iron Chests textures in `art/ironchest/` are GPL-3.0 (`LICENSE-GPL-3.0`). See `CREDITS.md` for the other art: Mekanism's Chargepad (MIT), and the Touhou Items star and Touhou Mobs fairies, used with their creators' permission.

Touhou Project is by ZUN; this is a non-commercial fan work.
