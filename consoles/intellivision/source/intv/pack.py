"""pack.py OUT.rom : everything into one cartridge. film.py has drawn before"""
import pickle,sys,os; from film import *; from asm import assemble; import cp1610
R,mt=pickle.load(open('pictures.pkl','rb')); FONT=np.array(open('font.txt').read().split(),int).reshape(64,8)
BGV=[0,0x200,0x400,0x600,0x2000,0x2200,0x2400,0x2600,0x1000,0x1200,0x1400,0x1600,0x3000,0x3200,0x3400,0x3600]
val=lambda slot,f,b: 0x800|slot<<3|f|BGV[b]
BLANK=bytes(64); FULL=bytes([1])*64
bits=lambda p:np.packbits(np.frombuffer(p,np.uint8)).tobytes()
def pb(a): return np.asarray(a,np.uint8).reshape(-1).tobytes()
DICT={}; TXT=[]; LAB=[0]
def pat(p):
    b=bits(p)
    if b not in DICT:
        if LOSSY:
            n=np.unpackbits(np.frombuffer(b,np.uint8))
            if len(DM):
                d=(np.array(DM)!=n).sum(1); j=int(d.argmin())
                if d[j]<=LOSSY: DICT[b]=DN[j]; return DN[j]
            DM.append(n); DN.append(f'p{len(DM)}'); DICT[b]=DN[-1]; PATS.append((DN[-1],b)); return DN[-1]
    return DICT[b]
LOSSY=int(os.environ.get('LOSSY','3')); DM=[]; DN=[]; PATS=[]
EX=set()
def exact(*L): # these signs are never swapped for a similar one
    for p in L:
        b=bits(p)
        if b not in EX: EX.add(b); n=np.unpackbits(np.frombuffer(b,np.uint8)); DM.append(n); DN.append(f'p{len(DM)}'); DICT[b]=DN[-1]; PATS.append((DN[-1],b))
exact(BLANK)
memo={}
def out(lines):
    k='\n'.join(lines)
    if k in memo: return memo[k]
    LAB[0]+=1; n=f'd{LAB[0]}'; memo[k]=n; TXT.append(n+':'); TXT.extend(lines); return n
def cards(L): # [(slot,pattern)] 
    L=sorted(L); o=[]; i=0
    while i<len(L):
        j=i
        while j+1<len(L) and L[j+1][0]==L[j][0]+1: j+=1
        o.append(f'\tdw ${0x3800+L[i][0]*8:X},{j-i+1},'+','.join(pat(p) for _,p in L[i:j+1])); i=j+1
    return out(o+['\tdw 0'])
def cells(C): # {place:value}
    k=sorted(C); o=[]; i=0
    while i<len(k):
        j=i
        while j+1<len(k) and k[j+1]==k[j]+1: j+=1
        o.append(f'\tdw ${0x200+k[i]:X},{j-i+1},'+','.join('$%X'%C[q] for q in k[i:j+1])); i=j+1
    return out(o+['\tdw 0'])
def mobs(M,slot,n): # figures that fill
    X=[];Y_=[];A_=[]
    for i in range(n):
        if i<len(M): x,y,sx,sy,c,_=M[i]; X.append(x+8|0x200|(0x400 if sx==2 else 0)); Y_.append(y+8|0x80|{1:0x100,2:0x200,4:0x300}[sy]); A_.append(0x2800|(slot+2*i)<<3|(c&7)|(0x1000 if c&8 else 0))
        else: X.append(0); Y_.append(0); A_.append(0)
    return out(['\tdw '+','.join('$%X'%v for v in a) for a in (X,Y_,A_)])
SPARK=pb(art('''........ .##..... .##..... ........ .....##. .....##. ........ ........''',1,0)); BARF=pb(art('''........ ........ ........ ######## ######## ........ ........ ........''',1,0))
def barp(n): a=np.frombuffer(BARF,np.uint8).reshape(8,8).copy(); a[:,n:]=0; return pb(a)
exact(SPARK,*[barp(i) for i in range(1,9)])
class Scene:
    def __init__(s,name): s.name=name; s.ev={}; s.slot0={0:BLANK,1:BARF,2:BLANK,3:SPARK}; s.nm=0
    def add(s,t,**k):
        e=s.ev.setdefault(t,{})
        for n,v in k.items(): assert n not in e or n=='card',(s.name,t,n); e[n]=e.get(n,[])+v if n=='card' else v
    def write(s,base,tracks=None,T2=()):
        o=[]
        for t in sorted(s.ev):
            if t>=600: continue
            e=s.ev[t]; assert len(e.get('card',[]))<=23,(s.name,t,len(e['card'])); f=(0x400 if e.get('card') else 0)|(0x800 if e.get('cell') else 0)|(0x1000 if e.get('mob') else 0); w=['$%X'%(t|f)]
            if e.get('card'): w.append(cards(e['card']))
            if e.get('cell'): w.append(cells(e['cell']))
            if e.get('mob'): w.append(e['mob'])
            o.append('\tdw '+','.join(w))
        ev=out(o+['\tdw $3FF']); return [cells(dict(enumerate(base))),cards(list(s.slot0.items())),ev,str(s.nm)]+(tracks or ['0'])
def classes(L,skip=()):
    c,k,b=anim(L); return c,k
EYE6=[(0,0),(1,0),(2,0),(0,1),(1,1),(2,1)]
def eyestates(L): # the six cells of a screen in each state -> per state [(pattern,f,b)]
    r=[]
    for lo,li in L:
        o=np.full((H,W),K); eye(o,0,0,lo,li); s=standing(o); r.append([s[y*20+x] for x,y in EYE6])
    return r
ES=[(0,0),(-1,0),(1,0),(0,1),(0,2)]; EY=eyestates(ES)
def looks(blinks):
    seq=[]; 
    for t in range(600):
        st=[0,2,2,0,0,1,1,0][t//75]
        for b in blinks:
            if b<=t<b+4 or b+10<=t<b+14: st=3
            elif b+4<=t<b+10: st=4
        seq.append(st)
    return seq
def common(sc,name,phases,every,film,step,nfill,eyes,blinks,busy):
    """standing picture with moving signs, film, eye"""
    L=[getattr(bg,name)(*p) for p in phases]; c,k=classes(L); eyecells={}
    for ex,ey in eyes:
        for q,(x,y) in enumerate(EYE6): eyecells[(ey//8+y)*20+ex//8+x]=q
    used=sorted({c[i][0] for i in range(240) if i not in eyecells and any(p!=BLANK for p in k[c[i][0]])}); slot={u:4+i for i,u in enumerate(used)}; n=4+len(used); eslot=n; n+=6
    fill=(n+1)//2*2; fs=[n] if fill>n else []; fs+=list(range(fill+2*nfill,64)); sc.nm=nfill
    base=[]
    for i in range(240):
        if i in eyecells: p,f,b=EY[0][eyecells[i]]; base.append(val(eslot+eyecells[i],f,b))
        else: base.append(val(slot.get(c[i][0],0),c[i][1],c[i][2]))
    for u in used: sc.slot0[slot[u]]=k[u][0]
    for q in range(6): sc.slot0[eslot+q]=EY[0][q][0]
    print(name,'signs that stand',len(used),'fill from',fill,'film',len(fs),'needed',max(len({x[0] for x in cc.values()}-{BLANK,FULL}) for cc,m in film))
    exact(*[x for u in used for x in k[u]],*[x[0] for q in EY for x in q])
    # film
    cur={}; orow={}; last=None; prev=None; pc=None
    for j,(cc,m) in enumerate(film):
        t=j*step
        if last is not None and (cc,m)==last: continue
        P=sorted({x[0] for x in cc.values()}-{BLANK,FULL}); assert len(P)<=len(fs),(len(P),len(fs)); 
        # signs that are there already stay
        keep={q:s for q,s in cur.items() if q in P}; free=[s for s in fs if s not in keep.values()]; new=[]
        row={}; [row.setdefault(cc[i][0],i) for i in sorted(cc)]; P.sort(key=lambda q:row[q]); was={s:orow.get(s,120) for s in free}
        for q in P: # a slot whose old sign was near
            if q not in keep: s=min(free,key=lambda s:abs(was[s]-row[q])); free.remove(s); keep[q]=s; new.append((s,q))
        orow={**orow,**{keep[q]:row[q] for q in P}}
        cur=keep; V={}
        for i,(p,f,b) in cc.items(): V[i]=val(0,0,b) if p==BLANK else val(0,0,f) if p==FULL else val(cur[p],f,b)
        mc=[(fill+2*a+h,m[a][5][h*64:h*64+64]) for a in range(len(m)) for h in (0,1)]
        if t==0:
            for s,q in mc+new: sc.slot0[s]=q
            for i,v in V.items(): base[i]=v
            if nfill: sc.add(0,mob=mobs(m,fill,nfill))
        else:
            D={i:V.get(i,bb0[i]) for i in set(V)|set(pc) if V.get(i,bb0[i])!=pc.get(i,bb0[i])}
            if nfill: sc.add(t,card=mc,mob=mobs(m,fill,nfill))
            h=len(new)//2 if len(new)>14 else len(new); top={s for s,_ in new[:h]}; lim=row[new[h][1]] if h<len(new) else 240 # upper half first, the rest one picture later
            D1={i:v for i,v in D.items() if (i<lim if (v>>3&63) not in {s for s,_ in new} else (v>>3&63) in top)}; sc.add(t+1,card=new[:h],cell=D1)
            if len(D1)<len(D) or h<len(new): sc.add(t+2,card=new[h:],cell={i:v for i,v in D.items() if i not in D1})
        if t==0:
            bb0=[val(eslot+eyecells[i],*EY[0][eyecells[i]][1:]) if i in eyecells else val(slot.get(c[i][0],0),c[i][1],c[i][2]) for i in range(240)]
        pc=V; last=(cc,m)
    # signs that change
    ph=0
    for t in every(name):
        old=ph; t,ph=t if isinstance(t,tuple) else (t,(ph+1)%len(phases)); new=[(slot[u],k[u][ph]) for u in used if k[u][ph]!=k[u][old]]
        while t in sc.ev and (sc.ev[t].get('mob') or len(sc.ev[t].get('card',[]))+len(new)>22): t+=1
        sc.add(t,card=new)
    # eyes
    st=0; s0=looks(blinks)
    for t in range(1,600):
        if s0[t]!=s0[t-1]:
            u=t
            while u in sc.ev and (sc.ev[u].get('cell') or len(sc.ev[u].get('card',[]))>17): u+=1
            a,b=EY[s0[t-1]],EY[s0[t]]; new=[(eslot+q,b[q][0]) for q in range(6) if b[q][0]!=a[q][0]]; D={i:val(eslot+q,b[q][1],b[q][2]) for i,q in eyecells.items() if b[q][1:]!=a[q][1:]}
            sc.add(u,card=new,**(dict(cell=D) if D else {}))
    # bar: 24 points, one more each 25 steps
    for n in range(1,25):
        t=n*25-1; u=t
        while u in sc.ev and (sc.ev[u].get('cell') or len(sc.ev[u].get('card',[]))>19): u+=1
        col=16+(n-1)//8; new=[(2,barp((n-1)%8+1))]; D={}
        if (n-1)%8==0: D[col]=val(2,YE,K); 
        if (n-1)%8==0 and col>16: D[col-1]=val(1,YE,K)
        sc.add(u,card=new,**(dict(cell=D) if D else {}))
    return base,fill,fs
S=[]
sc=Scene('flight'); b,_,_=common(sc,'flight',[(p,) for p in range(8)],lambda n:[t for t in range(5,600,5) if t%10==5],[R['flight',t] for t in range(0,600,10)],10,5,[(112,40)],(150,420),0); S.append(sc.write(b))
sc=Scene('race'); b,_,_=common(sc,'race',[(p,0,0,1,p//4) for p in (0,2,4,6)],lambda n:[t for t in range(4,600) if t%10 in(4,7)],[R['race',t] for t in range(0,600,10)],10,5,[(64,16)],(555,),0); S.append(sc.write(b))
exec(open('scenes2.py').read())
exec(open('build.py').read())
