"""pack.py : cells -> bytes for the cartridge. A drawing or a change is a list of runs over the 40 x 25 cells:
00nnnnnn leave n cells (0: the end), 01nnnnnn n cells in the last colours, a sign each, 10nnnnnn colours, then n signs, 110nnnnn colours, sign: n times the same, 111nnnnn colours, sign: n cells, every sign one higher"""
import numpy as np
sw=lambda c:(c&2)|((c&1)<<2)|((c&4)>>2)
def attr(kind,f,b,x=0):
    """the colours of a cell; kind 2 stands on the background x that comes from the left, or the other way round"""
    if kind!=2: return 0x80|sw(b)<<4|8|sw(f)
    assert x in (f,b); return sw(f)|8 if b==x else sw(b)|8|0x40
FULL=[0xff]*10
class Scene:
    def __init__(s,k,folder='.'):
        s.shapes={1:[],2:[]}; s.cells=[]; row={}
        for i in range(128): # the built-in signs: only the empty and the full ones matter here
            row[2,i]=(0,)*10 if i==32 else (255,)*10 if i==127 else (1,)
            row[0,i]=(0,)*10 if i in (0,64) else (255,)*10 if i==127 else (1,)
        for l in open(f'{folder}/o{k}.cells'):
            v=l.split()
            if v[0]=='S': s.shapes[int(v[1])].append(list(map(int,v[3:]))); row[int(v[1]),int(v[2])]=tuple(map(int,v[3:]))
            else: n=list(map(int,v[1:])); s.cells.append((n[0],[tuple(n[4+4*i:8+4*i]) for i in range(n[1])],n[2],n[3]))
        # what a cell shows: solid colours get one name, so that they can be written in many ways
        def look(z,x,y):
            r=row[z[0],z[1]]
            if all(x==0 for x in r): return ('solid',(z[3],x,y))
            if all(x==255 for x in r): return ('solid',(z[2],x,y))
            if z[2]==z[3]: return ('solid',(z[2],x,y))
            return (attr(z[0],z[2],z[3],x),z[1])
        s.look=[(p,[look(z,x,y) for z in q]) for p,q,x,y in s.cells]
        s.order()
    def order(s):
        """our own signs in the order in which the first drawing shows them, so that neighbours get neighbouring numbers"""
        for kind in (1,2):
            seen=[]; is_=lambda a:(a&0x80)!=0 if kind==1 else (a&0x80)==0
            for j in range(99):
                for p,q in s.look:
                    if j<len(q):
                        a,c=q[j]
                        if a!='solid' and is_(a) and c>=0xA0 and c not in seen: seen.append(c)
            m={c:0xA0+i for i,c in enumerate(seen)}; s.shapes[kind]=[s.shapes[kind][c-0xA0] for c in seen]
            s.look=[(p,[(a,m[c]) if a!='solid' and is_(a) and c>=0xA0 else (a,c) for a,c in q]) for p,q in s.look]
def ways(z,A):
    """all pairs (colours, sign) of the colours in A that show this"""
    a,c=z
    if a!='solid': return {a:c}
    r={}; c,x,y=c # the colour, the background that comes in and the one that must go out
    for b in A:
        if b&0x80:
            if sw(b>>4&7)!=y: continue
            if c==y: r[b]=0x40
            elif sw(b&7)==c: r[b]=0x7F
        elif x==y:
            f=sw(b&7); inv=b&0x40
            if inv:
                if f==c: r[b]=0x20
                elif c==x: r[b]=0x7F
            elif c==x: r[b]=0x20
            elif f==c: r[b]=0x7F
    return r
def runs(want,have=None):
    """the shortest list of runs; want and have: what the 1000 cells show"""
    A=sorted({a for a,_ in want if a!='solid'}|{attr(0,c[0] if c[0]!=c[2] else (c[0]+1)%8,c[2]) for a,c in want if a=='solid'}); N=len(want); keep=[have is not None and have[i]==want[i] for i in range(N)]; W=[ways(z,A) for z in want]; INF=1e9
    # D[i][a]: fewest bytes for the cells from i on when the last colours are a (None: any)
    D=[None]*(N+1); D[N]={None:(1,None)}
    get=lambda i,a:min(D[i].get(a,(INF,))[0],D[i][None][0])
    for i in range(N-1,-1,-1):
        d={}; best=(INF,None)
        if keep[i]:
            n=1
            while n<63 and i+n<N and keep[i+n]: n+=1
            for m in {n,1}: # leaving cells keeps the colours: all states behind it stay open
                for a in list(D[i+m]): 
                    v=1+D[i+m][a][0]; 
                    if a is None:
                        if v<best[0]: best=(v,('skip',m,None))
                    elif v<d.get(a,(INF,))[0]: d[a]=(v,('skip',m,a))
            if all(keep[i:]): best=(1,('end',))
        for a,c in W[i].items():
            n=0
            while n<63 and i+n<N and a in W[i+n]:
                n+=1; t=get(i+n,a)
                if n+1+t<d.get(a,(INF,))[0]: d[a]=(n+1+t,('same',n,a))
                if n+2+t<best[0]: best=(n+2+t,('new',n,a))
            for up,name in ((0,'fill'),(1,'up')):
                n=0
                while n<31 and i+n<N and W[i+n].get(a)==c+up*n:
                    n+=1
                t=[(3+get(i+m,a),m) for m in range(1,n+1)]
                if t:
                    v,m=min(t,key=lambda q:(q[0],-q[1]))
                    if v<best[0]: best=(v,(name,m,a))
        d[None]=best; D[i]=d
    o=[]; i=0; a=None; ops=[]
    while i<N:
        s=D[i].get(a); 
        if a is None or s is None or D[i][None][0]<=s[0]: s=D[i][None]
        op=s[1]; ops.append((i,op))
        if op[0]=='end': break
        if op[0]=='skip': o.append(op[1]); i+=op[1]; continue
        n,a=op[1],op[2]; c=[W[i+j][a] for j in range(n)]
        if op[0]=='same': o+=[0x40|n]+c
        elif op[0]=='new': o+=[0x80|n,a]+c
        elif op[0]=='fill': o+=[0xC0|n,a,c[0]]
        else: o+=[0xE0|n,a,c[0]]
        i+=n
    o.append(0); return o
def play(o,have=None):
    """what a list of runs shows: the check of the packer"""
    s=list(have) if have is not None else [None]*1000; i=0; p=0; a=0
    while o[p]:
        n=o[p]&63; t=o[p]>>6; p+=1
        if t==0: i+=n; continue
        if t==1: c=o[p:p+n]; p+=n
        elif t==2: a=o[p]; c=o[p+1:p+1+n]; p+=n+1
        else: u=n>>5; n&=31; a=o[p]; c=[o[p+1]+u*j for j in range(n)]; p+=2
        for x in c: s[i]=(a,x); i+=1
    return s
def seen(S):
    """what a screen shows, with the backgrounds from the left: the check of the packer"""
    o=[]
    for i,(a,c) in enumerate(S):
        if i%40==0: x=0
        if a&0x80: x=sw(a>>4&7); f,b=sw(a&7),x
        else: f,b=sw(a&7),x; f,b=(b,f) if a&0x40 else (f,b)
        o.append((b,) if (c==0x40 and a&0x80) or (c==0x20 and not a&0x80) else (f,) if c==0x7F else (f,b,c,a>>7))
    return o
def meant(L): # the same for the plan
    o=[]
    for i,(a,c) in enumerate(L):
        if i%40==0: x=0
        if a=='solid': o.append((c[0],)); x=c[2]; continue
        if a&0x80: x=sw(a>>4&7); f,b=sw(a&7),x
        else: f,b=sw(a&7),x; f,b=(b,f) if a&0x40 else (f,b)
        o.append((f,b,c,a>>7))
    return o
def scene(k,edges,folder='/tmp'):
    s=Scene(k,folder); base=[q[0] for p,q in s.look]; return s,runs(base),[[runs(st(b),st(a)) for a,b in E] for j,E in enumerate(edges) for st in [lambda n:[q[n] if p==j else q[0] for p,q in s.look]]]
if __name__=='__main__':
    import sys
    for k in range(4):
        L=open(f't{k}.txt').read().split('\n'); E=[]
        for j in range(int(L[0].split()[1])): v=L[1+2*j].split(); q=list(map(int,v[3:])); E.append([(q[2*i],q[2*i+1]) for i in range(int(v[2]))])
        s,f,m=scene(k,E); print(k,'shapes',len(s.shapes[1]),len(s.shapes[2]),'first',len(f),'moves',[sum(map(len,x)) for x in m],'all',10*(len(s.shapes[1])+len(s.shapes[2]))+len(f)+sum(sum(map(len,x)) for x in m))
