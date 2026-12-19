"""Shared reading of Vault Hunters' gen config."""
import os,sys,json,collections,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
M="/mnt/c/Users/mxpbx/AppData/Roaming/PrismLauncher/instances/Vault Hunters 3rd Edition UPDATED 2/minecraft/"
G=M+'config/the_vault/gen/'
R={k:{e['id']:e['1.0'] for e in json.load(open(G+k+'.json'))['keys'] if '1.0' in e} for k in ['templates','template_pools','palettes','themes','loot_tables']}
C={}
def g(k,i):
    if (k,i) not in C:
        v=R[k].get(i); C[k,i]=json.load(open(M+v)) if isinstance(v,str) else v
    return C[k,i]
def tpl(i):
    if ('t',i) not in C:
        v=R['templates'].get(i)
        C['t',i]=None if not v or v.get('type')!='structure' else nbt.load(M+v['path'])
    return C['t',i]
def procs(i,seen=()):
    p=g('palettes',i)
    if not p or i in seen: return
    for t in p['tile_processors']:
        if t['type']=='reference': yield from procs(t.get('id') or t.get('pool'),seen+(i,))
        else: yield t
