import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vh.py')).read())
import random,struct,zipfile,hashlib,zlib
REPORT=len(sys.argv)<2
THEMES=['cave','cave_deepslate','lush_cave','ice','desert','mesa','mushroom','nether_crimson','nether_warped','nether_soul','end_void','haunted','season_fall','season_spring']
J=zipfile.ZipFile('/mnt/c/Users/mxpbx/AppData/Roaming/PrismLauncher/libraries/com/mojang/minecraft/26.3/minecraft-26.3-client.jar')
VAN={}
for n in J.namelist():
    if n.startswith('assets/minecraft/blockstates/') and n.endswith('.json'):
        d=json.loads(J.read(n)); p=collections.defaultdict(set)
        def addkv(k,v):
            for x in str(v).split('|'): p[k].add(x.lower())
        for k in d.get('variants',{}):
            for kv in filter(None,k.split(',')): addkv(*kv.split('='))
        def wh(o):
            for k,v in o.items():
                if k in('OR','AND'): [wh(x) for x in v]
                else: addkv(k,v)
        for m in d.get('multipart',[]):
            if 'when' in m: wh(m['when'])
        VAN['minecraft:'+n.split('/')[-1][:-5]]=dict(p)
REN={'grass':'short_grass','chain':'iron_chain','grass_path':'dirt_path'}
COL='white|orange|magenta|light_blue|yellow|lime|pink|gray|light_gray|cyan|purple|blue|brown|green|red|black'
COLX={'violet':'purple','indigo':'blue','aqua':'cyan'}
FOREIGN=collections.Counter()
# Blocks of Vault Hunters that Kappa Tech has itself.
OWN={'the_vault:'+k:'kappa_tech:'+v for k,v in {'vault_stone':'vault_stone','vault_cobblestone':'vault_cobblestone','polished_vault_stone':'polished_vault_stone',
 'chiseled_vault_stone':'chiseled_vault_stone','vault_stone_bricks':'vault_stone_bricks','vault_stone_bricks_cracked':'vault_stone_bricks','bumbo_polished_vault_stone':'chiseled_vault_stone','vault_stone_pillar':'polished_vault_stone','vault_portal':'vault_portal',
 'wooden_chest':'wooden_vault_chest','gilded_chest':'gilded_vault_chest','living_chest':'living_vault_chest','ornate_chest':'ornate_vault_chest',
 'gilded_strongbox':'gilded_vault_chest','living_strongbox':'living_vault_chest','ornate_strongbox':'ornate_vault_chest','treasure_chest':'ornate_vault_chest'}.items()}
OWN['the_vault:vault_bedrock']='minecraft:bedrock'
ORE={'larimar':'iron_ore','benitoite':'gold_ore','alexandrite':'emerald_ore','painite':'diamond_ore','black_opal':'emerald_ore','wutodie':'diamond_ore','echo':'ancient_debris'}
OWNPROPS={'wooden_vault_chest':{'facing'},'gilded_vault_chest':{'facing'},'living_vault_chest':{'facing'},'ornate_vault_chest':{'facing'},'vault_portal':{'axis'}}
SUF=['stairs','vertical_slab','slab','wall','fence_gate','fence','trapdoor','door','log','wood','leaves','carpet','pane','button','pressure_plate','layer','pillar']
def guess(full):
    """A vanilla block for one of another mod's."""
    ns,n=full.split(':',1)
    n=n.strip()
    if ns=='the_vault':
        if n.startswith('ore_'): return 'minecraft:'+ORE.get(n[4:],'ancient_debris')
        if any(x in n for x in('door','spawner','coin','barrel','altar','controller','error','placeholder','jukebox','pylon','monolith','statue','sconce','smoke','splatter','layer')): return 'minecraft:air'
        if 'liquid' in n: return 'minecraft:water'
    for a,b in COLX.items(): n=re.sub(r'\b'+a+r'\b|(?<=_)'+a+'|^'+a,b,n)
    m=re.match(r'('+COL+')_',n); col=m.group(1) if m else None
    if 'glass' in n or 'crystal' in n or 'gelatin' in n: return f'minecraft:{col}_stained_glass'+('_pane' if 'pane' in n else '') if col else 'minecraft:glass'
    if 'pastel' in n or 'plastic' in n: return f'minecraft:{col}_concrete' if col else 'minecraft:white_concrete'
    S={'rocky_dirt':'coarse_dirt','mossy_stone':'mossy_cobblestone','rocky_stone':'cobblestone','glow_lichen_growth':'short_grass','oak_support':'air','brazier':'campfire','sack':'air','wall_lantern':'air','soul_brazier':'soul_campfire','void_liquid':'water'}
    if n in S: return 'minecraft:'+S[n]
    suf=next((s for s in SUF if n==s or n.endswith('_'+s) or (s=='pillar' and 'pillar' in n)),None)
    base=n[:-len(suf)-1] if suf and n.endswith('_'+suf) else n
    toks=[t for t in re.split('_',base) if t not in('cut','polished','small','brick','bricks','tiles','tile','layered','cracked','smooth','chiseled','twisted','cottage','mossy','rough','paved','shingles','block','stripped','frameless','overgrown','mystic','swamp','bark','beam','thatch','hedge','carved')]
    WOOD=['oak','spruce','birch','jungle','acacia','dark_oak','crimson','warped','mangrove','cherry']
    woodmap={'azalea':'oak','blossom':'cherry','coconut':'jungle','walnut':'dark_oak','driftwood':'birch','ebony':'dark_oak','willow':'mangrove','maple':'acacia','palm':'jungle','redwood':'acacia','wooden':'oak','witch':'dark_oak','burnt':'dark_oak','chromatic':'warped','velara':'oak','tenos':'birch','idona':'crimson','wendarr':'birch'}
    stone={'limestone':'sandstone','dripstone':'dripstone_block','tuff':'tuff','andesite':'andesite','granite':'granite','diorite':'diorite','calcite':'calcite','deepslate':'deepslate','crimsite':'red_nether_bricks','veridium':'prismarine','asurine':'prismarine_bricks','ochrum':'sandstone','scorchia':'blackstone','scoria':'blackstone','sandstone':'sandstone','blackstone':'blackstone','netherrack':'netherrack','nether':'nether_bricks','end':'end_stone_bricks','stone':'stone','living':'mossy_cobblestone','rock':'stone','ornate':'deepslate_tiles','gilded':'blackstone','ancient':'cut_copper','ashen':'basalt','sandy':'sandstone','velvet':'red_wool','meat':'nether_wart_block','flesh':'nether_wart_block','sweets':'pink_terracotta','dirt':'dirt','snow':'snow_block','ice':'packed_ice','marble':'quartz_block','basalt':'basalt','prismarine':'prismarine','soul':'soul_soil','mud':'mud','brick':'bricks','shale':'deepslate','jade':'prismarine','jasper':'red_terracotta','permafrost':'packed_ice','gold':'gold_block','iron':'iron_block','bone':'bone_block','obsidian':'obsidian','clay':'clay','moss':'moss_block','myalite':'purpur_block','biotite':'blackstone','duskbound':'blackstone','midori':'prismarine','corundum':'amethyst_block','quartz':'quartz_block','purpur':'purpur_block','coal':'coal_block','cobblestone':'cobblestone','mushroom':'mushroom_stem'}
    fam=None
    for t in toks:
        if t in stone: fam=('s',stone[t]); break
        if t in WOOD: fam=('w',t); break
        if t in woodmap: fam=('w',woodmap[t]); break
    if 'dark_oak' in base: fam=('w','dark_oak')
    if not fam: fam=('w','oak') if suf in('fence','fence_gate','trapdoor','door','log','wood','leaves') else None
    if not fam: return None
    k,v=fam
    if k=='w':
        c=[f'{v}_{suf}'] if suf else [f'{v}_planks']
        if suf=='vertical_slab': c=[f'{v}_planks']
        if v in('crimson','warped') and suf in('log','wood'): c=[f'{v}_stem']
        if suf in('pillar','layer'): c=[f'{v}_log']
        c+=[f'{v}_planks']
    else:
        b=v[:-6] if v.endswith('_block') else v[:-1] if v.endswith(('bricks','tiles')) else v
        c=[f'{b}_{suf}',f'{v}_{suf}'] if suf in('stairs','slab','wall') else []
        if suf=='layer': c=['air']
        c+=[v]
    return next(('minecraft:'+x for x in c if 'minecraft:'+x in VAN),None)
def parse(s):
    s=s.split('{')[0].strip(); m=re.match(r'([^\[]+)(?:\[(.*)\])?',s); n=m.group(1).strip()
    if ':' not in n: n='minecraft:'+n
    return n,dict(kv.strip().split('=') for kv in (m.group(2) or '').split(',') if '=' in kv)
def kind(n):
    n=n.split(':')[1]
    return next((s for s in SUF if n==s or n.endswith('_'+s)),n)
def final(name,props,src=None):
    """The 26.3 block state string for `name`, keeping what fits of the template's properties."""
    if name in OWN: out=OWN[name]
    elif name.startswith('minecraft:'):
        out='minecraft:'+REN.get(name[10:],name[10:])
        if out not in VAN and out!='minecraft:light': FOREIGN[name]+=1; return 'minecraft:air'
    else:
        out=guess(name)
        if out is None: FOREIGN[name]+=1; return 'minecraft:stone'
    if out in('minecraft:air','minecraft:cave_air','minecraft:void_air'): return 'minecraft:air'
    if out=='minecraft:light': return 'minecraft:light[level=%s]'%props.get('level','10')
    p=dict(src or {}); p.update(props)
    if out.startswith('kappa_tech:'): ok={k:None for k in OWNPROPS.get(out[11:],())}
    else: ok=VAN[out]
    q={}
    for k,v in p.items():
        if k in ok and (ok[k] is None or v.lower() in ok[k] or k in('north','south','east','west','up') and v in('true','false','none','low','tall','side')):
            if ok[k] is not None and v.lower() not in ok[k] and not out.endswith('_wall'): continue
            q[k]=v.lower()
    if out.endswith('_leaves'): q['persistent']='true'
    if 'campfire' in out: q['lit']=p.get('lit','true')
    if out in('minecraft:water','minecraft:lava'): q={}
    return out+('['+','.join(f'{k}={v}' for k,v in sorted(q.items()))+']' if q else '')
def resolve(theme,name,props):
    """What the theme's palette makes of a template block: [(weight, state)]."""
    if name=='kappa_tech:marker_obelisk': return [(1,'@obelisk')]
    if name=='the_vault:placeholder': name0='PH:'+props.get('type','').upper()
    else: name0=None
    cur=[(1.0,name,dict(props),name0)]
    for t in PROC[theme]:
        new=[]
        for w,n,p,ph in cur:
            hit=None
            if t['type']=='placeholder' and ph=='PH:'+t['target'].upper():
                l=t['levels'][0]; pr=l['probability']
                hit=[(pr,l['success']),(1-pr,l['failure'])]
            elif ph is None:
                tt=t
                if t['type']=='leveled': tt=t['levels'][0]
                if tt['type']=='weighted_target':
                    tn,tp=parse(tt['target'])
                    if tn==n and all(str(p.get(k,''))==v for k,v in tp.items()) and '{' not in tt['target']: hit=[(1.0,tt['output'])]
            if hit is None: new.append((w,n,p,ph)); continue
            for pr,o in hit:
                tot=sum(o.values()) or 1
                for s,ww in o.items():
                    if pr*ww<=0: continue
                    a,b=parse(s); q=dict(p) if kind(a)==kind(n) or True else {}
                    q.update(b); new.append((w*pr*ww/tot,a,q,None))
        cur=new
    agg=collections.Counter()
    for w,n,p,ph in cur:
        if ph: FOREIGN[ph]+=1; agg['minecraft:air']+=w; continue
        agg[final(n,p)]+=w
    return [(w,s) for s,w in agg.items()]
PROC={}
for t in THEMES:
    st=g('template_pools',g('themes','the_vault:classic_vault_'+t)['starts'])
    P=st[0]['value']['palettes'] if 'value' in st[0] else None
    PROC[t]=[q for p in P for q in procs(p)]
# ---- templates: rooms with their decor set in ----
ROT={'north':'east','east':'south','south':'west','west':'north'}
DIR={'up':(0,1,0),'down':(0,-1,0),'north':(0,0,-1),'south':(0,0,1),'east':(1,0,0),'west':(-1,0,0)}
OPP={'up':'down','down':'up','north':'south','south':'north','east':'west','west':'east'}
def rotp(p):
    q={k:v for k,v in p.items() if k not in('north','east','south','west')}
    for k in('north','east','south','west'):
        if k in p: q[ROT[k]]=p[k]
    if p.get('facing') in ROT: q['facing']=ROT[p['facing']]
    if p.get('axis') in('x','z'): q['axis']='z' if p['axis']=='x' else 'x'
    if 'rotation' in p: q['rotation']=str((int(p['rotation'])+4)%16)
    if 'orientation' in p: q['orientation']='_'.join(ROT.get(x,x) for x in p['orientation'].split('_'))
    if p.get('shape') in('north_south','east_west'): q['shape']='east_west' if p['shape']=='north_south' else 'north_south'
    return q
def rot(v,r):
    x,y,z=v
    for _ in range(r): x,z=-z,x
    return x,y,z
def load(i):
    """{pos: (name, props)}, jigsaws [(pos, front, pool, name)]"""
    if ('L',i) in C: return C['L',i]
    t=tpl(i)
    if t is None: C['L',i]=None; return None
    P=t.get('palette') or t['palettes'][0]; A={}; js=[]
    for b in t['blocks']:
        s=P[b['state']]; n=s['Name']; p=s.get('Properties',{})
        if n=='minecraft:jigsaw':
            nb=b['nbt']; js.append((tuple(b['pos']),p['orientation'].split('_')[0],nb.get('pool'),nb.get('name')))
            n,p=parse(nb.get('final_state','minecraft:air'))
        if n in('minecraft:structure_void',): continue
        if n=='the_vault:placeholder' and p.get('type','').upper()=='OBJECTIVE': n,p='kappa_tech:marker_obelisk',{}
        A[tuple(b['pos'])]=(n,p)
    C['L',i]=(A,js,t['size']); return C['L',i]
def pick(pool,rng,depth=0):
    if isinstance(pool,str): pool=g('template_pools',pool)
    if not pool or depth>12: return None
    e=rng.choices(pool,[max(x['weight'],0) for x in pool])[0]
    if 'value' in e: return e['value']['template']
    return pick(e.get('reference') or e.get('pool'),rng,depth+1)
STAT=collections.Counter()
def build(i,rng,size):
    A,js,_=load(i); A=dict(A); todo=[(p,f,pool,0,0) for p,f,pool,_ in js]
    while todo:
        pos,front,pool,_,dep=todo.pop()
        if not pool or pool in('minecraft:empty','the_vault:empty') or dep>4: continue
        if '/altars/' in pool: continue
        t=pick(pool,rng)
        if not t or t=='the_vault:empty': continue
        L=load(t)
        if L is None: STAT['missing '+t]+=1; continue
        B,bj,_=L
        cand=[(p,f,r) for p,f,_,n in bj if n=='the_vault:decor' for r in range(4) if (lambda q:q)(f if f in('up','down') else [f,ROT[f],ROT[ROT[f]],ROT[ROT[ROT[f]]]][r])==OPP[front]]
        if not cand: STAT['no jigsaw '+t]+=1; continue
        jp,_,r=rng.choice(cand); d=DIR[front]; at=tuple(a+b for a,b in zip(pos,d)); off=rot(jp,r)
        STAT['placed']+=1
        for p,(n,pr) in B.items():
            q=rot(p,r); q=tuple(a+b-c for a,b,c in zip(at,q,off))
            if not all(0<=c<s for c,s in zip(q,size)): continue
            for _ in range(r): pr=rotp(pr)
            if n=='the_vault:placeholder' or n.startswith('ispawner'): pass
            A[q]=(n,pr)
        for p,f,pl,n in bj:
            if p==jp: continue
            q=rot(p,r); q=tuple(a+b-c for a,b,c in zip(at,q,off))
            for _ in range(r): f=ROT.get(f,f)
            todo.append((q,f,pl,0,dep+1))
    return A
def show(A,size,ax,v):
    W=size[0] if ax==2 else size[2]
    for y in range(size[1]-1,-1,-1):
        print('%2d '%y+''.join(('.' if (A.get((x,y,v) if ax==2 else (v,y,x),('minecraft:air',))[0]) in('minecraft:air','minecraft:cave_air') else '#' if 'stone' in (A.get((x,y,v) if ax==2 else (v,y,x))[0]) else 'o') for x in range(W)))
