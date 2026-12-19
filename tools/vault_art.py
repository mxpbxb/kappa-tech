"""Takes the vault's art from the user's own copy of Vault Hunters 3 (used with Iskall85's permission)
into art/vault/: textures, the altar's, obelisk's and portal's models, and the chests' models built as
block models from the mod's entity model (its boxes, read from VaultChestModel.class by jx1).
usage: vault_art.py <the_vault jar> <boxes text>"""
import ast, json, re, sys, zipfile
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1]); A='assets/the_vault/'; O=Path(__file__).resolve().parent.parent/'art'/'vault'; O.mkdir(parents=True,exist_ok=True); NS='kappa_tech'
def tex(src,dst):
    (O/(dst+'.png')).write_bytes(z.read(f'{A}textures/{src}.png'))
    if f'{A}textures/{src}.png.mcmeta' in z.namelist(): (O/(dst+'.png.mcmeta')).write_bytes(z.read(f'{A}textures/{src}.png.mcmeta'))
for b in ['vault_altar','vault_stone','vault_cobblestone','polished_vault_stone','vault_stone_bricks','obelisk_base','obelisk_bottom','obelisk_sides','obelisk_top','obelisk_lower_active','obelisk_upper_active','obelisk_lower_inactive','obelisk_upper_inactive']: tex('block/'+b,b)
tex('block/polished_chiseled_vault_stone','chiseled_vault_stone'); tex('block/portal/rainbow','vault_portal'); tex('block/ore/stone/vault_rock','vault_rock_ore'); tex('block/vault_crate_boss','vault_crate')
tex('item/vault_crystal','vault_crystal'); tex('item/vault_rock','vault_rock')
CH={'wooden_vault_chest':('vault_chest','Hardened'),'gilded_vault_chest':('vault_gilded_chest','Hardened'),'living_vault_chest':('vault_mossy_chest','Mossy'),'ornate_vault_chest':('vault_ornate_chest','Hardened')}
def re_tex(o): return {k:re.sub(r'^the_vault:block/(?:portal/)?',f'{NS}:block/vault/',v) for k,v in o.items()}
for src,dst in [('vault_altar','vault_altar'),('obelisk_active','vault_obelisk_lit'),('obelisk_inactive','vault_obelisk')]:
    m=json.loads(z.read(f'{A}models/block/{src}.json')); m['textures']=re_tex(m['textures']); m.pop('groups',None); m.pop('credit',None)
    print(dst,'extent',[min(e['from'][i] for e in m['elements']) for i in range(3)],[max(e['to'][i] for e in m['elements']) for i in range(3)])
    (O/(dst+'.json')).write_text(json.dumps(m,indent=1))
print(z.read(A+'models/block/template_vault_crate.json')[:900])
sec=Path(sys.argv[2]).read_text().split('\n==')
def boxes(name):
    s=[x for x in sec if x.startswith(' create'+name)][0].split('\n')[1:]; cur=None; uv=None; out=[]; base=(0,0,0)
    for l in s:
        m=re.match(r'(\[.*\]) (\S+)',l)
        if not m: continue
        try: a=ast.literal_eval(m[1])
        except Exception: continue
        if len(a)==1 and isinstance(a[0],str): cur={'b':[],'o':(0,0,0),'r':(0,0,0),'n':a[0]}; out.append(cur)
        elif len(a)==2: uv=a
        elif len(a)==7: cur['b'].append((uv,a[:6]))
        elif len(a)==3: cur['o']=a
        elif len(a)==6: cur['o'],cur['r']=a[:3],a[3:]
    return out
for c,(t,l) in CH.items():
    tex('entity/chest/'+t,c); els=[]; lid=root=(0,0,0)
    for p in boxes(l):
        # `base` and `lid` hang from `chest`, and the mossy chest's leaves from the lid.
        if p['n']=='chest': root=p['o']
        if p['n'] in('base','lid'): p['o']=[a+b for a,b in zip(p['o'],root)]
        if p['n']=='lid': lid=p['o']
        child=p['n'].startswith('cube'); ox,oy,oz=[a+(b if child else 0) for a,b in zip(p['o'],lid)]
        for (u,v),(x,y,zz,w,h,d) in p['b']:
            iw,ih,idp=int(w),int(h),int(d)
            k=lambda q:[round(i/8,4) for i in q]
            f={'down':k([u+idp,v,u+idp+iw,v+idp]),'up':k([u+idp+iw,v+idp,u+idp+2*iw,v]),
               'west':k([u+idp,v+idp+ih,u,v+idp]),'north':k([u+idp+iw,v+idp+ih,u+idp,v+idp]),
               'east':k([u+2*idp+iw,v+idp+ih,u+idp+iw,v+idp]),'south':k([u+2*idp+2*iw,v+idp+ih,u+2*idp+iw,v+idp])}
            if h==0: f={a:f[a] for a in('up','down')}
            e={'from':[round(x+ox,3),round(y+oy,3),round(zz+oz,3)],'to':[round(x+ox+w,3),round(y+oy+h,3),round(zz+oz+d,3)],'faces':{a:{'uv':b,'texture':'#chest'} for a,b in f.items()}}
            ax=[(a,r) for a,r in zip('xyz',p['r']) if r]
            if ax: e['rotation']={'origin':[ox,oy,oz],'axis':ax[0][0],'angle':round(ax[0][1]*57.29578*2)/2}
            els.append(e)
    print(c,len(els),'extent',[min(e['from'][i] for e in els) for i in range(3)],[max(e['to'][i] for e in els) for i in range(3)])
    (O/(c+'.json')).write_text(json.dumps({'parent':'minecraft:block/block','textures':{'chest':f'{NS}:block/vault/{c}','particle':'minecraft:block/'+('oak_planks' if c[0] in 'wl' else 'deepslate')},'elements':els},indent=1))
print(len(list(O.iterdir())))
