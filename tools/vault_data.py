"""Packs Vault Hunters 3's rooms, themes, chest loot and altar costs (the user's own pack's
config/the_vault, used with Iskall85's permission) into mod/src/vault/."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'conv.py')).read())
OUT=os.path.expanduser('~/horizon-dev/kappa-tech/mod/src/vault'); os.makedirs(OUT,exist_ok=True)
# Blocks drawn by a block entity, which generated blocks don't have, and other mods' small decor.
GONE=re.compile(r'_(banner|sign|head|skull|bed)$|^(enchanting_table|lectern|decorated_pot|conduit|chest|trapped_chest|ender_chest|shulker_box|beehive|bee_nest|jukebox|brewing_stand|hopper|dispenser|dropper|bell|spawner|diamond_block|emerald_block|gold_block|netherite_block|tnt)$')
guess0=guess
def guess(full):
    ns,n=full.split(':',1)
    if 'plating' in n: n2='iron_block'
    elif 'osseous' in n: n2='bone_block'
    elif 'shingles' in n: n2='blue_terracotta'
    elif ns=='thermal': n2='hay_block'
    elif n=='stick_block': n2='oak_log'
    elif n=='twisted_boards': n2='crimson_planks'
    elif n.endswith('_sand'): n2='sand'
    elif n.startswith('lab_') or n=='plated_concrete': n2='light_gray_concrete'
    elif 'bamboo' in n: n2='bamboo_planks'
    elif n.startswith('candle_holder'): n2='candle'
    elif ns in('supplementaries','ispawner','cookingforblockheads','decorative_blocks') and 'brazier' not in n: n2='air'
    elif ns in('ecologics',) and n=='pot': n2='air'
    else:
        r=guess0(full); return r if r else 'minecraft:air' if any(x in n for x in('potted','flower','pipe','lattice','knot','rail','lantern','mushroom','grass','vine','root','coral','sprout')) else None
    return 'minecraft:'+n2
final0=final
def final(name,props,src=None):
    s=final0(name,props,src); n=s.split('[')[0]
    if n.startswith('minecraft:') and GONE.search(n[10:]): return 'minecraft:air'
    # Valuables anyone could mine by the stack, and blocks whose block entity a generated chunk lacks.
    sub={'iron_block':'light_gray_concrete','barrel':'spruce_planks','furnace':'cobblestone','blast_furnace':'polished_andesite','campfire':'air','soul_campfire':'air'}.get(n[10:])
    if sub: return 'minecraft:'+sub
    if n=='minecraft:petrified_oak_slab': s=s.replace('petrified_','')
    if n.endswith('_wall'): s=re.sub(r'(north|south|east|west)=true',r'\1=low',re.sub(r'(north|south|east|west)=false',r'\1=none',s))
    if n.endswith('_vault_chest'): s=re.sub(r'facing=(up|down)','facing=north',s)
    return s
rng=random.Random(8531)
rooms=sorted(i for i in R['templates'] if i.startswith('the_vault:vault/rooms/common/'))
T={}; names=[]; rows=[]
def tid(n,p):
    k=(n,tuple(sorted(p.items()))); return T.setdefault(k,len(T))
def varint(v):
    o=bytearray()
    while v>127: o.append(v&127|128); v>>=7
    o.append(v); return bytes(o)
def pack(A,size):
    air=tid('minecraft:air',{}); seq=[tid(*A[x,y,z]) if (x,y,z) in A else air for y in range(size[1]) for z in range(size[2]) for x in range(size[0])]
    o=bytearray(); i=0
    while i<len(seq):
        j=i
        while j<len(seq) and seq[j]==seq[i]: j+=1
        o+=varint(seq[i])+varint(j-i); i=j
    return bytes(o)
pieces=[]
start='the_vault:vault/starts/start1'
for r in range(1):
    A=build(start,rng,(21,21,21)); pieces.append(('start',(21,21,21),A))
ps=[p for p,(n,_) in pieces[0][2].items() if n=='the_vault:vault_portal']; print('start portal',sorted(ps))
for i in range(1,7): pieces.append(('tunnel',(11,11,47),load(f'the_vault:vault/tunnels/tunnel{i}')[0]))
for v in range(2):
    for i in rooms: pieces.append((i.split('/')[-1],(47,47,47),build(i,rng,(47,47,47))))
blob=bytearray(); index=[]
for n,s,A in pieces:
    b=pack(A,s); index.append((n,s,len(b))); blob+=b
print(len(pieces),'pieces raw',len(blob),'zlib',len(zlib.compress(bytes(blob),9)),'templates',len(T),STAT)
F={}; fin=[]
def fid(s):
    if s not in F: F[s]=len(F); fin.append(s)
    return F[s]
fid('minecraft:air'); fid('minecraft:bedrock')
TL=list(T); tab=[]
FOREIGN.clear()
for t in THEMES:
    row=[]
    for n,p in TL:
        o=sorted(resolve(t,n,dict(p)),reverse=True); tot=sum(w for w,_ in o)
        c=[(max(1,round(w/tot*1000)),fid(s)) for w,s in o if w/tot>0.0005]; row.append(c)
    tab.append(row)
print('unmapped (stone/air used)',FOREIGN.most_common(60))
# rotations: closure under a quarter turn
def rs(s):
    n,_,p=s.partition('['); q=rotp(dict(x.split('=') for x in p.rstrip(']').split(',') if x)); 
    return n+('['+','.join(f'{k}={v}' for k,v in sorted(q.items()))+']' if q else '')
rotn=[]; i=0
while i<len(fin): rotn.append(fid(rs(fin[i]))); i+=1
print('finals',len(fin))
open(OUT+'/states.txt','w').write('\n'.join(f'{s}\t{r}' for s,r in zip(fin,rotn))+'\n')
# themes: rows most templates share are written once
d=bytearray(); uniq={}; U=[]
for row in tab:
    for c in row:
        k=tuple(c)
        if k not in uniq: uniq[k]=len(U); U.append(k)
d+=varint(len(U))
for k in U:
    d+=varint(len(k))
    for w,f in k: d+=varint(w)+varint(f)
d+=varint(len(TL))
for row in tab:
    for c in row: d+=varint(uniq[tuple(c)])
open(OUT+'/themes.bin','wb').write(d)
h=bytearray(varint(len(index)))
for n,s,l in index: h+=varint(len(n))+n.encode()+b''.join(varint(x) for x in s)+varint(l)
open(OUT+'/rooms.bin','wb').write(h+blob)
print({f:os.path.getsize(OUT+'/'+f) for f in os.listdir(OUT)})
def S(o): return json.dumps(o,separators=(',',':'))
def flat(o,w=1.0,out=None):
    out=collections.Counter() if out is None else out
    if isinstance(o,str): o=g('loot_tables',o) or []
    tot=sum(e.get('weight',1) for e in o) or 1
    for e in o:
        x=w*e.get('weight',1)/tot
        if 'item' in e: c=e['item'].get('count',{}); out[e['item']['id'],c.get('min',1),c.get('max',1)]+=x
        elif 'pool' in e: flat(e['pool'],x,out)
    return out
items={n.split('/')[-1][:-5] for n in J.namelist() if n.startswith('assets/minecraft/items/')}
with open(OUT+'/loot.txt','w') as f:
    for k in('wooden','gilded','living','ornate'):
        for e in g('loot_tables',f'the_vault:{k}_chest_raw')['entries']:
            c=flat(e['pool']); ok={a:w for a,w in c.items() if a[0].startswith('minecraft:') and a[0][10:] in items}
            print(k,e['roll'],'dropped',[a[0] for a in c if a not in ok],[(a[0][10:],a[1],a[2],round(w,3)) for a,w in ok.items()])
            f.write(f"#\t{k}\t{e['roll'].get('min',e['roll'].get('count'))}\t{e['roll'].get('max',e['roll'].get('count'))}\n")
            for a,w in ok.items(): f.write(f"{a[0]}\t{a[1]}\t{a[2]}\t{max(1,round(w*10000))}\n")
ing=json.load(open(M+'config/the_vault/vault_altar/vault_altar_ingredients.json'))['LEVELS']
with open(OUT+'/altar.txt','w') as f:
    for lv,pools in ing.items():
        for p,es in pools.items():
            for e in es:
                it=[REN.get(x['item'][10:],x['item'][10:]) for x in e['value']['items'] if x['item'].startswith('minecraft:')]; it=[x for x in it if x in items]
                a=e['value']['amount']
                if it: f.write(f"{lv}\t{p}\t{e['weight']}\t{a['min']}\t{a['max']}\t{e['value']['scale']}\t{','.join(it)}\n")
print(list(ing), sum(1 for _ in open(OUT+'/altar.txt')))
