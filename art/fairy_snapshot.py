"""Snapshot of the Touhou Mobs fairies for kappa_tech's jar item models:
models.json (the five fairy models' parts and boxes, from touhou-mobs native-sdk/src/models_gen.rs)
and each fairy's texture (from the thmobs content package).
usage: snap.py <models_gen.rs> <thmobs.hmod> <out dir>"""
import json, re, sys, zipfile
from pathlib import Path
src, hmod, out = Path(sys.argv[1]).read_text(), sys.argv[2], Path(sys.argv[3])
FAIRIES = {
    "fairy": ("kaguya/ModelTHFairy", "fairy_0"),
    "sunflower_fairy": ("kaguya/ModelSunFlowerFairy", "fairy_10"),
    "ice_fairy": ("jtg/ModelTHFairyIce", "fairy_ice"),
    "nether_fairy": ("jtg/ModelTHFairyJTG", "fairy_zombie"),
    "moon_fairy": ("jtg/ModelTHFairyJTG", "fairy_end_0"),
    "moon_sunflower_fairy": ("jtg/ModelSunFlowerFairyJTG", "fairy_sunflower_end"),
}
num = r"(-?[0-9.]+(?:e-?[0-9]+)?)"
def nums(s): return [float(x) for x in re.findall(num, s)]
models = {}
for mid in sorted({m for m, _ in FAIRIES.values()}):
    start = src.index(f'Model {{ id: "{mid}"')
    end = src.index("    ] },", start)
    block = src[start:end]
    tex = [int(v) for v in re.search(r"tex: \[(\d+), (\d+)\]", block).groups()]
    parts = []
    for line in block.splitlines():
        m = re.search(r'Part \{ name: "([^"]+)", parent: (None|Some\("([^"]+)"\)), pivot: \[([^\]]+)\], rot: \[([^\]]+)\], cubes: &\[(.*)\] \}', line)
        if not m: continue
        cubes = []
        for c in re.finditer(r"Cube \{ tex: \[(\d+), (\d+)\], origin: \[([^\]]+)\], size: \[([^\]]+)\], grow: ([^,]+), mirror: (true|false) \}", m.group(6)):
            cubes.append({"tex": [int(c.group(1)), int(c.group(2))], "origin": nums(c.group(3)), "size": nums(c.group(4)), "grow": float(c.group(5)), "mirror": c.group(6) == "true"})
        parts.append({"name": m.group(1), "parent": m.group(3), "pivot": nums(m.group(4)), "rot": nums(m.group(5)), "cubes": cubes})
    models[mid] = {"tex": tex, "parts": parts}
    print(mid, tex, len(parts), "parts")
out.mkdir(parents=True, exist_ok=True)
(out / "models.json").write_text(json.dumps({"fairies": {k: {"model": m, "texture": t} for k, (m, t) in FAIRIES.items()}, "models": models}, indent=1))
z = zipfile.ZipFile(hmod)
for kind, (_, t) in FAIRIES.items():
    (out / f"{kind}.png").write_bytes(z.read(f"assets/thmobs/textures/entity/{t}.png"))
print("wrote", out)
