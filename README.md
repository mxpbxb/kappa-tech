# Kappa Tech Beta

A Touhou power and storage mod for [Horizon](https://playhorizon.dev): Kappa machines that make power (FE) out of fairies and flowers, Mekanism-like storage, Pipez's pipes, Iron Chests' bigger chests and a Refined Storage-like terminal. Beta: everything works, but expect changes.

## What it has

- **Fairy Jars.** Catch [Touhou Mobs](https://playhorizon.dev/mods/thmobs_native)' fairies in them: up to 8 of one kind per jar. The Kappa Extractor milks a jar into Fairy Milk and presses the rare Gensokyo Bloom into Bloom Nectar.
- **Kappa Boiler.** It boils Fairy Milk into steam and a little power, and Bloom Nectar into a lot of power (6,000 FE, more than the heat costs). A Fairy Jar set on top is milked straight into it. It is heated free by burning furnaces, blast furnaces or smokers on Kappa Gas Pipes, by lava or fire charges, or by its own power.
- **Moisture Turbine.** It turns a boiler's steam into power, and each side in water gives a little more.
- **Kappa Cells.** The Kappa Cell holds 6,400,000 FE, like Mekanism's Advanced Energy Cube. The Upgraded Kappa Cell (red border, Upgraded Kappa Alloy around a Kappa Cell) holds 25,600,000 FE like the Elite cube, and the Giga Kappa Cell (gold border, Giga Kappa Alloy around an Upgraded Kappa Cell) holds 102,400,000 FE like the Ultimate one.
- **Solar and Wind Generators**, Mekanism Generators' in Kappa colours, and dear: both need Upgraded Kappa Alloy. The Solar Generator makes 20 FE a tick in sunlight under open sky. The Wind Generator's blades turn on a tall tower; it makes 24 FE a tick at Y 24, rising to 192 FE a tick at Y 255, and needs 4 blocks of open air above it.
- **Giga Kappa Alloy.** Four Upgraded Kappa Alloy, four gold blocks and a netherite ingot.
- **Doll Charger.** Spends power to look after [Alice Dolls Restringed](https://playhorizon.dev/mods/alice_dolls_native)' dolls nearby.
- **Metallurgic Infuser.** Works like Mekanism's. Infuse Kappa Alloy (an iron ingot and a gold ingot) with diamond to get Upgraded Kappa Alloy.
- **Kappa Server**: a glass-fronted rack three blocks tall that holds 20 Kappa Cells on its shelves. Racks side by side join as one store, and every fifth holds 10 more.
- **Kappa pipes**, with Pipez's models and textures: energy, item and gas pipes. The item pipe is made with Upgraded Kappa Alloy. They join to any block they can use. The Kappa Wrench (Pipez's, in Kappa teal), used on a pipe's end, sets that end to giving (a plain arm), pulling (a wide plate) or disconnected (no arm). Pulling ends puff sparks or swirls while something moves.
- **Pipe upgrades**, after Pipez's: basic, improved, advanced and ultimate (and a creative-only infinity). Used on a pulling pipe end, one speeds it, up to 131,072 FE and 64 items a tick.
- **Iron Chests**: iron (54 slots), gold (81), diamond, obsidian and netherite (108 each). They aren't crafted. A chest upgrade (8 of the tier's material around an Upgraded Kappa Alloy), used on a chest, turns it into the next tier in place with its items kept. The chain is wood → iron → gold → diamond → obsidian → netherite.
- **Kappa Terminal and Network Cable** (a purple Pipez pipe). Every container the cables reach (and those beside the terminal) shows as one store you can search (`@mod` too), sort, take from and put away into.
- **Building Gadget**, ported from Building Gadgets 2 and recoloured Kappa teal. Sneak + right-click a block to pick it, right-click to build it up to 32 blocks away: Build to Me, Grid, Horizontal Row, Horizontal Wall, Stairs, Surface, Vertical Column and Vertical Wall, range 1 to 15. Each block takes one from your inventory and 50 FE from the gadget (500,000 FE, filled by any charger). G opens its menu (modes, range, place on top, fuzzy), R steps the range, U undoes the last of 10 builds, H anchors what is shown. A ghost shows what it will build.
  - Its crafting grid crafts from the store, and the recipe book and JEI's "+" fill the grid from it.

- **Vaults**, after [Vault Hunters](https://vaulthunters.gg) (Iskall85's, used with permission).
  - A Vault Rock (a rare ore deep in the overworld, or crafted) on a **Vault Altar** asks for four things. Give them, then a redstone signal, and it becomes a **Vault Crystal**.
  - The crystal, used on a frame of blackstone or vault stone, opens one vault, once: a dimension of its own, built from Vault Hunters' own rooms in one of 14 themes and deleted when everyone has left. Friends have a minute to follow.
  - You have 25 minutes. Light three obelisks, beat the guardian they wake, and loot its crate. The portal in the first room goes home at any time. Each vault may roll up to three modifiers, and they get harder as you win.
  - Run out of time or die and your things stay behind: a Vault Rock on a Vault Altar brings them back.
- **Kappa Guide.** A book and a Kappa Alloy craft a written guide to all of the above.
- **Screens.** Every machine opens a Mekanism-style screen with an empty hand: its power, steam, heat and work, with a slot (what it works on, or an item to charge). They're drawn with [Horizon GUI Kit](https://github.com/mxpbxb/horizon-gui-kit).

- **Your heart.** Everyone has one, in the Heart slot of Curios Horizon (0.1.3 or later), and it can't be taken out, dropped or lost. It is named for who you play in Lunatic: a Kappa Heart for Nitori, a Magician Heart for Patchouli and Marisa, an Oni Heart for an oni, an Artificial Heart for a doll, a Human Heart for anyone else.
  - It holds your **Virtual Experience** (flat levels of 50,000 FE each, shown as a blue `+22` after your experience level) and up to 5 **Point Energy**. Nothing makes or spends either yet.
  - A kappa's holds 4 Point Energy, but 5,000,000 FE as well. Their Kappa tools use 10% less power and draw on the heart when they run out. Sneak + right-click a Kappa Cell or Kappa Server with an empty hand to fill it.
- **Faith Altar and Faith Energy (☆E).** The altar is your hub of faith, in the style of Mountain of Faith: Touhou Little Maid's altar multiblock built of Touhou Items blocks, six posts of Arcadian Dream's Onbashira (two Onbashira Pillars and an Onbashira on top) and a Touhou Items Onbashira torii in an 8 by 8 square. Right-click it with Touhou Items' Hakurei Gohei to form it, as Little Maid does. All of a player's altars share one pool of ☆E, with no limit, and together they gather 1 ☆E a minute (one ☆E is worth about 400 FE). A second altar adds nothing; it only gathers instead when the first isn't loaded. What you build around altars later will add to the rate, and those additions stack. Right-click your altar with an empty hand for its chest menu: your faith, and the heads of the players online, by name only. Pick one and send them 1 to 50 ☆E every 5 ticks. ☆E never becomes FE. It is meant to carry and manage the other energies. Joining a world puts the altar's schematic, `kappa_faith_altar`, in your Horizonmatica schematics folder, and the Kappa Guide's "[Show the altar]" loads it as ghost blocks to build from. The altar needs [Touhou Items](https://playhorizon.dev/mods/thkaguyamod) and Arcadian Dream.
- **Faith Shrine**, a wireless energy controller after XNet's (Little Maid's shrine model in Touhou Items' textures; no recipe for now, creative tab only). Sneak + right-click it with an empty hand, then sneak + right-click energy blocks up to 500 blocks away to link them (Kappa generators start as Extract, the rest as Insert). Right-click it for its menu: left-click a link to switch Insert / Extract, right-click for its rate (1,000 to 10,000,000 FE a tick), shift-left-click for its priority, shift-right-click to unlink. Each tick, as XNet's energy channel does, the Extract blocks give up to their rate, highest priority first, into the Insert blocks, highest priority first.

## Building

`tools/build.sh` writes the art and data (`gen_content.py`), runs the tests and packages `mod/` with Horizon's `cargo-horizon-mod`, pinned to Horizon `1db5e59`.

## Licence and credits

The code is MIT (`LICENSE`). The Iron Chests textures in `art/ironchest/` are GPL-3.0 (`LICENSE-GPL-3.0`). See `CREDITS.md` for the other art: Vault Hunters' rooms, blocks and chests (Iskall85 and the Vault Hunters team, used with permission), Pipez's pipes, wrench and upgrades (henkelmax, used with permission), Botania's Daybloom and mana bottle (Vazkii, Botania License), Mekanism's Chargepad and Mekanism Generators' Solar and Wind Generators (MIT), the Touhou Items star, block textures and Touhou Mobs fairies, used with their creators' permission, and Touhou Little Maid's shrine model (CC BY-NC-SA 4.0).

Touhou Project is by ZUN; this is a non-commercial fan work.
