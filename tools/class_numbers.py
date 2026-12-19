# Prints the number constants and calls of VaultChestModel's static layer methods, in order.
import zipfile,struct,sys
z=zipfile.ZipFile('/mnt/c/Users/mxpbx/Downloads/New folder (5)/the_vault-1.18.2-3.21.6.6884.jar')
b=z.read(sys.argv[1]); p=8
def u(f):
    global p
    v=struct.unpack_from('>'+f,b,p); p+=struct.calcsize('>'+f); return v[0] if len(v)==1 else v
n=u('H'); cp=[None]*n; i=1
while i<n:
    t=u('B')
    if t==1: l=u('H'); cp[i]=b[p:p+l].decode('utf8','replace'); p+=l
    elif t==3: cp[i]=u('i')
    elif t==4: cp[i]=u('f')
    elif t==5: cp[i]=u('q'); i+=1
    elif t==6: cp[i]=u('d'); i+=1
    elif t in(7,8,16,19,20): cp[i]=('r',u('H'))
    elif t in(9,10,11,12,17,18): cp[i]=('rr',u('H'),u('H'))
    elif t==15: cp[i]=('h',u('B'),u('H'))
    i+=1
def res(k):
    v=cp[k]
    while isinstance(v,tuple):
        if v[0]=='r': v=cp[v[1]]
        elif v[0]=='rr': return f'{res(v[1])}.{res(v[2])}'
        else: return v
    return v
u('HHH'); k=u('H'); p+=2*k
def attrs(): 
    out=[]
    for _ in range(u('H')):
        nm=cp[u('H')]; l=u('I'); out.append((nm,p)); globals()['p']=p+l
    return out
for _ in range(u('H')): u('HHH'); attrs()
W={**{x:1 for x in [16,18,21,22,23,24,25,54,55,56,57,58,169,188]},**{x:2 for x in [17,19,20,132]+list(range(153,169))+[178,179,180,181,182,183,184,187,189,192,193,198,199]},185:4,186:4,197:3,200:4,201:4}
for _ in range(u('H')):
    a,nm,ds=u('HHH'); at=attrs(); sv=p
    for n2,o in at:
        if n2!='Code': continue
        p=o; u('HH'); L=u('I'); e=p+L; line=[]; print('\n==',cp[nm],cp[ds])
        while p<e:
            op=u('B')
            if 2<=op<=8: line.append(op-3)
            elif 11<=op<=13: line.append(float(op-11))
            elif op==16: line.append(u('b'))
            elif op==17: line.append(u('h'))
            elif op==18: line.append(res(u('B')))
            elif op in(19,20): line.append(res(u('H')))
            elif op in(182,183,184,185): r=res(u('H')); p+=2 if op==185 else 0; print(line,r.split('.')[-2 if '.' in r else 0][-30:],r.split('/')[0][-5:] if 0 else r.split('.')[1] if '.' in r else ''); line=[]
            elif op in(170,171): print('switch'); break
            else: p+=W.get(op,0)
    p=sv
