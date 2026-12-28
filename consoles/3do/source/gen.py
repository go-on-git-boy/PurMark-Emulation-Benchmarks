# gen.py : everything the game shows or plays that is calculated before it runs: data.h and data.s (tables, models, pictures, the sound program) and music.bin.
# The things are the ones of models.py (the Dreamcast's, with fewer corners, shared with the PlayStation version); textures, skies and the film of the screens are drawn by the PlayStation's own lines (ps1art.py).
# Needs numpy and Pillow
import math,re,sys,wave,struct
import numpy as np
from PIL import Image

# ---- the PlayStation's drawing lines: its textures (B, PAL), tables, skies (I, p1, p2) and the 16 pictures of the eye (IM)
src=open('ps1art.py').read()
def part(a,b): i=src.index(a) if a else 0; return src[i:src.index(b)]
ns={'__name__':'art'}
exec(part('',"def cells(n)"),ns)
exec(part('# ---- two skies',"# ---- sounds"),ns)
ns['film']=[]
exec(part('# ---- the film','defs="typedef'),ns)
B,PAL=ns['B'],ns['PAL']; import logo
TABLES=[s for s in ns['o'] if re.match(r'static const \w+ (sint|grow|push|boxes|dice|seats)\[',s)]; assert len(TABLES)==6
A=[] # the assembler file
def words(name,w):
    A.append(f".balign 4\n.globl {name}\n{name}:")
    for i in range(0,len(w),8): A.append(".word "+",".join(str(x) for x in w[i:i+8]))
def bytes_(name,b):
    b=bytes(b)+bytes(-len(b)%4); words(name,[str(x) for x in struct.unpack('>%dI'%(len(b)//4),b)])

# ---- colors: 15 bit, red on top. 0 would be a hole
def c15(c): r,g,b=[max(0,min(255,int(v))) for v in c]; return (r>>3<<10|g>>3<<5|b>>3) or 1
def from_ps1(v): return ((v&31)*255//31,(v>>5&31)*255//31,(v>>10&31)*255//31)
colors={}
def color(c): # the address of a word with this color in both halves
    v=c15(c)
    if v not in colors: colors[v]=len(colors)
    return f"colors+{colors[v]*4}"
plutmap={}; plutdata=[]
def plut(entries):
    k=tuple(entries)+(0,)*(32-len(entries))
    if k not in plutmap: plutmap[k]=len(plutdata); plutdata.append(k)
    return f"pluts+{plutmap[k]*64}"
texmap={}; texdata=bytearray()
def texture(px): # px: h by w numbers 0..31; the address. A line is at least two words
    h,w=px.shape; line=max(8,(w+3)//4*4); b=np.zeros((h,line),np.uint8); b[:,:w]=px; k=(w,h,b.tobytes())
    if k not in texmap: texmap[k]=len(texdata); texdata.extend(k[2])
    return f"texels+{texmap[k]}"
def pre(w,h): line=max(8,(w+3)//4*4); return (h-1)<<6|5, (line//4-2)<<16|0x1000|(w-1)
def lg(n): return n.bit_length()-1
FLAT_FLAGS=0x3F660020; TEX_FLAGS=0x3FE60000; OPAQUE=0x1F001F00

def cell_at(n): return B[n//2%2*128:n//2%2*128+128,n%2*128+n//4*256:n%2*128+n//4*256+128]
def cell_rgb(n): P=np.array([from_ps1(v) if v else (0,0,0) for v in PAL[n]],float); return P
FUR_CELL=2
def fur_variants():
    a=cell_at(FUR_CELL); P=cell_rgb(FUR_CELL); out=[]
    for k in range(4):
        x,y=[(0,0),(64,32),(32,80),(96,64)][k]; rgb=P[a[y:y+32,x:x+32]].reshape(8,4,8,4,3).mean((1,3)); out.append(nearest(rgb,P,a))
    return out
def nearest(rgb,P,cell): # palette numbers of a picture
    used=np.unique(cell); d=((rgb[...,None,:]-P[used][None,None])**2).sum(-1); return used[d.argmin(-1)].astype(np.uint8)
FURS_=None
def baked(cell,uv,w,h): # the cell's picture over the four corners of a face, as w by h points
    a=cell_at(cell); P=cell_rgb(cell); n=4; s=(np.arange(w*n)+.5)/(w*n); t=(np.arange(h*n)+.5)/(h*n); s,t=np.meshgrid(s,t); u=np.array(uv,float)
    top=u[0][None,None]+(u[1]-u[0])[None,None]*s[...,None]; bot=u[3][None,None]+(u[2]-u[3])[None,None]*s[...,None]; q=top+(bot-top)*t[...,None]
    x=np.clip((q[...,0]*127).astype(int),0,127); y=np.clip((q[...,1]*127).astype(int),0,127); idx=a[y,x]; hole=(np.array(PAL[cell])[idx]==0)
    rgb=P[idx]*(~hole)[...,None]; cnt=(~hole).reshape(h,n,w,n).sum((1,3)); rgb=rgb.reshape(h,n,w,n,3).sum((1,3))/np.maximum(cnt,1)[...,None]
    used=[i for i in range(16) if PAL[cell][i]!=0]; d=((rgb[...,None,:]-P[used][None,None])**2).sum(-1); out=np.array(used)[d.argmin(-1)]
    out[cnt<n*n//2]=0; return out.astype(np.uint8)
def tinted(cell,v): # the palette of a cell in the light v (3 numbers, 128 is as it is)
    return plut([0 if PAL[cell][i]==0 else c15([min(255,cell_rgb(cell)[i][k]*v[k]/128) for k in range(3)]) for i in range(16)])

# ---- the things
defs="typedef struct { s16 nv,nf; const s32* v; const u32* f; } Part; typedef struct { u8 n; s8 sh; u16 reach; const Part* p; } Thing;"
things=[]; EX=[]; TOTAL={'faces':0}
def emit(name,s,scale,out,light=None,haze=0,front=0,cells=None,sh=0,flat=0):
    global FURS_
    if FURS_ is None: FURS_=fur_variants()
    V=[p*scale for p in s.v]; mp={}; pts=[]; idx=[]
    for p in V:
        q=(round(p[0]),round(-p[1]),round(-p[2]))
        if q not in mp: mp[q]=len(pts); pts.append(q)
        idx.append(mp[q])
    N=[np.zeros(3) for _ in pts]; F=[]
    for f in s.f:
        i=[idx[k] for k in f[0]]; u=f[3]; keep=[k for k in range(len(i)) if i[k] not in i[:k]]
        if len(keep)<3: continue
        i=[i[k] for k in keep]; u=[u[k] for k in keep] if u else None; p=[V[f[0][k]] for k in keep]; n=np.cross(p[1]-p[0],p[2]-p[0])+(np.cross(p[2]-p[0],p[3]-p[0]) if len(p)>3 else 0)
        for k in i: N[k]=N[k]+n
        F.append((i,f[1],f[2],u,f[4],n))
    N=[n/(np.linalg.norm(n) or 1) for n in N]; L=np.array(light[2])/np.linalg.norm(light[2])
    def col(k,c,br,fn,k_):
        n=N[k]; n=n if n@fn>.55*np.linalg.norm(fn) else fn/(np.linalg.norm(fn) or 1); l=1. if br==1 else max(0,min(1,.40+.58*(n@L))); o=[]
        for q in range(3): v=c[q]*(light[0][q]+(light[1][q]-light[0][q])*l); v=v+((200,112,88)[q]-v)*haze; o.append(max(0,min(255,v*k_)))
        return o
    furry=name=='titlehead' or name.startswith('chain_near') or name=='comedian'
    parts=[]; todo=F[:]
    while todo:
        use={}; now=[]; rest=[]
        for f in todo:
            new=[k for k in dict.fromkeys(f[0]) if k not in use]
            if len(use)+len(new)<=250:
                for k in new: use[k]=len(use)
                now.append(f)
            else: rest.append(f)
        parts.append((use,now)); todo=rest
    T=[]; nf=0
    for pn,(use,fs) in enumerate(parts):
        W=[]
        for i,c,cell,u,br,n in fs:
            nf+=1
            textured=cell is not None and u is not None and (cell!=FUR_CELL or furry)
            v=np.mean([col(k,c,br,n,1 if cell is None else .6) for k in i],0)
            if cell is not None and not textured: # the picture's mean color takes its place
                v=np.minimum(255,v*cell_rgb(cell)[cell_at(cell)].reshape(-1,3).mean(0)/128)
            ii=[use[k] for k in i]; uu=u
            if len(ii)==3: ii=ii+[ii[2]]; uu=None if u is None else u+[u[2]]
            ix=ii[0]|ii[1]<<8|ii[2]<<16|ii[3]<<24
            if textured:
                q=[int(x)//12*12+6 for x in v] # few different palettes
                if cell==FUR_CELL: w=h=8; t=texture(FURS_[(nf*7)%4])
                else:
                    w=h=32 if cell==9 else 16; t=texture(baked(cell,uu,w,h))
                W+=[ix,lg(w)|lg(h)<<8,TEX_FLAGS,t,tinted(cell,q),OPAQUE,*pre(w,h)]
            else: W+=[ix,0,FLAT_FLAGS,color(v),color(v),OPAQUE,0x16,0x1000]
        ks=list(use); vs=[pts[k] for k in ks]
        words(f"{name}_v{pn}",[x for p in vs for x in p]); words(f"{name}_f{pn}",W); EX.append(f"extern const s32 {name}_v{pn}[]; extern const u32 {name}_f{pn}[];")
        T.append("{%d,%d,%s_v%d,%s_f%d}"%(len(vs),len(W)//8,name,pn,name,pn))
    TOTAL['faces']+=nf
    rad=int(max(np.linalg.norm(p) for p in pts))+1; things.append(f"static const Part {name}_p[]={{"+",".join(T)+f"}}; static const Thing {name}={{{len(T)},{sh},{rad>>sh},{name}_p}};")
    print(name,"points",len(pts),"faces",len(F),"parts",len(T),file=sys.stderr)
import models
models.emit=emit
# the 3DO's processor is slow: everything but the head of the title page has fewer corners
ball_=models.ball
def ball(n,m,*a,**k):
    if 5<=n<12: n,m=max(4,int(n*.75+.3)),max(2,int(m*.75+.3))
    return ball_(n,m,*a,**k)
models.ball=ball
for q in ('near','mid','far','small'): models.HQ[q]['ear']=3
# the seven small cats in the guitar strings are a few dozen points high: coarser balls
dccat_=models.dccat
def dccat(q,*a,**k):
    if q!='small': return dccat_(q,*a,**k)
    less={(6,4):(5,3),(6,3):(5,2),(5,2):(4,2),(4,2):(3,2)}
    keep=models.ball; models.ball=lambda n,m,*b,**c: ball_(*less.get((n,m),(n,m)),*b,**c)
    try: return dccat_(q,*a,**k)
    finally: models.ball=keep
models.dccat=dccat
def coarse(f):
    def g(i):
        keep=models.ball; models.ball=lambda n,m,*b,**c: ball_(max(3,(n*3+2)//4),max(2,(m*3+2)//4),*b,**c)
        try: return f(i)
        finally: models.ball=keep
    return g
models.body,models.bandhead=coarse(models.body),coarse(models.bandhead) # the four of the band are small too
models.everything(None)

# ---- flat pictures: cel pictures that the program places itself
H=[]
def picture(name,px,pal): # px: numbers 0..31, pal: list of (r,g,b) or None for a hole
    h,w=px.shape; t=texture(px); p=plut([0 if c is None else c15(c) for c in pal]); p0,p1=pre(w,h)
    H.append(f"#define {name}_W {w}\n#define {name}_H {h}\nextern const u32 {name}_src[],{name}_pal[];")
    A.append(f".globl {name}_src\n.set {name}_src,{t}\n.globl {name}_pal\n.set {name}_pal,{p}")
def quantized(name,rgb,n=31,hole=None):
    q=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).quantize(n,Image.Quantize.MEDIANCUT,kmeans=2); px=np.asarray(q).astype(int)+1; pal=(q.getpalette()+[0]*96)[:n*3]
    if hole is not None: px=np.where(hole,0,px)
    picture(name,px.astype(np.uint8),[None]+[tuple(pal[k*3:k*3+3]) for k in range(n)])
# the two skies
I,p1,p2=ns['I'],ns['p1'],ns['p2']
for k,P in enumerate((p1,p2)):
    rgb=np.array([from_ps1(v) for v in P])[I[k*128:k*128+128]-k*128]; quantized(f"sky{k}",rgb.astype(float))
    under=rgb[(172,190)[k]*128//240-1].mean(0); H.append(f"#define SKY{k}_UNDER 0x{int(under[2])<<16|int(under[1])<<8|int(under[0]):06X}") # the sky's last row, for what lies under it
# the screens' eye, 16 pictures
for f,im in enumerate(ns['IM']): quantized(f"eye{f}",np.asarray(Image.fromarray(im.astype(np.uint8)).resize((64,32),Image.LANCZOS),float))
# letters: 8 by 10, a dark edge below and to the right
L={m.group(1) or m.group(2):m.group(3) for m in re.finditer(r"(?:'(.)'|\"(.)\"):\"([0-9A-F ]+)\"",open('letters.py').read())}
glyphs=np.zeros((64,10,8),np.uint8)
for c in range(32,96):
    v=[int(x,16) for x in L[chr(c)].split()] if chr(c) in L else [0]*7; g=glyphs[c-32]
    for shade in (1,0):
        for y,r in enumerate(v):
            for x in range(5):
                if r>>(4-x)&1:
                    g[y+1+shade,x+1+shade]=1 if shade else 2
                    if not shade: g[y+1,x+2]=2
for c in range(64): t=texture(glyphs[c]); A.append(f".globl glyph{c}\n.set glyph{c},{t}")
H.append("extern const u32 "+",".join(f"glyph{c}[]" for c in range(64))+";\nstatic const u32* const GLYPH[64]={"+",".join(f"glyph{c}" for c in range(64))+"};")
# the name
lgp=logo.picture(); P=logo.PAL(lambda c:tuple(int(min(1,v)*255) for v in c))
rows=np.where(lgp.any(1))[0]; lgp=lgp[:rows[-1]+1]; picture("logo",lgp.astype(np.uint8),[None]+P[1:])
# cells of the PlayStation that stand in the world by themselves
def cellpic(name,n,w,h): picture(name,baked(n,[(0,0),(1,0),(1,1),(0,1)],w,h),[None if v==0 else from_ps1(v) for v in PAL[n]])
cellpic("tape",15,32,16); cellpic("check",12,64,32); cellpic("truss",13,32,32)
# soft round things, added to what is there: a glow, a cloud, a flame
Y,X=np.mgrid[0:16,0:16]; d=np.hypot(X-7.5,Y-7.5)/7.5
def soft(name,v,tint): px=np.clip(v*15.99,0,15).astype(np.uint8); picture(name,px,[None]+[tuple(min(255,int(tint[k]*i/15)) for k in range(3)) for i in range(1,16)])
TINT={'white':(255,255,255),'blue':(110,170,255),'warm':(255,190,120),'rose':(255,130,120),'violet':(190,110,230),'green':(120,255,190),'amber':(255,160,60),'cyan':(80,220,255)}
glowv=np.clip(1-d,0,1)**1.6
for n,t in TINT.items(): soft("glow_"+n,glowv,t)
r=np.random.RandomState(9); nz=np.array(Image.fromarray((r.rand(5,9)*255).astype(np.uint8)).resize((32,16),Image.BICUBIC),float)/255
YY,XX=np.mgrid[0:16,0:32]; dd=np.hypot((XX-15.5)/15.5,(YY-7.5)/7.5); soft("cloud",np.clip(1-dd,0,1)*np.clip((nz-.2)*1.7,0,1),(255,255,255))
# shadow: a round hole in the light
px=(d<1).astype(np.uint8); picture("shade",px,[None,(8,4,12)])
# a flame, opaque, from the red tip to the yellow foot
yy,xx=np.mgrid[0:32,0:16].astype(float); yy=yy*23/31; w=2+5.5*np.clip(yy/18,0,1)**1.1; q=np.hypot((xx-7.5)/w,np.maximum(0,yy-18)/6); f1=np.where(q<1,1+np.clip((yy/23*14+(1-q)*3),0,14).astype(int),0)
fpal=[None]+[(255,min(255,i*19),max(0,i-10)*30) for i in range(1,16)]; picture("flame0",f1.astype(np.uint8),fpal)
w2=2+5.5*np.clip(yy/18,0,1)**.8; q=np.hypot((xx-7.5-np.sin(yy/4)*1.6*(1-yy/24))/w2,np.maximum(0,yy-18)/6); picture("flame1",np.where(q<1,1+np.clip((yy/23*14+(1-q)*3),0,14).astype(int),0).astype(np.uint8),fpal)
beam=np.array([1,4,9,15,15,9,4,1]); picture("beam_white",np.tile(beam,(2,1)).astype(np.uint8),[None]+[(i*17,i*17,i*17) for i in range(1,16)])
# the surfaces that tint: leather, boards, bricks, a loudspeaker, a light string
def pattern(name,n,x0,y0,size,w,h):
    a=cell_at(n)[y0:y0+size*h//w,x0:x0+size]; P=cell_rgb(n); rgb=np.array(Image.fromarray(P[a].astype(np.uint8)).resize((w,h),Image.BOX),float); px=nearest(rgb,P,cell_at(n)); t=texture(px); A.append(f".globl {name}_src\n.set {name}_src,{t}"); H.append(f"extern const u32 {name}_src[];\n#define {name}_W {w}\n#define {name}_H {h}")
    H.append(f"static const u8 {name}_RGB[16][3]={{"+",".join("{%d,%d,%d}"%tuple(int(v) for v in P[i]) for i in range(16))+"};")
pattern("leather",0,0,0,32,8,8); pattern("boards",6,0,0,64,16,16); pattern("brick",4,0,0,64,32,32); pattern("speaker",3,0,0,128,16,16)
# a cat's head from behind: 12 corners, six faces, as the other consoles draw it; one picture for all, seven furs
from PIL import ImageDraw
back=[(0,-18,-138),(-168,20,0),(168,20,0),(-110,112,0),(110,112,0),(-108,-104,0),(0,-144,-20),(108,-104,0),(-140,-212,10),(140,-212,10),(-46,-134,0),(46,-134,0)]
g=[(5,6,1,0),(6,7,0,2),(1,0,3,4),(0,2,4,4),(8,10,5,5),(9,7,11,11)]; Lm=[44,38,17,13,54,46]
im=Image.new('L',(64,128)); dr=ImageDraw.Draw(im); xy=lambda p:((back[p][0]+170)*64/340,(back[p][1]+213)*128/326)
for k in (5,4,3,2,1,0):
    q=g[k]; dr.polygon([xy(q[0]),xy(q[1]),xy(q[3]),xy(q[2])],fill=k+1)
hp=np.array(im.resize((16,32),Image.NEAREST)); 
if True:
    r=np.random.RandomState(3); dark=(r.rand(32,16)<.3)&(hp>0); hp=np.where(dark,hp+6,hp)
t=texture(hp.astype(np.uint8)); A.append(f".globl head_src\n.set head_src,{t}"); H.append("extern const u32 head_src[];\n#define head_W 16\n#define head_H 32")
for k,rows in ((1,1),(2,3)): # eyes half and wide open, on the back of the head: 13 the white, 14 green, 15 black
    e=hp.copy(); top=15-rows//2
    for x0 in (3,9):
        for y in range(rows):
            for x in range(4):
                if rows>2 and (y in (0,rows-1)) and x in (0,3): continue
                e[top+y,x0+x]=15 if x==2 and y==rows//2 else 14 if x==1 and y==rows//2 else 13
    t=texture(e.astype(np.uint8)); A.append(f".globl head{k}_src\n.set head{k}_src,{t}"); H.append(f"extern const u32 head{k}_src[];")
FURC=[0x4D9BE1,0xB4A1A8,0xF7FFFF,0x6D5C70,0x6BA8FD,0x9CBBCC,0xA08699]; HEADPALS=[]
CROWD=((66,51,87),(255,242,209))
for c in FURC:
    pal=[0]
    for tex_ in (1.0,.84):
        for k in range(6):
            lo,hi=(33,18,43),(158,107,102); l=Lm[k]; pal.append(c15([(c>>(8*j)&255)*(lo[j]+(hi[j]-lo[j])*l/63)/256*tex_ for j in range(3)]))
    pal+=[c15((196,180,168)),c15((60,170,110)),c15((8,4,10))]
    HEADPALS.append(plut(pal))
H.append("extern const u32 "+",".join(f"headpal{k}[]" for k in range(7))+"; static const u32* const headpal[7]={"+",".join(f"headpal{k}" for k in range(7))+"};")
for k,p in enumerate(HEADPALS): A.append(f".globl headpal{k}\n.set headpal{k},{p}")

# ---- the sound: the Dreamcast's cut with the quiet farts, one channel, 22050 a second.
# The disc carries it in 4 bits a sample (IMA ADPCM); the game unpacks it at the start into 8 bits whose steps are fine where it is soft, which the sound chip's program can undo
w=wave.open('music.wav'); assert w.getframerate()==44100; a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).astype(float).mean(1)
a=np.convolve(a,[-.03,0,.28,.5,.28,0,-.03],'same')[::2]; GAIN=float(open('gain.txt').read()); a=np.clip(a*10**(GAIN/20),-32767,32767).astype(int)
SECONDS=46.5; a=a[:int(22050*SECONDS)//4*4]
STEP=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
IND=[-1,-1,-1,-1,2,4,6,8]
pred=0; ix=0; codes=[]
for s in a.tolist():
    st=STEP[ix]; d=s-pred; c=0
    if d<0: c=8; d=-d
    q=min(7,(d<<2)//st); c|=q; diff=(st>>3)+(st if q&4 else 0)+(st>>1 if q&2 else 0)+(st>>2 if q&1 else 0)
    pred=max(-32768,min(32767,pred-diff if c&8 else pred+diff)); ix=max(0,min(88,ix+IND[q])); codes.append(c)
adp=bytes(codes[i]<<4|codes[i+1] for i in range(0,len(codes),2)); adp+=bytes(-len(adp)%4); open('music.bin','wb').write(adp)
H.append(f"#define SAMPLES {len(codes)}\n#define ADPCM_BYTES {len(adp)}")
# what the sound chip gives for every one of the 256 numbers (its own sums, see below), and for every sample the number that comes closest
KA,KB=8192,24568
def mul(x,y): return ((x*y*2)&~0xFFF)>>16
def out(code): s=(code-256 if code>127 else code)<<8; u=mul(mul(s,s),KB)+KA; return mul(s,u)
dec=np.array([out(c) for c in range(256)]); order=np.argsort(dec); sv=dec[order]
grid=(np.arange(1024)-512)*64+32; j=np.clip(np.searchsorted(sv,grid),1,255); j-=(np.abs(grid-sv[j-1])<=np.abs(grid-sv[j])); enc=order[j]
tab=[] # for the unpacker: for every step size and code, the change of the sample and the next step size
for i in range(89):
    for c in range(16):
        st=STEP[i]; d=(st>>3)+(st if c&4 else 0)+(st>>1 if c&2 else 0)+(st>>2 if c&1 else 0); d=min(d,32767)
        tab.append(((-d if c&8 else d)&0xFFFF)<<16|max(0,min(88,i+IND[c&7]))*64)
bytes_("unpack_tab",struct.pack('>%dI'%len(tab),*tab)+bytes(int(v) for v in np.r_[enc[512:],enc[:512]])) # squeeze: by the sample's upper ten bits
H.append("extern const u32 unpack_tab[];")
# ---- the program of the sound chip: every 44100th of a second; each 8 bit sample twice
def at(a_,wb=0): return 0x8000|a_|(0x800 if wb else 0)
def num(v): return 0xC000|(v&0x1FFF) if -4096<=v<4096 else 0xE000|((v>>3)&0x1FFF)
def alu(n,op,ma,mb,m2=0,bs=0): return (n&3)<<13|m2<<12|ma<<10|mb<<8|op<<4|bs
def move(to,frm): return [0x9800|to,frm]
C,HW,S,B_,T,U,O=range(0x100,0x107)
P=[alu(2,2,1,2),at(C,1),num(0x4000)]; j1=len(P); P+=[0]
P+=move(HW,at(0xF0))+move(S,at(HW))+[alu(2,10,1,2),at(S,1),num(-256)]+move(B_,at(HW))+[alu(1,8,1,0,0,6),at(B_,1)]
P[j1]=0xD400|len(P); P+=[alu(2,2,1,2),at(C),num(-32768)]; j2=len(P); P+=[0]+move(S,at(B_)); P[j2]=0xD400|len(P)
P+=[alu(3,8,3,1,1),at(S),at(S),at(T,1)]+[alu(3,8,3,1,1),at(T),num(KB),at(U,1)]+[alu(2,2,1,2),at(U,1),num(KA)]+[alu(3,8,3,1,1),at(S),at(U),at(O,1)]
P+=move(0x3FE,at(O))+move(0x3FF,at(O))+[0x8380]
H.append("static const u16 DSP[]={"+",".join(map(str,P))+"};")

# ---- write
words("colors",[v<<16|v for v in sorted(colors,key=colors.get)])
bytes_("pluts",b"".join(struct.pack('>32H',*p) for p in plutdata))
bytes_("texels",texdata)
open('data.s','w').write(".section .rodata\n"+"\n".join(A)+"\n")
open('data.h','w').write("/* made by gen.py */\n"+defs+"\nextern const u32 colors[];\n"+"\n".join(TABLES+H+EX+things)+"\n")
print("faces",TOTAL['faces'],"colors",len(colors),"palettes",len(plutdata),"texture bytes",len(texdata),"music",len(adp),file=sys.stderr)
