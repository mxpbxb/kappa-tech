"""The Universal pipe's and Universal Controller's files, written over what gen_content.py made.

The white pipe takes the network cable's block, models and drop; its texture is art/pipez/white_pipe.png
(Pipez's item pipe with the colour taken out). The controller is the user's teal block
(art/user/universal_controller.png) with the gold port (art/user/universal_controller_port.png) on its
top, for energy pipes, and the same port in a darker gold on its back, for network cables. The connector
is the controller with its greens turned red (`red`), the gold port on top and an orange one on its back."""
import colorsys, json, pathlib, shutil, sys

R = pathlib.Path(__file__).resolve().parent.parent
M = R / 'mod'
A = M / 'assets/kappa_tech'
D = M / 'data'
P, C, K = 'kappa_universal_pipe', 'kappa_universal_controller', 'kappa_universal_connector'
sys.path.insert(0, str(R / 'art'))
import drive  # noqa: E402  (its PNG reader and writer)


def recolour(rows, change):
    """Each pixel's hue, saturation and value through `change`."""
    def one(px):
        h, s, v = change(*colorsys.rgb_to_hsv(*[c / 255 for c in px[:3]]))
        return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h % 1, min(1, s), min(1, v))) + (px[3],)
    return [[one(px) for px in r] for r in rows]


def red(h, s, v):
    """The controller's green lights red, its teal frame as it is."""
    return (0.0, s * 1.05, v) if s > 0.2 and 0.3 < h < 0.475 else (h, s, v)


def gold(hue, sat, val):
    """The port's gold as another."""
    return lambda h, s, v: (hue, s * sat, v * val) if s > 0.3 and h < 0.2 else (h, s, v)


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
face, gold_port = (drive.read(R / f'art/user/{f}.png') for f in ('universal_controller', 'universal_controller_port'))
for name, rows in [('universal_controller_network', recolour(gold_port, gold(0.10, 1.15, 0.68))), ('universal_connector', recolour(face, red)),
                   ('universal_connector_port', recolour(gold_port, red)),
                   ('universal_connector_tanks', recolour(recolour(gold_port, gold(0.06, 1.25, 0.97)), red))]:
    drive.write(A / f'textures/block/{name}.png', rows)
for b in (C, K):
    sub(D / 'kappa_tech/horizon/block/kappa_terminal.json', D / f'kappa_tech/horizon/block/{b}.json', 'kappa_terminal', b)
    sub(A / 'blockstates/kappa_terminal.json', A / f'blockstates/{b}.json', 'kappa_terminal', b)
    sub(A / 'items/kappa_terminal.json', A / f'items/{b}.json', 'kappa_terminal', b)
    sub(A / 'models/item/kappa_terminal.json', A / f'models/item/{b}.json', 'kappa_terminal', b)
    sub(D / 'kappa_tech/loot_table/blocks/kappa_terminal.json', D / f'kappa_tech/loot_table/blocks/{b}.json', 'kappa_terminal', b)
for b, side, up, back in [(C, 'universal_controller', 'universal_controller_port', 'universal_controller_network'),
                          (K, 'universal_connector', 'universal_connector_port', 'universal_connector_tanks')]:
    side, up, back = (f'kappa_tech:block/{t}' for t in (side, up, back))
    (A / f'models/block/{b}.json').write_text(json.dumps({"parent": "minecraft:block/cube", "textures": {
        "north": side, "east": side, "west": side, "down": side, "south": back, "up": up, "particle": side}}, indent=2) + '\n')


def recipe(name, pattern, key, count):
    (D / f'kappa_tech/recipe/{name}.json').write_text(json.dumps({"type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": pattern, "key": key, "result": {"id": f"kappa_tech:{name}", "count": count}}, indent=2) + '\n')


recipe(P, [" E ", "IAC", " G "], {"E": "kappa_tech:kappa_energy_pipe", "I": "kappa_tech:kappa_item_pipe",
    "A": "kappa_tech:kappa_alloy", "C": "kappa_tech:kappa_network_cable", "G": "kappa_tech:kappa_gas_pipe"}, 4)
recipe(C, ["GAG", "ATA", "GAG"], {"G": "minecraft:gold_ingot", "A": "kappa_tech:kappa_alloy", "T": "kappa_tech:kappa_terminal"}, 1)
recipe(K, ["RAR", "ACA", "RAR"], {"R": "minecraft:redstone_block", "A": "kappa_tech:upgraded_kappa_alloy", "C": f"kappa_tech:{C}"}, 1)

lang = A / 'lang/en_us.json'
t = lang.read_text()
if P not in t:
    t = t.replace('  "block.kappa_tech.kappa_network_cable"',
        f'  "block.kappa_tech.{P}": "Kappa Universal Pipe",\n  "item.kappa_tech.{P}": "Kappa Universal Pipe",\n'
        f'  "block.kappa_tech.{C}": "Universal Controller",\n  "item.kappa_tech.{C}": "Universal Controller",\n'
        f'  "block.kappa_tech.{K}": "Universal Connector",\n  "item.kappa_tech.{K}": "Universal Connector",\n'
        '  "block.kappa_tech.kappa_network_cable"', 1)
    lang.write_text(t)
json.loads(lang.read_text())
for f in [D / 'kappa_tech/horizon/creative_tab/kappa_tech.json', D / 'minecraft/tags/block/mineable/pickaxe.json']:
    t = f.read_text()
    if P not in t:
        t = t.replace('    "kappa_tech:kappa_network_cable"', f'    "kappa_tech:kappa_network_cable",\n    "kappa_tech:{P}",\n    "kappa_tech:{C}",\n    "kappa_tech:{K}"', 1)
        f.write_text(t)
    json.loads(f.read_text())
print('universal: ok')
