# gen.py CUTDIR MUSIC.wav [only] : turns what cutter/cut.sh cut out of the Dreamcast benchmark into the arcade board's data:
# build/gfx.bin (8 MB of picture chips), build/assets.h + build/assets.bin (tables for the program), build/samples.bin (music)
import math,sys,os,re,subprocess,functools,random
import numpy as np
from PIL import Image
CUT,MUSIC=sys.argv[1],sys.argv[2]; os.makedirs("build",exist_ok=True)
PW,PH=512,224  # one cut picture; the screen is its columns 64 to 447
H=["/* made by gen.py */"]; BIN=bytearray()
def data(n,b):
    while len(BIN)&3: BIN.append(0)
    H.append(f"#define {n} (assets+{len(BIN)})"); BIN.extend(b)
def words(n,v): data(n,np.asarray(v,np.int64).astype(">i8").astype(">u2" if 0 else ">i8").tobytes() if 0 else (np.asarray(v,np.int64)&0xFFFF).astype(">u2").tobytes())
def longs(n,v): data(n,(np.asarray(v,np.int64)&0xFFFFFFFF).astype(">u4").tobytes())
def say(*a): print(*a,flush=True)

# ---- colours: 4 bits of red, green, blue and 4 of light
def col(c):
    best=None
    for l in range(15,-1,-1):
        k=17*(0x0F+(l<<1))/0x2D
        q=[min(15,int(v/k+.5)) for v in c[:3]]; e=sum((a*k-v)**2 for a,v in zip(q,c))
        if best is None or e<best[0]-.5: best=(e,l<<12|q[0]<<8|q[1]<<4|q[2])
    return best[1]
def real(v):
    k=17*(0x0F+((v>>12)<<1))/0x2D
    return [(v>>8&15)*k,(v>>4&15)*k,(v&15)*k]
def asboard(p): return np.array([real(col(c)) for c in p],np.float32)
W=np.array([1.,1.35,.8],np.float32)
def near(px,pal):
    """nearest colour of pal for every point; returns numbers and errors"""
    a=px*W**.5; p=np.asarray(pal,np.float32)*W**.5
    d=(a*a).sum(1)[:,None]-2*a@p.T+(p*p).sum(1)[None]
    i=d.argmin(1); return i,np.maximum(d[np.arange(len(a)),i],0)
def fit(px,n=15):
    px=np.asarray(px,np.float32).reshape(-1,3)
    if not len(px): return np.zeros((n,3),np.float32)
    s=px[::max(1,len(px)//12000)]
    q=Image.fromarray(s.astype(np.uint8)[None]).quantize(n,Image.MEDIANCUT); p=np.array(q.getpalette()[:3*n],np.float32).reshape(-1,3)
    if len(p)<n: p=np.concatenate([p,np.repeat(p[:1],n-len(p),0)])
    for _ in range(8):
        i,e=near(s,p)
        for j in range(n):
            m=i==j
            if m.any(): p[j]=s[m].mean(0)
            else: p[j]=s[e.argmax()]; e[e.argmax()]=0
    return asboard(p)

# ---- the picture chips
GFX=np.full(0x800000,0xFF,np.uint8)
def planes(a):  # h x w numbers 0..15 (w a multiple of 8) to bytes: 8 points are 4 bytes
    h,w=a.shape; b=a.reshape(h,w//8,8); return np.stack([np.packbits(b>>p&1,axis=2)[...,0] for p in range(4)],2).reshape(-1).astype(np.uint8)
class Space:
    def __init__(s,start,end): s.at=start; s.end=end
    def take(s,n,align):
        s.at=(s.at+align-1)//align*align; a=s.at; s.at+=n; assert s.at<=s.end,f"picture chips full ({hex(s.at)})"; return a
S8=Space(0x10040,0x70000)   # 8x8 signs, fire
BIG=Space(0x70000,0x800000) # everything else
BLANK8=0x400; BLANK16=0x0FFE0//128*1; BLANK32=None
# clear tiles (all 15): the unused space is all ones already
BLANK16=BIG.take(128,128)//128; BLANK32=BIG.take(512,512)//512
def put8(at,a): GFX[at:at+64]=planes(np.hstack([a,a]))
def put16(code,a): GFX[code*128:code*128+128]=planes(a)
def put32(code,a): GFX[code*512:code*512+512]=planes(a)

# ---- reading the cut pictures
def frames(p): return np.memmap(f"{CUT}/{p}.rgba","u1","r").reshape(-1,PH,PW,4)
PAL={}  # scene -> 4 layers x 32 palettes x 16 words
def pals(scene): return PAL.setdefault(scene,np.zeros((4,32,16),np.uint16))
def setpal(scene,layer,i,p): pals(scene)[layer,i,:len(p)]=[col(c) for c in p]
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)/16-.47
def dither(h,w,k): return (np.tile(BAYER,(h//4+1,w//4+1))[:h,:w]*k)[...,None]

# ======== plates: whole layers that change every few steps. Stored as the board's map memory wants them: column after column
def plate(name,scene,layer,first,npal,pics,ts,cols,rows_page,dith=7.,same=40.,thr=127):
    """pics: list of h x w x 4 pictures whose point (0,0) is map point (0,0). ts: 16 or 32. same: how alike two tiles have to be to be stored once"""
    hh=rows_page*ts; ww=cols*ts
    def tiles(f):
        g=np.zeros((hh,ww,4),np.uint8); h=min(hh,f.shape[0]); g[:h,:min(ww,f.shape[1])]=f[:h,:ww]
        return g.reshape(rows_page,ts,cols,ts,4).transpose(2,0,1,3,4).reshape(cols*rows_page,ts*ts,4)  # column major
    sample=[tiles(f) for f in pics[::max(1,len(pics)//12)]]; t=np.concatenate(sample); on=t[...,3]>thr; t=t[on.any(1)]
    r=np.random.RandomState(1); t=t[r.permutation(len(t))[:1500]]; on=t[...,3]>thr; x=t[...,:3].astype(np.float32); k=np.maximum(on.sum(1),1)[:,None]
    m=(x*on[...,None]).sum(1)/k; sd=np.sqrt((((x-m[:,None])**2)*on[...,None]).sum(1)/k); feat=np.concatenate([m,sd*.7],1); C=feat[r.choice(len(feat),npal,False)]
    for _ in range(15):
        a=((feat[:,None]-C[None])**2).sum(2).argmin(1); C=np.stack([feat[a==i].mean(0) if (a==i).any() else feat[r.randint(len(feat))] for i in range(npal)])
    flat=x.reshape(-1,3); onf=on.reshape(-1)
    for _ in range(3):
        P=[fit(x[a==i][on[a==i]]) for i in range(npal)]
        E=np.stack([(near(flat,p)[1].reshape(len(x),-1)*on).sum(1) for p in P],1); a=E.argmin(1)
    for i,p in enumerate(P): setpal(scene,layer,first+i,p)
    D=dither(ts,ts,dith).reshape(ts*ts,1)
    size=ts*ts//2; blank=BLANK16 if ts==16 else BLANK32; put=put16 if ts==16 else put32
    known={}; prev=[None]*(cols*rows_page); out=[]; made=0
    for f in pics:
        t=tiles(f); on=t[...,3]>thr; x=t[...,:3].astype(np.float32); m=np.zeros((cols*rows_page,2),np.int64); m[:,0]=blank
        todo=[]
        for j in np.where(on.any(1))[0]:
            pv=prev[j]
            if pv is not None and np.array_equal(pv[2],on[j]) and ((x[j]-pv[1])**2)[on[j]].mean()<same: m[j]=pv[0]
            else: todo.append(j)
        if todo:
            X=np.clip(x[todo]+D,0,255).reshape(-1,3); N=[near(X,p) for p in P]; E=np.stack([(e.reshape(len(todo),-1)*on[todo]).sum(1) for _,e in N],1); A=E.argmin(1)
            for n,j in enumerate(todo):
                v=np.where(on[j],N[A[n]][0][n*ts*ts:(n+1)*ts*ts],15).reshape(ts,ts).astype(np.uint8); key=v.tobytes(); c=known.get(key)
                if c is None:
                    at=BIG.take(size,size); c=at//size; put(c,v); known[key]=c; made+=1
                m[j]=(c,first+A[n]); prev[j]=(m[j].copy(),x[j],on[j])
        for j in np.where(~on.any(1))[0]: prev[j]=None
        out.append(m.reshape(-1))
    o=np.concatenate(out); words(name,o); H.append(f"#define BLANKX_{name} 0\n#define {name}_n {len(pics)}\n#define {name}_w {cols*rows_page*2}")
    say(f"  {name}: {len(pics)} pictures, {made} tiles of {ts}, {made*size>>10} KB, chips at {BIG.at>>10} KB")

# ======== figures: things in front, one picture every few steps, cut into rectangles of 16 by 16 tiles
class Shelf:  # tiles lie in rows of 16: a thing in front is a rectangle of them
    def __init__(s): s.base=None; s.x=0; s.y=0; s.h=0; s.rows=0
    def take(s,w,h):
        if s.base is not None and s.x+w>16: s.y+=s.h; s.x=0; s.h=0
        if s.base is None or s.y+h>s.rows: s.rows=64; s.base=BIG.take(16*s.rows*128,16*128)//128; s.x=s.y=s.h=0
        c=s.base+s.y*16+s.x; s.x+=w; s.h=max(s.h,h); return c
    def close(s):
        if s.base is not None: BIG.at=(s.base+(s.y+s.h)*16)*128; s.base=None
SHELF=Shelf()
def rects(m):
    """covers the True places of m with few rectangles (at most 16 by 16)"""
    m=m.copy(); out=[]
    H_,W_=m.shape
    while m.any():
        y=int(np.argmax(m.any(1))); x=int(np.argmax(m[y])); best=None
        for x0 in (x,):
            w=1
            while x0+w<W_ and w<16 and m[y,x0+w]: w+=1
            for ww in range(w,0,-1):
                h=1
                while y+h<H_ and h<16 and m[y+h,x0:x0+ww].mean()>=.75: h+=1
                area=m[y:y+h,x0:x0+ww].sum()
                if best is None or area>best[0]: best=(area,x0,y,ww,h)
        _,x0,y0,w,h=best; sub=m[y0:y0+h,x0:x0+w]; ys,xs=np.where(sub); w=xs.max()+1; h=ys.max()+1; out.append((x0,y0,int(w),int(h))); m[y0:y0+h,x0:x0+w]=False
    return out
class Again:
    def __init__(s,same): s.same=same; s.last=None
    def get(s,f,thr=110):
        on=f[...,3]>thr
        if not on.any(): return None,None
        ys,xs=np.where(on); b=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
        c=np.where(on[...,None],f[...,:3],0)[b[1]:b[3],b[0]:b[2]].astype(np.float32)
        if s.last is not None:
            o,ob,l=s.last
            if o.shape==c.shape and ((o-c)**2).mean()<s.same: return [(x+b[0]-ob[0],y+b[1]-ob[1],code,a) for x,y,code,a in l],None
        return None,(c,b)
    def put(s,k,l): s.last=(k[0],k[1],l)
def cut_thing(f,P,palnums,thr=110):
    """f: h x w x 4. Returns pieces (x, y, code, attr) in points of f. Every tile gets the palette that suits it, a piece is tiles of one palette"""
    on=f[...,3]>thr
    if not on.any(): return []
    ys,xs=np.where(on); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    h=(y1-y0+15)//16*16; w=(x1-x0+15)//16*16; c=np.zeros((h,w,4),np.uint8); c[:y1-y0,:x1-x0]=f[y0:y1,x0:x1]; con=c[...,3]>thr
    th,tw=h//16,w//16; t=c.reshape(th,16,tw,16,4).transpose(0,2,1,3,4).reshape(th*tw,256,4); ton=t[...,3]>thr; px=t[...,:3].astype(np.float32).reshape(-1,3)
    N=[near(px,p) for p in P]; E=np.stack([(e.reshape(th*tw,256)*ton).sum(1) for _,e in N],1); m=ton.any(1).reshape(th,tw); lab=E.argmin(1).reshape(th,tw)
    E=E.reshape(th,tw,-1)
    for y in range(th):  # a tile takes its neighbour's palette when that costs next to nothing: fewer pieces
        for x in range(tw):
            for yy,xx in ((y,x-1),(y-1,x)):
                if yy>=0 and xx>=0 and m[y,x] and m[yy,xx] and E[y,x,lab[yy,xx]]<=E[y,x,lab[y,x]]*1.12+300: lab[y,x]=lab[yy,xx]; break
    out=[]
    for k in range(len(P)):
        mk=m&(lab==k)
        for rx,ry,rw,rh in rects(mk):
            code=SHELF.take(rw,rh)
            for j in range(rh):
                for i in range(rw):
                    n=(ry+j)*tw+rx+i
                    v=np.where(ton[n],N[k][0][n*256:(n+1)*256],15).reshape(16,16).astype(np.uint8) if mk[ry+j,rx+i] else np.full((16,16),15,np.uint8)
                    put16(code+j*16+i,v)
            out.append((int(x0)+rx*16,int(y0)+ry*16,int(code),palnums[k]|(rw-1)<<8|(rh-1)<<12))
    return out
def figpals(a,n):
    """n palettes of 15 colours for all pictures of one figure, fitted tile by tile"""
    T=[]
    for f in a[::max(1,len(a)//24)]:
        on=f[...,3]>110
        if not on.any(): continue
        ys,xs=np.where(on); y0,x0=ys.min(),xs.min(); h=(ys.max()+1-y0+15)//16*16; w=(xs.max()+1-x0+15)//16*16; c=np.zeros((h,w,4),np.uint8); q=f[y0:y0+h,x0:x0+w]; c[:q.shape[0],:q.shape[1]]=q
        t=c.reshape(h//16,16,w//16,16,4).transpose(0,2,1,3,4).reshape(-1,256,4); T.append(t[(t[...,3]>110).sum(1)>8])
    if not T: return [np.zeros((15,3),np.float32)]*n
    t=np.concatenate(T); r=np.random.RandomState(2); t=t[r.permutation(len(t))[:1200]]; on=t[...,3]>110; x=t[...,:3].astype(np.float32)
    if n==1 or len(t)<n: return [fit(x[on])]*n
    k=on.sum(1)[:,None]; m=(x*on[...,None]).sum(1)/k; sd=np.sqrt((((x-m[:,None])**2)*on[...,None]).sum(1)/k); feat=np.concatenate([m,sd*.7],1); best=None
    for trial in range(3):
        C=feat[r.choice(len(feat),n,False)]
        for _ in range(15):
            a_=((feat[:,None]-C[None])**2).sum(2).argmin(1); C=np.stack([feat[a_==i].mean(0) if (a_==i).any() else feat[r.randint(len(feat))] for i in range(n)])
        flat=x.reshape(-1,3); P=[fit(x[a_==i][on[a_==i]]) if (a_==i).any() else fit(x[on]) for i in range(n)]
        for _ in range(4):
            E=np.stack([(near(flat,p)[1].reshape(len(x),-1)*on).sum(1) for p in P],1); a_=E.argmin(1); err=E.min(1).sum(); P=[fit(x[a_==i][on[a_==i]]) if (a_==i).any() else P[i] for i in range(n)]
        if best is None or err<best[0]: best=(err,P)
    return best[1]
def figures(scene,part,L,anchors):
    """L: (name, anchor, first, every, palettes). Table per scene: for every figure first, every, count, anchor, and for every picture its pieces"""
    path=np.fromfile(f"{CUT}/{part}/path.s16","<i2").reshape(600,48,3).astype(np.int64); head=[]; idx=[]; pieces=[]; nextpal=0
    for name,anchor,first,every,npal in L:
        a=frames(f"{part}/{name}"); P=figpals(a,npal); nums=list(range(nextpal,nextpal+npal)); nextpal+=npal
        for k,p in zip(nums,P): setpal(scene,0,k,p)
        head+=[first,every,len(a),anchors.index(anchor),len(idx),0]; most=0
        again=Again(70)
        for f in a:
            f=np.array(f); f[:, :40,3]=0; f[:,472:,3]=0
            l,k=again.get(f)
            if l is None:
                l=cut_thing(f,P,nums)
                if k: again.put(k,l)
            idx.append(len(pieces)//4); most=max(most,len(l))
            for x,y,code,attr in l: pieces+=[x-64,y,code,attr]
            idx.append(len(l))
        SHELF.close(); say(f"  {name}: {len(a)} pictures, up to {most} pieces, chips at {BIG.at>>10} KB")
    assert nextpal<=24,nextpal
    words(f"f{scene}_head",[v for i in range(0,len(head),6) for v in (head[i],head[i+1],head[i+2],head[i+3],head[i+4]//2,0)])
    words(f"f{scene}_idx",idx); words(f"f{scene}_pieces",pieces); H.append(f"#define FIGS{scene} {len(L)}")
    words(f"path{scene}",[v for k in range(600) for q in anchors for v in (path[k,q,0],path[k,q,1])]); H.append(f"#define PATH{scene} {len(anchors)}")
def cams(scene,part):
    """the Dreamcast's camera for every step: screen x = (a x + b y + c z)/64 + d, over the depth; x, y, z in 64ths of a unit"""
    c=np.fromfile(f"{CUT}/{part}/cam.f32","<f4").reshape(600,3,4).astype(float); o=[]; l=[]
    for v in c:
        o+=[round(v[0][0]*64),round(v[0][1]*64),round(v[0][2]*64),round(v[1][0]*64),round(v[1][1]*64),round(v[1][2]*64),round(v[2][0]*16384),round(v[2][1]*16384),round(v[2][2]*16384)]
        l+=[round(v[0][3]*4096),round(v[1][3]*4096),round(v[2][3]*64*16384)]
    assert max(abs(x) for x in o)<32768,max(o)
    words(f"cam{scene}a",o); longs(f"cam{scene}b",l)

# ======== letters, bar, sparks: shared by all scenes
def letters():
    F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
    F=[r for r in F if len(r)==12]; assert len(F)==64
    for i in range(64):
        a=np.array([[F[i][2+y]>>x&1 for x in range(8)] for y in range(8)],np.uint8)
        o=np.full((8,8),15,np.uint8); o[1:,1:][a[:-1,:-1]>0]=1; o[a>0]=0; put8((32+i)*64,o)  # colour 0 the letter, 1 its shadow
    put8(BLANK8*64,np.full((8,8),15,np.uint8))
def small_things(scene):
    """the bar at the top, sparks and dust; palette 31 and 30 of things"""
    hud=[(0,0,0),(255,210,64),(58,16,30),(255,240,192),(240,228,200)]
    setpal(scene,0,31,asboard(hud))
    if scene<4:
        base=np.array([(255,208,160),(255,144,168),(255,224,192),(255,160,64)][scene],float); bg=np.array([(150,55,80),(170,80,100),(90,35,40),(90,40,55)][scene],float)
        d=[tuple(base*(1-f)+bg*f) for f in (.05,.2,.35,.5,.62)]
    else: d=[(255,224,128)]*5
    setpal(scene,0,30,asboard(d+[(164,136,140) if scene==2 else (216,200,212),(224,176,184),(190,130,150),(60,34,40)]))
def bar_and_dots():
    codes=[]
    for k in range(17):
        c=SHELF.take(1,1); a=np.full((16,16),15,np.uint8); a[5:8,:]=2; a[5:8,:k]=1; put16(c,a); codes.append(c)
    words("BAR",codes)
    dots=[]; gy,gx=np.mgrid[0:16,0:16]-7.5; rr=np.hypot(gx,gy*1.29)
    for rad,cl in ((2.3,0),(1.7,1),(1.3,2),(0.8,3),(3.0,6),(2.2,7)):
        c=SHELF.take(1,1); a=np.full((16,16),15,np.uint8); a[rr<rad]=cl+1 if cl<5 else cl; a[rr<rad*.45]=max(0,cl-1) if cl<5 else 6
        if cl>=5: a[(np.arange(16)[:,None]+np.arange(16)[None])%2==1]=15
        put16(c,a); dots.append(c)
    words("DOT",dots)
    eyes=[]
    for rx,ry,ri,half in ((2.6,1.7,.9,0),(3.8,2.4,1.4,0),(5.2,3.2,2.0,1),(5.6,3.5,2.1,1)):
        c=SHELF.take(1,1); a=np.full((16,16),15,np.uint8); e=np.hypot(gx/rx,gy/ry); a[e<1]=5; a[np.hypot(gx,gy)<ri]=8
        if half: a[(np.arange(16)[:,None]+np.arange(16)[None])%2==1]=15
        put16(c,a); eyes.append(c)
    words("EYE",eyes); SHELF.close()

# ======== FLIGHT
def flight():
    say("FLIGHT"); P=0
    figures(0,"0",[(f"h{i}",i,i,10,3) for i in range(6)]+[("screen",6,3,12,1)],list(range(8))); cams(0,"0")
    far=frames("0/far"); FP=figpals(far,4)
    for i,p in enumerate(FP): setpal(0,0,14+i,p)
    idx=[]; pieces=[]
    again=Again(120)
    for f in far:
        q=np.array(f[:,48:464]); l,k=again.get(q)
        if l is None:
            l=cut_thing(q,FP,[14,15,16,17])
            if k: again.put(k,l)
        idx+=[len(pieces)//4,len(l)]
        for x,y,code,attr in l: pieces+=[x-16,y,code,attr]
    SHELF.close(); words("far_idx",idx); words("far_pieces",pieces); say("  far, chips at",BIG.at>>10,"KB")
    sky=np.array(frames("0/sky")[0]); sky[:,:64]=sky[:,64:128][:,::-1]; sky[:,448:]=sky[:,384:448][:,::-1]; sky[...,3]=255
    pic=np.zeros((256,512,4),np.uint8); pic[16:240]=sky; pic[:16]=sky[0]; pic[240:]=sky[-1]
    plate("skyF",0,3,0,8,[pic],32,16,8,dith=10)
    land=[]
    for k in range(30):
        f=np.zeros((256,512,4),np.uint8); f[16:240]=frames(f"0/land{k}")[0]; f[240:]=f[239]; land.append(f)
    plate("land",0,2,0,6,land,16,32,16,dith=8,same=30)
    # the loudspeakers: three turns, eight widths
    T=np.fromfile(f"{CUT}/things.rgba","u1").reshape(-1,PH,PW,4); imgs=[]
    for k in (0,2,4):
        on=T[k][...,3]>110; ys,xs=np.where(on); imgs.append(Image.fromarray(np.array(T[k][ys.min():ys.max()+1,xs.min():xs.max()+1])))
    px=np.concatenate([np.asarray(i)[np.asarray(i)[...,3]>110][:,:3] for i in imgs]).astype(np.float32); AP=fit(px); hz=np.array((200,112,88),np.float32)
    for k,h in enumerate((.02,.22,.45)): setpal(0,0,20+k,asboard(AP*(1-h)+hz*h))
    W_=(9,13,18,24,31,40,51,64); tab=[]
    for im in imgs:
        for w in W_:
            hh=max(3,round(w*im.height/im.width)); q=np.array(im.resize((w,hh),Image.BOX)); v=np.full(((hh+15)//16*16,(w+15)//16*16),15,np.uint8); i,_=near(q[...,:3].reshape(-1,3).astype(np.float32),AP)
            ox=(v.shape[1]-w)//2; v[v.shape[0]-hh:,ox:ox+w]=np.where(q[...,3]>110,i.reshape(hh,w),15)
            tw,th=v.shape[1]//16,v.shape[0]//16; c=SHELF.take(tw,th)
            for y in range(th):
                for x in range(tw): put16(c+y*16+x,v[y*16:y*16+16,x*16:x*16+16])
            tab+=[c,(tw-1)<<8|(th-1)<<12,v.shape[1]//2,v.shape[0],w,hh]
    SHELF.close()
    # where they stand: the Dreamcast's own numbers
    def hsh(x,y):
        h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
    Wd=[]
    def hill(x): return 2.6*math.sin((x*.0143+.159)*6.2832)+1.2*math.sin(x*.0334*6.2832)
    for k in range(26):
        for i in range(13):
            x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10
            Wd+=[round(x*64),round(wz*64),round((3+hsh(i+60,k)*2.6)*64),(i*7+k*3)%3,round((.85+hsh(i+7,k)*.5)*256),int(hsh(i+90,k)*256),round(hill(x)*64)]
    # which can be seen, where and how large: worked out here for every step, so that the program only copies them
    W7=[Wd[i:i+7] for i in range(0,len(Wd),7)]; cam=np.fromfile(f"{CUT}/0/cam.f32","<f4").reshape(600,3,4).astype(float); idx=[]; out=[]
    for s in range(0,600,2):
        travel=s*64//15; base=travel//384; c=cam[s]; near_=[]; far_=[]
        for j in range(17):
            for x,wz,size,kind,hf,ph,hy in W7[(base+j)*13:(base+j)*13+13]:
                z=wz-travel
                if -384<x<384 and z<22*64: continue
                if z<-12*64 or z>90*64: continue
                y=hy-19
                if z<14*64 and -896<x<896: y-=(14*64-z)*27>>6
                v=c@np.array([x/64,y/64,z/64,1.])
                if v[2]<3: continue
                sx=int(v[0]//v[2]); sy=int(v[1]//v[2])
                if sx<-40 or sx>424 or sy<60 or sy>284: continue
                wide=int(size*896/(v[2]*256))
                if wide<6: continue
                q=sum(wide>=t for t in (11,15,20,27,35,45,57)); code,attr,hw,h=tab[(kind*8+q)*6:(kind*8+q)*6+4]; d=v[2]
                (near_ if j<5 else far_).append((sx-hw,sy-h,code,attr|(20 if d<45 else 21 if d<75 else 22)))
        idx+=[len(out),len(near_),len(far_)]
        out+=near_+far_
    assert len(out)<65536; words("amp_idx",idx); words("amp_list",[v for x,y,c,a in out for v in ((x+64)&511,(y+16)&511,c,a)]); say("  loudspeakers:",len(out))

# ======== RACE
def race():
    say("RACE")
    figures(1,"1",[(f"t{i}",i,i%3,8,3) for i in range(6)]+[("screen",6,5,12,1),("gate",7,11,12,2)],list(range(8))); cams(1,"1")
    sky=np.array(frames("1/sky")[0]); sky[:,:64]=sky[:,64:128][:,::-1]; sky[:,448:]=sky[:,384:448][:,::-1]; sky[...,3]=255
    pic=np.zeros((256,512,4),np.uint8); pic[16:240]=sky; pic[:16]=sky[0]; pic[240:]=sky[-1]
    plate("skyR",1,3,0,8,[pic],32,16,8,dith=10)
    g=[]
    for k in range(15):
        f=np.zeros((256,512,4),np.uint8); f[16:240]=frames(f"1/ground{k}")[0]; f[240:]=f[239]; g.append(f)
    plate("ground",1,2,0,10,g,16,32,16,dith=6,same=30)
    # how far every line of the ground goes aside when the camera does: by its depth
    c=np.fromfile(f"{CUT}/1/cam.f32","<f4").reshape(600,3,4).astype(float)
    a=frames("1/ground0")[0][...,3]>127; top=int(np.argmax(a[:, 200:312].any(1))); H.append(f"#define ROAD_TOP {top}")
    words("ROADW",[0 if y<top else min(256,round((y-top+2)*256/(224-top))) for y in range(224)])
    # where the two nearest cars leave exhaust: five puffs each, x, y, size
    pu=[]
    path=np.fromfile(f"{CUT}/1/path.s16","<i2").reshape(600,48,3)
    for s in range(600):
        for i in (0,1):
            x=path[s,i,0]/16; y=path[s,i,1]/16
            for k in range(5):
                q=(s/60*1.7+k*.2+i*.1)%1; pu+=[round(x+math.sin(k*2.3+i)*10*q-8),round(y-4+q*30-8),int(q*3)]
    words("PUFFS",pu)

# ======== CROWD
def crowd():
    say("CROWD")
    figures(2,"2",[("com",0,1,8,2),("laugh",1,180,5,1)],[0,1,11]); cams(2,"2")
    room=frames("2/room"); l=[]
    for k in range(0,len(room),2):
        f=np.array(room[max(k,2)]); f[:,:64]=f[:,64:128][:,::-1]; f[:,448:]=f[:,384:448][:,::-1]; f[...,3]=255; pic=np.zeros((256,512,4),np.uint8); pic[16:240]=f; pic[:16]=f[0]; pic[240:]=f[-1]; l.append(pic)
    plate("room",2,3,0,14,l,32,16,8,dith=8,same=4)
    cats=frames("2/cats"); l=[]
    for k in range(len(cats)):
        pic=np.zeros((256,512,4),np.uint8); pic[16:240]=cats[k]; pic[240:]=pic[239]; l.append(pic)
    plate("cats",2,2,0,8,l,16,32,16,dith=0,same=40)
    a=cats[10][...,3]>127; H.append(f"#define CATS_TOP {int(np.argmax(a.mean(1)>.05))}")

# ======== BATTLE
def battle():
    say("BATTLE")
    figures(3,"3",[(f"k{i}",i,i%6,12,1) for i in range(7)]+[(f"p{i}",7+i,i,10,2) for i in range(4)],list(range(45))); cams(3,"3")
    back=frames("3/back"); l=[]
    for k in range(len(back)):
        f=np.array(back[max(k,1)]); f[:,:64]=f[:,64:128][:,::-1]; f[:,448:]=f[:,384:448][:,::-1]; f[...,3]=255; pic=np.zeros((256,512,4),np.uint8); pic[16:240]=f; pic[:16]=f[0]; pic[240:]=f[-1]; l.append(pic)
    plate("backp",3,3,0,16,l,32,16,8,dith=8,same=110); back_at=lambda k: l[k][16:240]
    pit=frames("3/pit"); l=[]
    for k in range(len(pit)):
        pic=np.zeros((256,512,4),np.uint8); pic[16:240]=pit[k]; pic[240:]=pic[239]; l.append(pic)
    plate("pit",3,2,0,6,l,16,32,16,dith=0,same=40)
    path=np.fromfile(f"{CUT}/3/path.s16","<i2").reshape(600,48,3)
    # where the feet of the four players are: the fire stands behind them
    say("  players' feet at",[int(path[100,7+i,1])//16 for i in range(4)])
    # fire: the Dreamcast's own flames, 24 pictures (steps 100, 104 ...), laid over the stage behind them because the board cannot let light shine through
    fr=frames("3/fire"); under=np.array(back_at(2))[...,:3].astype(np.float32); N=len(fr)
    glowing=(fr[...,:3].astype(np.float32)*(fr[...,3:4]/255.)).max(3)>70; lit=glowing.copy(); lit[:,:,:64]=False; lit[:,:,448:]=False; ys=np.where(lit.any((0,2)))[0]; top=int(ys.min())//8; rows=int(ys.max())//8+1-top
    T=[]; 
    for f in fr:
        a_=f[...,3:4].astype(np.float32)/255; c=np.clip(under+f[...,:3]*a_,0,255); g=np.concatenate([c,np.where(((f[...,:3]*a_).max(2,keepdims=True)>70)&(((f[...,:3]*a_).max(2,keepdims=True)>150)|(np.indices((224,512)).sum(0)[...,None]%2==0)),255,0)],2)[top*8:(top+rows)*8,64:448]
        T.append(g.reshape(rows,8,48,8,4).transpose(2,0,1,3,4).reshape(48*rows,64,4))  # column after column
    allt=np.concatenate(T); on=allt[...,3]>0; used=allt[on.any(1)]; uon=used[...,3]>0; x=used[...,:3]; k=uon.sum(1)[:,None]; mean=(x*uon[...,None]).sum(1)/k
    r=np.random.RandomState(5); C=mean[r.choice(len(mean),6,False)]
    for _ in range(20):
        lab=((mean[:,None]-C[None])**2).sum(2).argmin(1); C=np.stack([mean[lab==i].mean(0) if (lab==i).any() else C[i] for i in range(6)])
    P=[fit(x[lab==i][uon[lab==i]]) for i in range(6)]
    for i,p in enumerate(P): setpal(3,1,1+i,p)
    D=dither(8,8,8.).reshape(64,1); known={}; m=[]
    for t in T:
        for q in t:
            qon=q[:,3]>0
            if not qon.any(): m+=[BLANK8,0]; continue
            px=np.clip(q[:,:3]+D,0,255); N_=[near(px,p) for p in P]; j=int(np.argmin([(e*qon).sum() for _,e in N_])); v=np.where(qon,N_[j][0],15).astype(np.uint8).reshape(8,8); key=v.tobytes(); c=known.get(key)
            if c is None: c=S8.take(64,64)//64; put8(c*64,v); known[key]=c
            m+=[c,1+j]
    words("fire",m); H.append(f"#define FIRE_N {N}\n#define FIRE_ROWS {rows}\n#define FIRE_TOP {top}"); say("  fire: lines",top*8,"to",(top+rows)*8,"tiles",len(known))
    # the strings: 16 by 16 tiles with a line in them, at every slant
    codes=[]
    def line(dx,dy,c):
        a=np.full((16,32 if 0 else 16),15,np.uint8)
        return a
    for c,(lite,dark) in enumerate(((1,2),(3,4))):  # silver, gold
        for d in range(-16,17):  # steep: 16 lines down, d columns aside, begins in the middle of the top
            a=np.full((16,48),15,np.uint8)
            for y in range(16):
                x=16+int(round(d*(y+.5)/16))+(8 if 0 else 0); a[y,x]=lite
                if c and (y&1): a[y,x+1]=dark
            v=a[:, (min(16,16+d)):][:, :32]; put_w=2; code=SHELF.take(2,1); put16(code,v[:,:16]); put16(code+1,v[:,16:32]); codes.append(code)
        for d in range(-16,17):  # flat: 16 columns, d lines down
            a=np.full((48,16),15,np.uint8)
            for x in range(16):
                y=16+int(round(d*(x+.5)/16)); a[y,x]=lite
                if c and (x&1): a[y+1,x]=dark
            v=a[min(16,16+d):][:32]; code=SHELF.take(1,2); put16(code,v[:16]); put16(code+16,v[16:32]); codes.append(code)
    SHELF.close()
    # the strings, worked out here for every second step: a bow through three points, drawn with tiles that have a line in them
    idx=[]; out=[]
    def segment(ax,ay,bx,by,gold):
        dx,dy=bx-ax,by-ay; t=66 if gold else 0
        if abs(dy)>=abs(dx):
            if dy<0: ax,ay,dx,dy=bx,by,-dx,-dy
            if not dy: return
            d=int(round(dx*16/dy)); code=codes[t+d+16]; o=max(0,-d); x,y,left=ax,ay,dy
            while left>16: out.append((x-o,y,code,29|0x0100)); y+=16; x+=d; left-=16
            out.append((ax+dx-d-o,ay+dy-16,code,29|0x0100))
        else:
            if dx<0: ax,ay,dx,dy=bx,by,-dx,-dy
            d=int(round(dy*16/dx)); code=codes[t+33+d+16]; o=max(0,-d); x,y,left=ax,ay,dx
            while left>16: out.append((x,y-o,code,29|0x1000)); x+=16; y+=d; left-=16
            out.append((ax+dx-16,ay+dy-d-o,code,29|0x1000))
    pt=lambda q:(int(q[0]+8)>>4,int(q[1]+8)>>4)
    for s in range(0,600,2):
        at=len(out)
        for i in range(7):
            a,b,c=(path[s,20+i*3+q,:2].astype(float) for q in range(3)); last=pt(a)
            for k in range(1,9):
                m=(8-k)/8; n=k/8; p=pt(a*m*m+b*2*m*n+c*n*n); segment(*last,*p,i==0); last=p
            if path[s,20+i*3,2]>300 and not i&1:
                e=[path[s,q,:2].astype(float) for q in range(41,45)]; q=i*171/1024; segment(*pt(e[0]+(e[2]-e[0])*q),*pt(e[1]+(e[3]-e[1])*q),False)
        idx+=[at,len(out)-at]
    assert len(out)<65536; words("str_idx",idx); words("str_list",[v for x,y,c,a in out for v in ((x+64)&511,(y+16)&511,c,a)]); say("  strings:",len(out))
    setpal(3,0,29,asboard([(255,255,255),(176,152,176),(130,108,134),(255,208,72),(184,132,36)]))

# ======== the two pages
def pages():
    say("pages")
    for n,name in ((4,"title"),(5,"result")):
        a=np.array(np.fromfile(f"{CUT}/page{n}.rgba","u1").reshape(PH,PW,4)); a[...,3]=255; a[:,:64]=a[:,64:65]; a[:,448:]=a[:,447:448]
        if n==5: a[14:210,104:408,:3]=(224,112,140); a[16:208,106:406,:3]=(26,10,18)
        pic=np.zeros((256,512,4),np.uint8); pic[16:240]=a; pic[:16]=a[0]; pic[240:]=a[-1]
        plate(name,n,3,0,24,[pic],32,16,8,dith=8,same=0)
        for i,c in enumerate(((240,228,200),(255,208,64),(224,112,140),(184,168,176),(200,216,72),(255,96,80))): setpal(n,1,i,asboard([c,(12,4,8)]))

def music():
    """the sample chip's numbers of 4 bits, 7,576 a second"""
    ST=[16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552]
    def adpcm(x):
        p=i=0; o=[]
        for v in x:
            d=v-p; s=8 if d<0 else 0; q=min(7,int(abs(d)*4/ST[i])); st=ST[i]; p+=(-1 if s else 1)*(st//8+(st if q&4 else 0)+(st//2 if q&2 else 0)+(st//4 if q&1 else 0)); p=max(-2048,min(2047,p)); i=max(0,min(48,i+[-1,-1,-1,-1,2,4,6,8][q])); o.append(s|q)
        return bytes(o[i]<<4|o[i+1] for i in range(0,len(o)&~1,2))
    raw=subprocess.run(["ffmpeg","-v","error","-i",MUSIC,"-ac","1","-af","highpass=f=70,lowpass=f=3500","-ar","7576","-f","s16le","-"],stdout=subprocess.PIPE,check=True).stdout; m=np.frombuffer(raw,"<i2").astype(float)
    g=float(os.environ.get("GAIN","0")) or 1425/np.abs(m).max(); say("music gain",round(g,4)); m=np.clip(m*g,-2047,2047)
    R_=bytearray(b"\x80"*0x40000); at=0x400
    for i,(a,b) in enumerate(((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46))):
        q=adpcm(m[round(a*7576):round(b*7576)].tolist()); e=at+len(q)-1; R_[(i+1)*8:(i+1)*8+6]=bytes([at>>16,at>>8&255,at&255,e>>16,e>>8&255,e&255]); R_[at:e+1]=q; at=(e+256)&~255
    assert at<=0x40000; open("build/samples.bin","wb").write(R_); say("samples",hex(at))

letters(); small=None; bar_and_dots(); flight(); race(); crowd(); battle(); pages()
for sc in (0,1,2,3): small_things(sc)
for sc in (0,1,2,3,4,5):
    p=pals(sc)
    words(f"PAL{sc}",p.reshape(-1))
random.seed(3)
words("PUSHTAB",[min(65535,round(.0015*(1<<20)/(i/32+.4))) for i in range(1024)])
words("SINE",[round(16384*math.sin(i*math.pi/512)) for i in range(1280)])
music()
H.append(f"#define BLANK8 {BLANK8}\n#define BLANK16 {BLANK16}\n#define BLANK32 {BLANK32}")
open("build/assets.h","w").write("\n".join(H)+"\n"); open("build/assets.bin","wb").write(BIN); open("build/gfx.bin","wb").write(GFX.tobytes())
say("tables",len(BIN)>>10,"KB; 8x8 tiles up to",hex(S8.at),"; picture chips up to",BIG.at>>10,"KB of 8192")
