"""enc.py: pictures -> the bytes that change, as the player reads them. pictures: a list of (4000 bytes, limit) ; put() lays them into banks of 3968 bytes"""
import numpy as np
BANK=3968
class Rom:
    def __init__(s): s.b=bytearray(); s.h={}; s.stat=dict(lit=0,fill=0,ref=0,litb=0,refb=0)
    def room(s,n):
        if BANK-len(s.b)%BANK<n+2: s.b.append(0xFF); s.pad()
    def pad(s): s.b+=bytes(-len(s.b)%BANK)
    def add(s,a):
        p=len(s.b); s.b+=bytes(a)
    def index(s,p,n): # every 5 bytes in a row that begin here can be used again
        for i in range(p,p+n-4): s.h.setdefault(bytes(s.b[i:i+5]),[]).append(i)
    def find(s,t,p,last):
        """longest piece of what we want at p that the cartridge already has"""
        k=t[p:p+5].tobytes(); b=(0,0)
        if len(k)<5: return b
        for a in s.h.get(k,())[-24:]:
            e=min(63,BANK-a%BANK,len(t)-p,len(s.b)-a); x=np.frombuffer(bytes(s.b[a:a+e]),np.uint8)!=t[p:p+e]; n=int(x.argmax()) if x.any() else e
            if n>b[0]: b=(n,a)
        return b
def cyc(kind,n): return {'s':100+16*n,'l':140+21*n,'f':150+21*n,'r':255+21*n,'k':95}[kind]
def ops(R,cur,t,err,limit):
    """one picture. Writes the ops, changes cur. err: how much it matters, for each byte"""
    d=(cur!=t); P=np.flatnonzero(d); i=0; out=[]; n=len(P)
    while i<n:
        p=int(P[i]); L=t[p:p+63]; f=int((L!=L[0]).argmax()) if (L!=L[0]).any() else len(L); f=min(f,59)
        # only as far as something changes
        def trim(m):
            j=int(np.searchsorted(P,p+m))-1; return int(P[j])-p+1,j+1
        # plain: until two bytes in a row stay as they are, or a long piece of one colour begins
        q=p+1; same=0
        while q<4000 and q-p<63:
            if not d[q]:
                if q+1>=4000 or not d[q+1]: break
            if q+4<=4000 and (t[q:q+4]==t[q]).all() and d[q:q+4].sum()>=3: break
            q+=1
        c=[(('s' if q-p<=8 else 'l'),q-p,None,(1 if q-p<=8 else 2)+q-p)]
        if f>=4: m,_=trim(f); c+=[('f',m,None,3)] if m>1 else []
        m,a=R.find(t,p,None)
        if m>=5: m,_=trim(m); c.append(('r',m,a,4))
        best=None
        for k,m,a,sz in c:
            g=int(d[p:p+m].sum()); v=(sz+.02*cyc(k,m))/g
            if best is None or v<best[0]: best=(v,k,m,a)
        _,k,m,a=best; out.append((p,k,m,a)); i=int(np.searchsorted(P,p+m))
    cost=[cyc(k,m)+20 for _,k,m,_ in out]; tot=sum(cost)
    if tot>limit: # too much for the time: the changes that show least wait for the next picture
        v=[-err[p:p+m][d[p:p+m]].sum()/c for (p,k,m,a),c in zip(out,cost)]; keep=[]; s=0
        for j in np.argsort(v,kind='stable'):
            if s+cost[j]<=limit: keep.append(j); s+=cost[j]
        out=[out[j] for j in sorted(keep)]; tot=s
    pos=0
    for p,k,m,a in out:
        sk=p-pos; R.room(m+8+2*(sk//255))
        while sk>(15 if k=='s' else 255):
            if k=='s' and sk>15 and sk<=255: k='l'; break
            R.add([0xC0,min(sk,255)]); sk-=min(sk,255)
        if k=='s': R.add([(8-m)<<4|sk]); q=len(R.b); R.add(t[p:p+m]); R.index(q,m)
        elif k=='l': R.add([0x80|m,sk]) ; q=len(R.b); R.add(t[p:p+m]); R.index(q,m)
        elif k=='f': R.add([0xC0|m,sk,int(t[p])])
        else: x=0x3000+a%BANK; R.add([0x80,sk,m,0x80|a//BANK,x&255,x>>8])
        cur[p:p+m]=t[p:p+m]; pos=p+m; R.stat[{'s':'lit','l':'lit','f':'fill','r':'ref'}[k]]+=1; R.stat['litb' if k in 'sl' else 'refb']+=m
    R.room(4); R.add([0xFE]); return tot
