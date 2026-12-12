"""Kappa Tech item textures from other mods' art, recoloured to the Kappa's colours. Writes
art/user/items/ (which make_art.py copies as they are). Pure Python.

- kappa_wrench: Pipez's wrench (henkelmax, used with permission), its greys turned Kappa teal.
- the five pipe upgrades: Pipez's, their green chevrons turned Kappa teal.
- purple_pipe (art/pipez/): Pipez's item pipe turned purple, hue only, for the Kappa Network Cable.
- gensokyo_bloom: Botania's Daybloom (Vazkii, Botania License), as it is.
- fairy_milk and bloom_nectar: Botania's mana bottle, its mana turned milk white and nectar gold.

usage: kappa_items.py
"""
import struct
import zlib
from pathlib import Path


def read(p):
    """An 8-bit PNG as rows of RGBA."""
    d=open(p,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; i=8; idat=b''; plte=None; trns=None
    while i<len(d):
        n=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]; c=d[i+8:i+8+n]; i+=12+n
        if t==b'IHDR': w,h,bd,ct,_,_,il=struct.unpack('>IIBBBBB',c)
        elif t==b'PLTE': plte=c
        elif t==b'tRNS': trns=c
        elif t==b'IDAT': idat+=c
    raw=zlib.decompress(idat); ch={6:4,2:3,3:1,0:1,4:2}[ct]; bpp=max(1,ch*bd//8); stride=(w*ch*bd+7)//8
    rows=[];prev=bytearray(stride);o=0
    for y in range(h):
        f=raw[o];o+=1;line=bytearray(raw[o:o+stride]);o+=stride
        for x in range(stride):
            a=line[x-bpp] if x>=bpp else 0;b=prev[x];c=prev[x-bpp] if x>=bpp else 0
            if f==1:line[x]=(line[x]+a)&255
            elif f==2:line[x]=(line[x]+b)&255
            elif f==3:line[x]=(line[x]+(a+b)//2)&255
            elif f==4:
                pp=a+b-c;pa,pb,pc=abs(pp-a),abs(pp-b),abs(pp-c)
                line[x]=(line[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
        rows.append(line);prev=line
    px=[]
    for y in range(h):
        r=[];L=rows[y]
        for x in range(w):
            if ct==6:r.append(tuple(L[x*4:x*4+4]))
            elif ct==2:r.append(tuple(L[x*3:x*3+3])+(255,))
            elif ct==4:r.append((L[x*2],)*3+(L[x*2+1],))
            elif ct==0:r.append((L[x],)*3+(255,))
            elif ct==3:
                if bd==8: k=L[x]
                else:
                    per=8//bd; k=(L[x//per]>>(8-bd*(x%per+1)))&((1<<bd)-1)
                a=trns[k] if trns and k<len(trns) else 255
                r.append(tuple(plte[k*3:k*3+3])+(a,))
        px.append(r)
    return w,h,px
def write(p,w,h,px):
    raw=b''.join(b'\x00'+bytes(sum((list(c) for c in row),[])) for row in px)
    def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
HERE = Path(__file__).resolve().parent
OUT = HERE / "user" / "items"


def lum(c):
    return (c[0] * 3 + c[1] * 6 + c[2]) / 10


def ramp(stops, t):
    """A colour `t` (0 to 1) along `stops`."""
    t = min(max(t, 0.0), 1.0) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    f = t - i
    return tuple(round(stops[i][k] + (stops[i + 1][k] - stops[i][k]) * f) for k in range(3))


TEAL = [(18, 44, 46), (40, 104, 106), (77, 165, 168), (150, 214, 206), (214, 244, 236)]
MILK = [(150, 150, 146), (214, 212, 204), (246, 246, 240), (255, 255, 255)]
NECTAR = [(120, 62, 8), (200, 120, 18), (240, 178, 40), (255, 226, 120)]


def recolour(src, dst, pick, stops, lo=40, hi=230):
    w, h, px = read(src)
    out = []
    for row in px:
        line = []
        for c in row:
            if c[3] and pick(c):
                line.append(ramp(stops, (lum(c) - lo) / (hi - lo)) + (c[3],))
            else:
                line.append(c)
        out.append(line)
    write(dst, w, h, out)


def hue_shift(src, dst, hue):
    """src with every pixel hue set to hue (0 to 1), its saturation and brightness kept."""
    import colorsys
    w, h, px = read(src)
    out = []
    for row in px:
        line = []
        for c in row:
            hh, ss, vv = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
            r, g, b = colorsys.hsv_to_rgb(hue, ss, vv)
            line.append((round(r * 255), round(g * 255), round(b * 255), c[3]))
        out.append(line)
    write(dst, w, h, out)


def grey(c):
    return max(c[:3]) - min(c[:3]) <= 24


def green(c):
    return c[1] > c[0] + 30 and c[1] > c[2] + 30


def blue(c):
    return c[2] > c[0] + 30 and c[2] >= c[1]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pz, bo = HERE / "pipez", HERE / "botania"
    hue_shift(pz / "item_pipe.png", pz / "purple_pipe.png", 280 / 360)
    recolour(pz / "wrench.png", OUT / "kappa_wrench.png", grey, TEAL)
    for tier in ("basic", "improved", "advanced", "ultimate", "infinity"):
        recolour(pz / f"{tier}_upgrade.png", OUT / f"{tier}_pipe_upgrade.png", green, TEAL, 60, 220)
    (OUT / "gensokyo_bloom.png").write_bytes((bo / "daybloom.png").read_bytes())
    recolour(bo / "mana_bottle.png", OUT / "fairy_milk.png", blue, MILK, 60, 230)
    recolour(bo / "mana_bottle.png", OUT / "bloom_nectar.png", blue, NECTAR, 60, 230)


if __name__ == "__main__":
    main()
