"""The Universal pipe's and Universal Controller's files, written over what gen_content.py made.

The white pipe takes the network cable's block, models and drop; its texture is art/pipez/white_pipe.png
(Pipez's item pipe with the colour taken out). The controller is the user's teal block
(art/user/universal_controller.png) with the gold port (art/user/universal_controller_port.png) on its
top and back, where the racks' network cables go in."""
import json, pathlib, shutil

R = pathlib.Path(__file__).resolve().parent.parent
M = R / 'mod'
A = M / 'assets/kappa_tech'
D = M / 'data'
P, C = 'kappa_universal_pipe', 'kappa_universal_controller'


def sub(src, dst, old, new):
    t = src.read_text().replace(old, new)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(t)


for rel in ['blockstates/{}.json', 'models/block/{}_core.json', 'models/block/{}_side.json', 'models/item/{}.json', 'items/{}.json']:
    sub(A / rel.format('kappa_network_cable'), A / rel.format(P), 'kappa_network_cable', P)
sub(D / 'kappa_tech/loot_table/blocks/kappa_network_cable.json', D / f'kappa_tech/loot_table/blocks/{P}.json', 'kappa_network_cable', P)
sub(D / 'kappa_tech/horizon/block/kappa_network_cable.json', D / f'kappa_tech/horizon/block/{P}.json', 'kappa_network_cable', P)
shutil.copyfile(R / 'art/pipez/white_pipe.png', A / f'textures/block/{P}.png')

shutil.copyfile(R / 'art/user/universal_controller.png', A / 'textures/block/universal_controller.png')
shutil.copyfile(R / 'art/user/universal_controller_port.png', A / 'textures/block/universal_controller_port.png')
sub(D / 'kappa_tech/horizon/block/kappa_terminal.json', D / f'kappa_tech/horizon/block/{C}.json', 'kappa_terminal', C)
sub(A / 'blockstates/kappa_terminal.json', A / f'blockstates/{C}.json', 'kappa_terminal', C)
sub(A / 'items/kappa_terminal.json', A / f'items/{C}.json', 'kappa_terminal', C)
sub(A / 'models/item/kappa_terminal.json', A / f'models/item/{C}.json', 'kappa_terminal', C)
sub(D / 'kappa_tech/loot_table/blocks/kappa_terminal.json', D / f'kappa_tech/loot_table/blocks/{C}.json', 'kappa_terminal', C)
side, port = 'kappa_tech:block/universal_controller', 'kappa_tech:block/universal_controller_port'
(A / f'models/block/{C}.json').write_text(json.dumps({"parent": "minecraft:block/cube", "textures": {
    "north": side, "east": side, "west": side, "down": side, "south": port, "up": port, "particle": side}}, indent=2) + '\n')


def recipe(name, pattern, key, count):
    (D / f'kappa_tech/recipe/{name}.json').write_text(json.dumps({"type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": pattern, "key": key, "result": {"id": f"kappa_tech:{name}", "count": count}}, indent=2) + '\n')


recipe(P, [" E ", "IAC", " G "], {"E": "kappa_tech:kappa_energy_pipe", "I": "kappa_tech:kappa_item_pipe",
    "A": "kappa_tech:kappa_alloy", "C": "kappa_tech:kappa_network_cable", "G": "kappa_tech:kappa_gas_pipe"}, 4)
recipe(C, ["GAG", "ATA", "GAG"], {"G": "minecraft:gold_ingot", "A": "kappa_tech:kappa_alloy", "T": "kappa_tech:kappa_terminal"}, 1)

lang = A / 'lang/en_us.json'
t = lang.read_text()
if P not in t:
    t = t.replace('  "block.kappa_tech.kappa_network_cable"',
        f'  "block.kappa_tech.{P}": "Kappa Universal Pipe",\n  "item.kappa_tech.{P}": "Kappa Universal Pipe",\n'
        f'  "block.kappa_tech.{C}": "Universal Controller",\n  "item.kappa_tech.{C}": "Universal Controller",\n'
        '  "block.kappa_tech.kappa_network_cable"', 1)
    lang.write_text(t)
json.loads(lang.read_text())
for f in [D / 'kappa_tech/horizon/creative_tab/kappa_tech.json', D / 'minecraft/tags/block/mineable/pickaxe.json']:
    t = f.read_text()
    if P not in t:
        t = t.replace('    "kappa_tech:kappa_network_cable"', f'    "kappa_tech:kappa_network_cable",\n    "kappa_tech:{P}",\n    "kappa_tech:{C}"', 1)
        f.write_text(t)
    json.loads(f.read_text())
print('universal: ok')
