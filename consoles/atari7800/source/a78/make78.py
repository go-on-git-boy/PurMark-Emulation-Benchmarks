"""make78.py : everything into data.bin, tables.h, tables.s. Order: t6.py (pictures) first"""
from build78 import *; import strings78; from figs78 import marks,CT; import pickle
from master import shot
R,SEQ=pickle.load(open('/tmp/bg.pkl','rb')); FIG=pickle.load(open('/tmp/figs.pkl','rb')); A2=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'arr2.npz'))
FONT=np.array(open('font.txt').read().split(),int).reshape(64,8)
pool=Pool(); pool.free[103:124]=[[] for _ in range(21)]; hdr={}
def cols_for(n): # which third of a page each strip takes: even sums
    c=[0]*3; o=[0]*14
    for i in np.argsort([-x for x in n]): k=int(np.argmin(c)); o[i]=k*40; c[k]+=n[i]
    return o
def header(beh,pals,spal,seg,colx,first,flist,modes,vecs,hi=None):
    """beh 14, pals 14,4,3, seg 14 x 10 palettes, colx first column of each strip"""
    b=bytearray(196)
    for z in range(14):
        b[z]=beh[z]
        for p in range(4):
            for c in range(3): b[(1+p*3+c)*14+z]=pals[z][p][c]
        b[13*14+z]=modes[z]
    b+=bytes(spal)
    for z in range(14):
        for i in range(10):
            lo=colx[z]+i*4; h=0xA0
            if hi and hi[z] is not None and 2<=i<8: lo=hi[z]+(i-2)*4; h=0xC0
            p=int(seg[z][i])<<5|28; b+=bytes((lo,0x40,h,p,0)) if i==0 else bytes((lo,p,h,i*16))
    assert len(b)==782,len(b); b+=bytes([len(first)]); assert len(first)<256
    for k,s,c,n in first: b+=bytes((k,s,c&255,n|(c>>8)<<7))
    b+=bytes([len(flist)]); [b.extend((h+0x1800&255,h+0x1800>>8,len(r),*r)) for h,r in flist]; at=len(b)
    for v in vecs: b+=bytes(v)
    return b,at
def chunks(hd,steps):
    """the plan in pieces of 4 KB. returns [bytes], where the steps begin"""
    o=[bytearray(hd)]; assert len(hd)<4000,len(hd); begin=(0,len(hd))
    for s in steps:
        if len(o[-1])+len(s)>4096-3: o[-1]+=b'\x80NN'; o.append(bytearray())
        o[-1]+=s
    return o,begin
out=[]; report=[]
CURVE=lambda M,t,i:[M[t][('s',i,k)][:2] for k in range(3)]
def extras(m,pal,eyes=False):
    """bar and sparks: fixed places"""
    bar=np.zeros((16,24),np.uint8); bar[7:9]=1; a=np.zeros((16,4),np.uint8); a[4:6,1:3]=3; a[3,1]=a[6,2]=2; b=np.zeros((16,4),np.uint8); b[4:6,1]=2; b[5,1]=3
    if eyes: a[:]=0; a[4,1:3]=3; a[5]=3; a[6,1:3]=3; a[5,1:3]=1; b=a
    for q,(s,c,at,pl) in enumerate(((bar,504,1984,3),(a,510,None,7),(b,511,None,7))):
        g=pack(s); k,sc=pool.put(g); m.first.append((k,sc,c,g.shape[1])); at is not None and m.firstlists.append((at,[1,c&255,pl<<5|(32-g.shape[1]),0xE0,0,0]))
def band(m,R):
    """the four players stand in the list of the background of strips 8 to 11, with the fourth palette of these strips. Heads and arms have two pictures"""
    A=[shot(3,t,160,224,1<<6,over=4,shadow=0,CT=1,NOBITS=1,BAND=1) for t in NOD]; beg=[(0 if z%2==0 else 128)|41 for z in range(14)]; ad=[[],[]]
    for z in (8,9,10,11):
        fr=[a[z*16:z*16+16].astype(float) for a in A]; pal=[0x00,0x3A,0x23] if z<9 else group_fit(np.concatenate([f[f[...,3]>120][:,:3] for f in fr])); R[z]=(R[z][0],[*map(list,R[z][1][:3]),pal],*R[z][2:])
        for x0 in (24,96):
            c=[]
            ff=[index(f[:,x0:x0+36],110,pal) for f in fr[:2 if z<9 else 1]]; q=np.where(np.any([f.any(0) for f in ff],0))[0]; l,h=q[0]//4,q[-1]//4+1
            for f in ff: s=pack(f)[:,l:h]; at=m.col.get(h-l,-1,600); k,sc=pool.put(s); m.first.append((k,sc,at,h-l)); c.append(at)
            dl=(z//2<<8)+beg[z]; beg[z]+=4
            for q in (0x5000,0x5800):
                m.firstlists.append((q+dl-0x1800,[c[0]&255,3<<5|32-(h-l),AREA[c[0]>>8],x0+l*4]))
                if len(c)>1: assert c[0]>>8==c[1]>>8; [ad[k].append((q+dl-0x1800,[c[k]&255])) for k in (0,1)]
    m.firstlists.append((2000,beg))
    for t in range(12,590):
        if t%15<2: q=ad[t//15%2]; m.lists[t]+=q[:4] if t%15==0 else q[4:]
NOD=[306,321]
PG=[]
for s in range(4): # what stands behind goes first: it needs whole thirds of a strip
    N=[len(R[s][z][3]) for z in range(14)]; colx=cols_for(N); pg=[]
    for z in range(14): q=[pool.put(a,slots=(colx[z],colx[z]+128)) for a in pack(R[s][z][3])]; pg.append([k*2+(c>=128) for k,c in q])
    PG.append((colx,pg))
for s in range(4):
    setch(CHS[s]); m=Movie(pool,cap=[12,8,8,6][s],lead=[10,20,20,int(os.environ.get("LEAD","32"))][s]); T=[(f,f.group) for f in FIG[s]] if s<3 else None; spal=[0]*12
    if s==0:
        for f,_ in T: # crumbs go
            for k in [k for k,(p,_,_) in f.src.items() if (p[...,3]>f.cut).sum()<16]: f.tl=[None if v and v[0]==k else v for v in f.tl]
        T=[(f,g) for f,g in T if any(f.tl)]
        ids=sorted({f.group[1] for f,_ in T}); P={}
        for i in ids:
            px=np.concatenate([p[p[...,3]>120][::7,:3] for f,_ in T if f.group[1]==i for p,_,_ in f.src.values()]); P[i]=group_fit(px)
        P[0]=[0,0x25,0x29] # the ginger one
        life={i:[min(t for f,_ in T if f.group[1]==i for t in range(600) if f.tl[t]),max(t for f,_ in T if f.group[1]==i for t in range(600) if f.tl[t])] for i in ids}; own={}; busy=[-1]*4; now_=[None]*4
        for i in sorted(ids,key=lambda i:life[i][0]):
            a,b=life[i]; fr=[q for q in range(4) if busy[q]<a]
            if fr: q=min(fr,key=lambda q:busy[q]); now_[q]=P[i]; new=1
            else: q=min(range(4),key=lambda q:((pal78.LAB[now_[q]]-pal78.LAB[P[i]])**2).sum()); P[i]=now_[q]; new=0
            busy[q]=max(busy[q],b); own[i]=(q,new)
        print('chain',life,own)
        for i in ids:
            if not own[i][1]: continue
            t0=min(t for f,_ in T if f.group[1]==i for t in range(600) if f.tl[t]); 
            for c in range(3):
                if t0==0: spal[own[i][0]*3+c]=P[i][c]
                else: m.pokes[t0].append((0x31+own[i][0]*4+c,P[i][c]))
        for f,_ in T: m.fig(f,4+own[f.group[1]][0],P[f.group[1]])
        sp=4
    elif s<3:
        gs=[('car',0),('car',1),('car',2),('gate',0)] if s==1 else [('mic',0),('laugh',0)]
        for q,g in enumerate(gs):
            px=np.concatenate([p[p[...,3]>120][:,:3] for f,_ in T if f.group==g for p,_,_ in f.src.values()]); pal=group_fit(px); pal=[0,0x34,0x09] if g==('car',0) else pal; print(g,[(hex(c),RGB[c].astype(int).tolist()) for c in pal]); spal[q*3:q*3+3]=pal
            for f,_ in T:
                if f.group==g: f.pal=(4+q,pal)
        if s==2: spal[9:12]=[0x00,0x1A,0x0E]
        for f,_ in T: m.fig(f,*f.pal)
        sp=7 if s==2 else 7
    else:
        K,M=FIG[3]; sh=strings78.shapes(); spal[9:12]=[0x16,0x07,0x0E]; ad={}
        for k,(a,dx,dy) in sh.items():
            for gold in (0,1): ad[k,gold]=m.direct(pack(a*(1 if gold else 2)))
        L=[[None]*600 for _ in range(7*7)]
        for i in range(7):
            for t in range(600):
                u=(t+i)//8*8-i; u=max(0,u)
                if t==0 or t==u or u<=0: pc=strings78.lay(CURVE(M,t if t==u else 0,i))[:7]
                for q in range(7):
                    if q<len(pc): (k,x,y)=pc[q]; y=int(round(y))+24; L[i*7+q][t]=(ad[k,int(i==0)],int(round(x+(sh[k][1] if k[0]=='s' else 0)))&255,y+(sh[k][2] if k[0]=='f' else 0)) if 8<y<=247 else None
        m.slots+=L[:0]
        D=[f for f in K]; px=np.array([np.concatenate([p[p[...,3]>120][:,:3] for p,_,_ in f.src.values()]).mean(0) for f in D]); c=pal78.lab(px); cen=c[[0,2,5]]
        for _ in range(10): a=fit78.d2(c,cen).argmin(1); cen=np.array([c[a==k].mean(0) if (a==k).any() else c[k] for k in range(3)])
        for q in range(3):
            if (a==q).any():
                pal=group_fit(np.concatenate([p[p[...,3]>120][:,:3] for f,k in zip(D,a) if k==q for p,_,_ in f.src.values()])); spal[q*3:q*3+3]=pal
                for f,k in zip(D,a):
                    if k==q: f.pal=(4+q,pal)
        L=[l for l in L if any(l)]; m.slots+=L[:49]; band(m,R[3])
        for f in D: m.fig(f,*f.pal)
        sp=7
    extras(m,sp,s==2); assert len(m.slots)<=50,len(m.slots)
    colx,pg=PG[s]
    v=[tuple(pg[z][SEQ[s][z][t]] for z in range(14)) for t in range(600)]; uv=sorted(set(v)); 
    pals=[[list(map(int,p)) for p in R[s][z][1]] for z in range(14)]; pals[0]=pals[0][:3]+[BAR]
    out.append((m,[R[s][z][0] for z in range(14)],pals,spal,[R[s][z][2] for z in range(14)],colx,[0x40]*14,uv,v,None)); print('scene',s,'ghosts',getattr(m,'ghosts',0),'objects in a strip',crowd_check(m,None),'slots',len(m.slots),'columns first',sum(q[3] for q in m.first),'vectors',len(uv),'free',sum(e-b for f in pool.free for b,e in f),flush=True)
# ---- the two pages
def line(s,big=False): # 16,320 of 0/1
    a=np.zeros((16,320),np.uint8); return a
def letters(a,x,y,s,tall=1):
    for i,c in enumerate(s):
        g=FONT[ord(c)-32]; 
        for r in range(8*tall):
            for b in range(8):
                if g[r//tall]>>(7-b)&1: a[y+r,x+i*8+b]=1
def bits(a): return np.packbits(a,axis=1)
def page(im,text,sides=None,night=False):
    """im 224,160,3; text {strip:(picture 16,320, [colour of each 32 points])}"""
    m=Movie(pool); extras(m,7); m.first=m.first[1:]; m.firstlists=[]; beh=[];pals=[];seg=[];o=[];modes=[]
    for z in range(14):
        fr=im[z*16:z*16+16][None]
        if z in text:
            a,c,bh=text[z]; u=sorted(set(c)); beh.append(bh); pals.append([[0,u[k] if k<len(u) else 0,0] for k in range(4)]); seg.append([u.index(x) for x in c]); o.append(bits(a)); modes.append(0x43)
        else: b,p,a,q,e=(fit78.night if night else fit78.zone)(fr,4); beh.append(b); pals.append([list(map(int,x)) for x in p]); seg.append(a); o.append(pack(q[0])); modes.append(0x40)
    colx=cols_for([1]*14); pg=[]
    for z in range(14): k,c=pool.put(o[z],slots=(colx[z],colx[z]+128)); pg.append(k*2+(c>=128))
    return m,beh,pals,[0]*12,seg,colx,modes,[tuple(pg)],[tuple(pg)]*600,sides
setch(2.4); im=shot(4,120,160,224)[...,:3].copy(); im[191]=im[191,:1]; Tx={}
def centre(s,y=4,tall=1,extra=None):
    a=np.zeros((16,320),np.uint8); letters(a,(320-len(s)*8)//2,y,s,tall)
    if extra: letters(a,8,extra[1],extra[0])
    return a
bh=lambda z:int(pal78.near(pal78.lab(np.median(im[z*16:z*16+16,:10].reshape(-1,3),0)))[0])
Tx[2]=(centre('EMULATION BENCHMARKS'),[0x0E]*10,bh(2)); b=np.zeros((16,320),np.uint8); letters(b,120,4,'ATARI 7800'); Tx[12]=(b,[0x0E]*10,bh(12))
b=np.zeros((16,320),np.uint8); letters(b,76,0,'YOU ARE BEING MEASURED'); letters(b,3,7,'VERSION 3'); Tx[13]=(b,[0x37]*10,bh(13))
out.append(page(im,Tx))
im=shot(5,300,160,224)[...,:3]; wide=shot(5,300,320,224)[...,:3]; Tx={}
INK=[0x1A,0x07,0x0E,0x0E,0x0E,0x0E,0x1A,0x37,0x0A,0x0A]
for z in range(2,12):
    fr=wide[z*16:z*16+16].astype(float); a=np.zeros((16,320),np.uint8); c=[INK[z-2]]*10
    for i in (0,1,8,9):
        q=fr[:,i*32:i*32+32]; k=int(pal78.near(pal78.lab(np.percentile(q.reshape(-1,3),75,axis=0)))[0]); c[i]=k; l=pal78.lab(q)[...,0]; l0=pal78.LAB[k][0]; a[:,i*32:i*32+32]=l/l0>.45
        if i==1: a[:,58:64]=0
        if i==8: a[:,256:262]=0
    if len(set(c))>4:
        u=[]; [u.append(x) for x in c if x not in u]; 
        while len(u)>4: x=min(((p,q) for p in u for q in u if p<q and INK[z-2] not in (p,q)),key=lambda w:((pal78.LAB[w[0]]-pal78.LAB[w[1]])**2).sum()); c=[x[0] if y==x[1] else y for y in c]; u.remove(x[1])
    Tx[z]=(a,c,0x00)
out.append(page(im,Tx,[None,None]+[24*i for i in range(10)]+[None,None]))
# ---- the plans
H=[]
for m,beh,pals,spal,seg,colx,modes,uv,v,hi in out:
    hd,at=header(beh,pals,spal,seg,colx,m.first,m.firstlists,modes,uv,hi); H.append((m,hd,at,uv,v))
free=pool.whole()+list(range(103,120)); n=0
for m,hd,at,uv,v in H:
    k0=free[n]; base=0x8000|(k0&3)<<12; idx={u:base+at+i*14 for i,u in enumerate(uv)}; st=m.stream([idx[x] for x in v]); st=st if len(m.slots) else st[:1]; ch,b=chunks(hd,st); ks=free[n:n+len(ch)]; assert len(ks)==len(ch),'the cartridge is full'
    for i,c in enumerate(ch):
        if c[-3:]==b'\x80NN': c[-2:]=bytes((ks[i+1]>>2,0x80|(ks[i+1]&3)<<4))
        c=c.ljust(4096,b'\0'); pool.rom[ks[i]]=np.frombuffer(bytes(c),np.uint8).reshape(16,256); pool.free[ks[i]]=[]
    hdr[len(hdr)]=(ks[0]>>2,0x80|(ks[0]&3)<<4,ks[0]>>2,(0x80|(ks[0]&3)<<4)+(b[1]>>8),b[1]&255); n+=len(ch); print('plan',len(hdr)-1,'pieces',len(ch),'bytes',sum(map(len,st)),'largest',max(map(len,st)))
# ---- the song: a bank of its own, 600 places for each of 4 tones, 3000 pictures of loudness
f=A2['f']; a=A2['a']; no=A2['noise']; vf=A2['vf']; va=A2['va']
print('music',{k:A2[k].shape for k in A2.files},a.max(),no.max(),va.max())
G=[float(x) for x in os.environ.get('GAIN','2.1 1.9 1.25 2.1').split()]
b=np.zeros(16384,np.uint8); N=np.where(f[0]>0,1789790/(2*np.maximum(f[0],1))-7,0).clip(0,65535).astype(int); b[0:600]=N&255; b[768:768+600]=N>>8
for k in (1,2): b[768*(k+1):768*(k+1)+600]=np.where(f[k]>0,15700/(2*np.maximum(f[k],1))-1,0).round().clip(0,255)
sc=np.array([4]*240+sum([[i]*630 for i in range(4)],[])+[3]*3000)[:3000]; g=np.array(G+[1.3])[sc]
V=(a/ a.max()*15*1.0*g).round().clip(0,15).astype(int); q=V.sum(0)+0; top=27; V=np.where(q>top,(V*top/np.maximum(q,1)).round(),V).astype(int)
base=0x960; q=np.arange(3000)
L=np.zeros((3,3072),np.uint8); nz=(no/max(no.max(),1e-9)*9*g).round().clip(0,15).astype(int); FT=float(os.environ.get('FART','5')); fv=(va/max(va.max(),1e-9)*FT).round().clip(0,15).astype(int); fp=(2096/np.maximum(vf,60)-1).round().clip(5,31).astype(int)
nz=np.minimum(nz,7)*(not os.environ.get('MUTE')); V=V*(not os.environ.get('MUTE')); L[0,:3000]=V[0]<<4|V[1]; L[1,:3000]=V[2]<<4|nz; L[2,:3000]=np.where(fv>0,fv<<5|fp,0)
base=768*4; b[base:base+3*3072]=L.reshape(-1); mk=30; pool.rom[mk*4:mk*4+4]=b.reshape(4,16,256); print('music bank',mk,'free strips',len(free)-n)
pool.rom.tofile('data.bin')
open('tables.s','w').write(f'MUSICBANK={mk}\nMUSLOT=768\nMUSFR=3072\nMUSEND={0x8000+base+3072}\n')
c=lambda n,v:f'static const u8 {n}[{len(v)}]={{'+','.join(map(str,v))+'};\n'
open('tables.h','w').write(''.join(c(n,[hdr[i][k] for i in range(6)]) for k,n in enumerate(('HB','HH','SB','SH','SL')))+c('font',list(map(int,FONT.reshape(-1)))))
