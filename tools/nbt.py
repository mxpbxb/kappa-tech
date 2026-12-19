import gzip,struct
def load(path):
    b=open(path,'rb').read()
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    p=0
    def s():
        nonlocal p
        n=struct.unpack_from('>H',b,p)[0]; p+=2; v=b[p:p+n].decode('utf8','replace'); p+=n; return v
    F={1:'>b',2:'>h',3:'>i',4:'>q',5:'>f',6:'>d'}
    def v(t):
        nonlocal p
        if t in F:
            x=struct.unpack_from(F[t],b,p)[0]; p+=struct.calcsize(F[t]); return x
        if t==8: return s()
        if t in(7,11,12):
            n=struct.unpack_from('>i',b,p)[0]; p+=4; c={7:'b',11:'i',12:'q'}[t]; x=struct.unpack_from(f'>{n}{c}',b,p); p+=struct.calcsize(f'>{n}{c}'); return list(x)
        if t==9:
            u=b[p]; p+=1; n=struct.unpack_from('>i',b,p)[0]; p+=4; return [v(u) for _ in range(n)]
        if t==10:
            d={}
            while True:
                u=b[p]; p+=1
                if u==0: return d
                k=s(); d[k]=v(u)
        raise ValueError(t)
    t=b[p]; p+=1; s(); return v(t)
