"""make_neocd.py : the part of make.py for the Neo Geo CD. Its sprite memory (4 MB) is too small for a film of whole pictures (tiles), and the disc too slow to stream one.
So, as on the CPS-1 arcade board: the Dreamcast program itself draws the backdrops, grounds and every figure apart (neocd_cut/), and console_neocd.c puts them together again:
layers that change every few steps and figures as columns of sprites. Same renderer, camera, places and timing as the Dreamcast; the camera's numbers come with the cut."""
import os,sys,re,json,math,shutil,subprocess,tempfile,hashlib,wave,numpy as np
from PIL import Image
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,H)
import make as M
E=H+'/engine'
PW,PH=512,224      # one cut picture; the screen (320 points) is its columns 96 to 415, emulators show columns 104 to 407
LEFT=96
FARTHEST=27        # loudspeakers up to this many units away are sprites, the rest are painted into the ground
SPRITES=32768      # places for 16x16 tiles in the 4 MB of sprite memory
BASE=0x120000      # where the program finds its tables (make_neogeo.py puts them in the cartridge)

def say(*a): print(*a,flush=True)

# ---------------------------------------------------------------- the Dreamcast's own drawing
def dreamcast():
    for d in (os.environ.get('DC',''),H+'/../consoles/dreamcast/source',H+'/repo/consoles/dreamcast/source'):
        if d and os.path.isfile(d+'/scenes.h'): return os.path.abspath(d)
    sys.exit('the Dreamcast source is missing: DC=folder of consoles/dreamcast/source')

DEFS=[]   # another console's screen for the cutter (see SX in neocd_cut/host.c)
def cut(P):
    """every picture the console needs, drawn by the Dreamcast program. P: a new picture every so many steps, for each figure and layer"""
    D=dreamcast(); C=E+'/neocd_cut'
    def lists():
        L=[[],[],[],[]]
        L[0]=[f'h{i} {1<<(20+i):x} 2 {P["cats"]} {i} 599 -1 -1' for i in range(6)]+[f'screen 4000400 0 {P["screen"]} 3 599 -1 -1','far 18 2 1000 300 599 -1 -1','sky 2 0 1000 40 599 -1 -1']+[f'land{p} 20000 0 1000 40 599 {p*4/30} -1' for p in range(30)]
        L[1]=[f't{i} {1<<(20+i):x} 2 {P["cars"]} {i%3} 599 -1 -1' for i in range(6)]+[f'screen 4000400 0 {P["screen"]} 5 599 -1 -1',f'gate 10 0 {P["screen"]} 11 599 -1 -1','sky 2 0 1000 40 599 -1 -1']+[f'ground{p} 20004 0 1000 40 599 {300+p*.5} -1' for p in range(15)]
        L[2]=[f'room 2002 0 {P["room"]} 0 599 -1 -1',f'com 2004 80000000 {P["mike"]} 1 599 -1 -1','laugh 2008 80000000 5 180 599 -1 -1',f'cats 810 0 {P["crowd"]} 2 599 -1 -1']
        L[3]=[f'pit 80 0 {P["pit"]} 1 599 -1 -1','back 6c4e 0 50 0 599 -1 -1',f'fire 1000 464e {P["fire"]} 100 {100+23*4} -1 -1']+[f'k{i} {(1<<(20+i))|0x4000:x} 80000000 {P["kittens"]} {i%6} 599 -1 -1' for i in range(7)]+[f'p{i} {(1<<(27+i))|0x4000:x} 80000000 {P["players"]} {i} 599 -1 -1' for i in range(4)]
        return ['\n'.join(x)+'\n' for x in L]
    L=lists(); key=hashlib.md5(b''.join(open(f'{D}/{n}','rb').read() for n in ('base.h','shapes.h','scenes.h','art.h','models.h','load.h','benchmark.c'))+b''.join(open(f'{C}/{n}','rb').read() for n in ('host.c','marks.py','prep.sh'))+''.join(L).encode()+' '.join(DEFS).encode()).hexdigest()[:12]
    O=os.path.join(os.environ.get('PURMARK_CACHE',os.path.join(tempfile.gettempdir(),'purmark-cache')),'neocd-'+key)
    if os.path.exists(O+'/done'): return O
    say('the Dreamcast program draws every picture (some minutes) ...'); shutil.rmtree(O,ignore_errors=True); W=tempfile.mkdtemp()
    for n in ('host.c','marks.py','prep.sh'): shutil.copy(C+'/'+n,W)
    subprocess.run(['bash','prep.sh',D],cwd=W,check=True); subprocess.run([sys.executable,'-I','marks.py',D],cwd=W,check=True); subprocess.run(['gcc','-O3','-w','-fno-strict-aliasing',*DEFS,'host.c','-o','cutter','-lm'],cwd=W,check=True)
    for p in range(4): os.makedirs(f'{O}/{p}',exist_ok=True); open(f'{O}/{p}/list','w').write(L[p])
    procs=[subprocess.Popen([W+'/cutter',str(p),f'{O}/{p}',f'{O}/{p}/list']) for p in range(4)]; assert all(x.wait()==0 for x in procs),'the cutter stopped'
    for k in ('4','5','-1'): subprocess.run([W+'/cutter',k,O,'x'],check=True)
    open(O+'/done','w'); shutil.rmtree(W); return O

# ---------------------------------------------------------------- colours, tiles, palettes
def neoc(c):
    r,g,b=((int(round(float(v)))*31+127)//255 for v in c); return (r&1)<<14|(g&1)<<13|(b&1)<<12|(r>>1)<<8|(g>>1)<<4|b>>1
def asboard(p): return np.round(np.round(np.asarray(p,np.float32)*31/255)*255/31).astype(np.float32)
W3=np.array([1.,1.35,.8],np.float32)
def near(px,pal):
    """nearest colour of pal for every point: numbers 0..14 and errors"""
    a=px*W3**.5; p=np.asarray(pal,np.float32)*W3**.5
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

class Tiles:
    """the sprite memory: 16x16 tiles of numbers 0..15, 0 is see-through. The chip can mirror a tile, so a mirrored one is stored once"""
    def __init__(s): s.list=[np.zeros((16,16),np.uint8)]; s.known={s.list[0].tobytes():(0,0)}; s.where={}
    def put(s,a,what=''):
        k=a.tobytes(); r=s.known.get(k)
        if r: return r
        n=len(s.list); s.list.append(a.copy()); s.where[what]=s.where.get(what,0)+1
        for f,v in ((0,a),(1,a[:,::-1]),(2,a[::-1]),(3,a[::-1,::-1])): s.known.setdefault(v.tobytes(),(n,f))
        return n,0
    def data(s):
        """the file as the CD has it: 128 bytes a tile, right half first"""
        a=np.stack(s.list); n=len(a); o=np.zeros((n,128),np.uint8); weight=(1<<np.arange(8)).astype(np.uint16)
        for half,at in ((0,64),(8,0)):
            r=a[:,:,half:half+8].astype(np.uint16)
            for plane,k in ((0,1),(1,0),(2,3),(3,2)): o[:,at+k:at+64:4]=(((r>>plane)&1)*weight).sum(2)
        return o.tobytes()
T=Tiles()

class Data:
    """the program's tables: one block of big-endian numbers"""
    def __init__(s): s.b=bytearray(); s.H=[]
    def add(s,n,b):
        while len(s.b)&3: s.b.append(0)
        s.H.append(f'#define {n} (assets+{len(s.b)})'); s.b.extend(b)
    def words(s,n,v): s.add(n,(np.asarray(v,np.int64).reshape(-1)&0xFFFF).astype('>u2').tobytes())
    def longs(s,n,v): s.add(n,(np.asarray(v,np.int64).reshape(-1)&0xFFFFFFFF).astype('>u4').tobytes())
    def define(s,n,v): s.H.append(f'#define {n} {v}')
    fix=[]
    def strips(s,n,v):
        """columns of sprites as the chip wants them: x, y and height as its two words, then where the tiles of the column are (filled in at the end)"""
        s.words(n,[w for x,y,h,c in v for w in ((x&511)<<7,((496-y)&511)<<7|h,0,0)]); start=len(s.b)-8*len(v)
        s.fix+=[(start+8*i+4,q[3]) for i,q in enumerate(v)]
    def finish(s,pool):
        s.words('POOL',pool); at=len(s.b)-2*len(pool)
        for where,col in s.fix: s.b[where:where+4]=(BASE+at+col*4).to_bytes(4,'big')
D=Data()
POOL=[]; poolat={}   # tile columns of strips: (tile, attribute) pairs, each column stored once
def column(pairs):
    k=tuple(pairs); at=poolat.get(k)
    if at is None: at=poolat[k]=len(POOL)//2; POOL.extend(x for p in pairs for x in p)
    return at

class Scene:
    """256 lists of 16 colours, given out from number 16 (0 to 15 are for the letters)"""
    def __init__(s): s.pal=np.zeros((256,16),np.uint16); s.next=16
    def add(s,cols):
        n=s.next; s.next+=1; assert n<255,'more than 255 lists of colours'; s.pal[n,1:1+len(cols)]=[neoc(c) for c in cols]; return n
def attr(pal,flip): return pal<<8|flip
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)/16-.47
def dither(h,w,k): return (np.tile(BAYER,(h//4+1,w//4+1))[:h,:w]*k)[...,None]
def frames(p): return np.memmap(f'{CUT}/{p}.rgba','u1','r').reshape(-1,PH,PW,4)

def strips(cells,x0,y0,out):
    """cells: rows x cols of (tile, attribute) or None. Columns of sprites, at most 32 tiles high; a gap of two or more empty tiles ends a column"""
    rows,cols=len(cells),len(cells[0])
    for c in range(cols):
        r=0
        while r<rows:
            if cells[r][c] is None: r+=1; continue
            end=r+1
            while end<rows and end-r<32 and (cells[end][c] is not None or (end+1<rows and cells[end+1][c] is not None and end+1-r<32)): end+=1
            pairs=[cells[k][c] or (0,0) for k in range(r,end)]; out.append((x0+c*16,y0+r*16,end-r,column(pairs))); r=end

# ---------------------------------------------------------------- layers: whole pictures that change every few steps
def plate(S,name,pics,npal,cols=(72,440),dith=7.,same=40.,thr=127,what=None):
    """pics: h x w x 4, point (0,0) of each is at the cut pictures' column 0 and screen line -16 (256 lines) . cols: the columns that can ever be seen.
    Stored column after column of the sprites: for each picture, each column, each row (tile, attribute)"""
    what=what or name; c0,c1=cols[0]//16,-(-cols[1]//16); rows=pics[0].shape[0]//16; nc=c1-c0
    def tiles(f): return f[:rows*16,c0*16:c1*16].reshape(rows,16,nc,16,4).transpose(2,0,1,3,4).reshape(nc*rows,256,4)
    sample=[tiles(f) for f in pics[::max(1,len(pics)//12)]]; t=np.concatenate(sample); on=t[...,3]>thr; t=t[on.any(1)]
    r=np.random.RandomState(1); t=t[r.permutation(len(t))[:1500]]; on=t[...,3]>thr; x=t[...,:3].astype(np.float32); k=np.maximum(on.sum(1),1)[:,None]
    m=(x*on[...,None]).sum(1)/k; sd=np.sqrt((((x-m[:,None])**2)*on[...,None]).sum(1)/k); feat=np.concatenate([m,sd*.7],1); C=feat[r.choice(len(feat),npal,False)]
    for _ in range(15):
        a=((feat[:,None]-C[None])**2).sum(2).argmin(1); C=np.stack([feat[a==i].mean(0) if (a==i).any() else feat[r.randint(len(feat))] for i in range(npal)])
    flat=x.reshape(-1,3)
    for _ in range(3):
        P=[fit(x[a==i][on[a==i]]) for i in range(npal)]
        Er=np.stack([(near(flat,p)[1].reshape(len(x),-1)*on).sum(1) for p in P],1); a=Er.argmin(1)
    nums=[S.add(p) for p in P]; Dt=dither(16,16,dith).reshape(256,1)
    prev=[None]*(nc*rows); out=[]; before=len(T.list); lo,hi=rows,0; full=np.ones((rows,nc),bool)
    for f in pics:
        t=tiles(f); on=t[...,3]>thr; x=t[...,:3].astype(np.float32); m=np.zeros((nc*rows,2),np.int64); todo=[]
        for j in np.where(on.any(1))[0]:
            pv=prev[j]
            if pv is not None and np.array_equal(pv[2],on[j]) and ((x[j]-pv[1])**2)[on[j]].mean()<same: m[j]=pv[0]
            else: todo.append(j)
        if todo:
            X=np.clip(x[todo]+Dt,0,255).reshape(-1,3); N=[near(X,p) for p in P]; Er=np.stack([(e.reshape(len(todo),-1)*on[todo]).sum(1) for _,e in N],1); A=Er.argmin(1)
            for n,j in enumerate(todo):
                v=np.where(on[j],N[A[n]][0][n*256:(n+1)*256]+1,0).reshape(16,16).astype(np.uint8); code,fl=T.put(v,what)
                m[j]=(code,attr(nums[A[n]],fl)); prev[j]=(m[j].copy(),x[j],on[j])
        for j in np.where(~on.any(1))[0]: prev[j]=None
        g=on.any(1).reshape(nc,rows); ys=np.where(g.any(0))[0]
        if len(ys): lo,hi=min(lo,int(ys.min())),max(hi,int(ys.max())+1)
        full&=on.all(1).reshape(nc,rows).T
        out.append(m.reshape(nc,rows,2))
    say(f'  {name}: {len(pics)} pictures, {len(T.list)-before} tiles')
    return dict(name=name,maps=out,cols=nc,x0=c0*16,rows=(lo,hi),full=full,n=len(pics))
def put_plate(p,lo=None,hi=None):
    """writes the rows lo to hi of every picture; the program's picture of the layer"""
    lo=p['rows'][0] if lo is None else lo; hi=p['rows'][1] if hi is None else hi; n=p['name']
    D.words(n,np.concatenate([m[:,lo:hi].reshape(-1) for m in p['maps']]))
    D.define(n+'_n',p['n']); D.define(n+'_cols',p['cols']); D.define(n+'_rows',hi-lo); D.define(n+'_x',p['x0']-LEFT); D.define(n+'_y',lo*16-16)
def layer_pic(f224,edge=False):
    """a picture of 224 lines into one of 256: 16 lines above and below for the layer's moves"""
    pic=np.zeros((256,PW,4),np.uint8); pic[16:240]=f224; pic[:16]=f224[0]; pic[240:]=f224[-1]; return pic
def mirror(f):
    f=np.array(f); l,h=LEFT+8,LEFT+312; f[:,:l]=f[:,l:2*l][:,::-1]; f[:,h:]=f[:,2*h-PW:h][:,::-1]; f[...,3]=255; return f

# ---------------------------------------------------------------- figures: things in front, one picture every few steps
class Again:
    def __init__(s,same): s.same=same; s.last=None
    def get(s,f,thr=110):
        on=f[...,3]>thr
        if not on.any(): return [],None
        ys,xs=np.where(on); b=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
        c=np.where(on[...,None],f[...,:3],0)[b[1]:b[3],b[0]:b[2]].astype(np.float32)
        if s.last is not None:
            o,ob,l=s.last
            if o.shape==c.shape and ((o-c)**2).mean()<s.same: return [(x+b[0]-ob[0],y+b[1]-ob[1],h,a) for x,y,h,a in l],None
        return None,(c,b)
    def put(s,k,l): s.last=(k[0],k[1],l)
def cut_thing(f,P,nums,what,thr=110):
    """f: h x w x 4 -> strips (x, y, tiles high, column) in points of f. Every tile gets the list of colours that suits it"""
    on=f[...,3]>thr
    if not on.any(): return []
    ys,xs=np.where(on); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    # the grid of tiles that needs the fewest of them: shifted by up to 15 points
    best=None
    for sx in range(0,16,3):
        cols=(x1-x0+sx+15)//16; m=np.zeros(cols*16,bool); m[sx:sx+x1-x0]=on[y0:y1,x0:x1].any(0); n=int(m.reshape(cols,16).any(1).sum())
        if best is None or n<best[0]: best=(n,sx,cols)
    _,sx,tw=best
    h=(y1-y0+15)//16*16; c=np.zeros((h,tw*16,4),np.uint8); c[:y1-y0,sx:sx+x1-x0]=f[y0:y1,x0:x1]; con=c[...,3]>thr
    th=h//16; t=c.reshape(th,16,tw,16,4).transpose(0,2,1,3,4).reshape(th*tw,256,4); ton=t[...,3]>thr; px=t[...,:3].astype(np.float32).reshape(-1,3)
    N=[near(px,p) for p in P]; Er=np.stack([(e.reshape(th*tw,256)*ton).sum(1) for _,e in N],1); lab=Er.argmin(1)
    cells=[[None]*tw for _ in range(th)]
    for j in np.where(ton.sum(1)>0)[0]:
        k=lab[j]; v=np.where(ton[j],N[k][0][j*256:(j+1)*256]+1,0).reshape(16,16).astype(np.uint8); code,fl=T.put(v,what); cells[j//tw][j%tw]=(code,attr(nums[k],fl))
    out=[]; strips(cells,int(x0)-sx,int(y0),out); return out
def figpals(a,n):
    """n lists of 15 colours for all pictures of one figure, fitted tile by tile"""
    Ts=[]
    for f in a[::max(1,len(a)//24)]:
        on=f[...,3]>110
        if not on.any(): continue
        ys,xs=np.where(on); y0,x0=ys.min(),xs.min(); h=(ys.max()+1-y0+15)//16*16; w=(xs.max()+1-x0+15)//16*16; c=np.zeros((h,w,4),np.uint8); q=f[y0:y0+h,x0:x0+w]; c[:q.shape[0],:q.shape[1]]=q
        t=c.reshape(h//16,16,w//16,16,4).transpose(0,2,1,3,4).reshape(-1,256,4); Ts.append(t[(t[...,3]>110).sum(1)>8])
    if not Ts: return [np.zeros((15,3),np.float32)]*n
    t=np.concatenate(Ts); r=np.random.RandomState(2); t=t[r.permutation(len(t))[:1200]]; on=t[...,3]>110; x=t[...,:3].astype(np.float32)
    if n==1 or len(t)<n: return [fit(x[on])]*n
    k=on.sum(1)[:,None]; m=(x*on[...,None]).sum(1)/k; sd=np.sqrt((((x-m[:,None])**2)*on[...,None]).sum(1)/k); feat=np.concatenate([m,sd*.7],1); best=None
    for trial in range(3):
        C=feat[r.choice(len(feat),n,False)]
        for _ in range(15):
            a_=((feat[:,None]-C[None])**2).sum(2).argmin(1); C=np.stack([feat[a_==i].mean(0) if (a_==i).any() else feat[r.randint(len(feat))] for i in range(n)])
        flat=x.reshape(-1,3); P=[fit(x[a_==i][on[a_==i]]) if (a_==i).any() else fit(x[on]) for i in range(n)]
        for _ in range(4):
            Er=np.stack([(near(flat,p)[1].reshape(len(x),-1)*on).sum(1) for p in P],1); a_=Er.argmin(1); err=Er.min(1).sum(); P=[fit(x[a_==i][on[a_==i]]) if (a_==i).any() else P[i] for i in range(n)]
        if best is None or err<best[0]: best=(err,P)
    return best[1]
def figures(S,scene,part,Lf,anchors,same):
    """Lf: (name, anchor, first, every, lists of colours, kind). Table per scene: for every figure first, every, count, anchor, first index; for every picture its strips"""
    path=np.fromfile(f'{CUT}/{part}/path.s16','<i2').reshape(600,48,3).astype(np.int64); head=[]; idx=[]; st=[]
    for name,anchor,first,every,npal,kind in Lf:
        a=frames(f'{part}/{name}'); P=figpals(a,npal); nums=[S.add(p) for p in P]
        head+=[first,every,len(a),anchors.index(anchor),len(idx)//2,0]; most=0; again=Again(same.get(kind,70)); before=len(T.list)
        for f in a:
            f=np.array(f); f[:,:LEFT-24,3]=0; f[:,LEFT+344:,3]=0
            l,k=again.get(f)
            if l is None:
                l=cut_thing(f,P,nums,kind)
                if k: again.put(k,l)
            idx+=[len(st),len(l)]; most=max(most,len(l))
            st+=[(x-LEFT,y,h,c) for x,y,h,c in l]
        say(f'  {name}: {len(a)} pictures, up to {most} sprites, {len(T.list)-before} tiles')
    D.words(f'f{scene}_head',head); D.longs(f'f{scene}_idx',idx); D.strips(f'f{scene}_st',st); D.define(f'FIGS{scene}',len(Lf))
    D.words(f'path{scene}',[v for k in range(600) for q in anchors for v in (path[k,q,0],path[k,q,1])]); D.define(f'PATH{scene}',len(anchors))
def cams(scene,part):
    """the Dreamcast's camera for every step: screen x = (a x + b y + c z)/64 + d, over the depth; x, y, z in 64ths of a unit"""
    c=np.fromfile(f'{CUT}/{part}/cam.f32','<f4').reshape(600,3,4).astype(float); o=[]; l=[]
    for v in c:
        o+=[round(v[0][0]*64),round(v[0][1]*64),round(v[0][2]*64),round(v[1][0]*64),round(v[1][1]*64),round(v[1][2]*64),round(v[2][0]*16384),round(v[2][1]*16384),round(v[2][2]*16384)]
        l+=[round(v[0][3]*4096),round(v[1][3]*4096),round(v[2][3]*64*16384)]
    assert max(abs(x) for x in o)<32768,max(o)
    D.words(f'cam{scene}a',o); D.longs(f'cam{scene}b',l)

# ---------------------------------------------------------------- small things
def single(a,pal,what='small'):
    code,fl=T.put(a.astype(np.uint8),what); return column([(code,attr(pal,fl))])
def small_things(S,k):
    """sparks, dust and flying eyes"""
    base=np.array([(255,208,160),(255,144,168),(255,224,192),(255,160,64)][k],float); bg=np.array([(150,55,80),(170,80,100),(90,35,40),(90,40,55)][k],float)
    d=[tuple(base*(1-f)+bg*f) for f in (.05,.2,.35,.5,.62)]
    n=S.add(asboard(d+[(164,136,140) if k==2 else (216,200,212),(224,176,184),(190,130,150),(60,34,40)]))
    dots=[]; gy,gx=np.mgrid[0:16,0:16]-7.5; rr=np.hypot(gx,gy*1.29)
    for rad,cl in ((2.0,0),(1.5,1),(1.15,2),(0.8,3),(2.6,6),(1.9,7)):
        a=np.zeros((16,16),np.uint8); a[rr<rad]=(cl+1 if cl<5 else cl)+1; a[rr<rad*.45]=(max(0,cl-1) if cl<5 else 6)+1
        if cl>=5: a[(np.arange(16)[:,None]+np.arange(16)[None])%2==1]=0
        dots.append(single(a,n))
    D.words(f'DOT{k}',dots)
    if k==2:
        eyes=[]
        for rx,ry,ri,half in ((2.1,1.4,.75,0),(3.1,2.0,1.15,0),(4.2,2.6,1.6,1),(4.6,2.9,1.7,1)):
            a=np.zeros((16,16),np.uint8); e=np.hypot(gx/rx,gy/ry); a[e<1]=6; a[np.hypot(gx,gy)<ri]=9
            if half: a[(np.arange(16)[:,None]+np.arange(16)[None])%2==1]=0
            eyes.append(single(a,n))
        D.words('EYE',eyes)

# ---------------------------------------------------------------- the four scenes
def flight(S,P,same):
    say('FLIGHT')
    figures(S,0,'0',[(f'h{i}',i,i,P['cats'],3,'cats') for i in range(6)]+[('screen',6,3,P['screen'],1,'screen')],list(range(8)),same); cams(0,'0')
    # where they stand: the Dreamcast's own numbers
    def hsh(x,y):
        h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
    Wd=[]
    def hill(x): return 2.6*math.sin((x*.0143+.159)*6.2832)+1.2*math.sin(x*.0334*6.2832)
    for k in range(26):
        for i in range(13):
            x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10
            Wd.append((round(x*64),round(wz*64),round((3+hsh(i+60,k)*2.6)*64),(i*7+k*3)%3,round((.85+hsh(i+7,k)*.5)*256),int(hsh(i+90,k)*256),round(hill(x)*64)))
    # those farther away than FARTHEST are too small and too many for the sprites (96 in a line): they are painted onto the picture of the far heads, and move only with the camera
    cam=np.fromfile(f'{CUT}/0/cam.f32','<f4').reshape(600,3,4).astype(float)
    def seen(s):
        """(near?, x, y, width, kind, depth) of every loudspeaker at step s, as the Dreamcast places them"""
        travel=s*64//15; base=travel//384; c=cam[s]; o=[]
        for j in range(17):
            for x,wz,size,kind,hf,ph,hy in Wd[(base+j)*13:(base+j)*13+13]:
                z=wz-travel
                if -384<x<384 and z<22*64: continue
                if z<-12*64 or z>90*64: continue
                y=hy-19
                if z<14*64 and -896<x<896: y-=(14*64-z)*27>>6
                v=c@np.array([x/64,y/64,z/64,1.])
                if v[2]<3: continue
                sx=int(v[0]//v[2]); sy=int(v[1]//v[2]); wide=int(size*709/(v[2]*256))
                if sx<-24 or sx>344 or sy<50 or sy>290 or wide<5: continue
                o.append((z,j<5,sx,sy,wide,kind,v[2]))
        return o
    Th=np.fromfile(f'{CUT}/things.rgba','u1').reshape(-1,PH,PW,4); imgs=[]
    for k in (0,2,4):
        on=Th[k][...,3]>110; ys,xs=np.where(on); imgs.append(Image.fromarray(np.array(Th[k][ys.min():ys.max()+1,xs.min():xs.max()+1])))
    hz=np.array((200,112,88),np.float32)
    behind=Image.new('RGBA',(PW,PH))
    for z,_,sx,sy,wide,kind,d in sorted(seen(300),key=lambda v:-v[0]):
        if z<=FARTHEST*64: continue
        im=imgs[kind]; hh=max(3,round(wide*im.height/im.width)); q=np.array(im.resize((wide,hh),Image.BOX)).astype(np.float32); q[...,:3]=q[...,:3]*.55+hz*.45; q[...,3]=np.where(q[...,3]>110,255,0)
        behind.alpha_composite(Image.fromarray(q.astype(np.uint8),'RGBA'),(LEFT+sx-wide//2,sy-hh)) if 0<=LEFT+sx-wide//2 and sy-hh>=0 else None
    behind=np.array(behind)
    sky=mirror(frames('0/sky')[0])
    land=[layer_pic(frames(f'0/land{k}')[0]) for k in range(30)]
    lp=plate(S,'land',land,6,cols=(96,416),dith=8,same=same.get('land',30))
    sp=plate(S,'skyF',[layer_pic(sky)],8,cols=(66,446),dith=10)
    # the sky only as far down as the land does not cover it
    g=lp['full'].all(1); hi=lp['rows'][0]
    while hi<lp['rows'][1] and not g[hi:lp['rows'][1]].all(): hi+=1
    put_plate(sp,0,min(16,hi)); put_plate(lp)
    # the far heads: one picture, moved with the camera
    far=frames('0/far'); FP=figpals(far,4); nums=[S.add(p) for p in FP]; q=np.array(far[0]); q=np.where(behind[...,3:4]>0,behind,q); q[:,:LEFT-40,3]=0; q[:,LEFT+360:,3]=0
    l=cut_thing(q,FP,nums,'far'); D.strips('far_st',[(x-LEFT,y,h,c) for x,y,h,c in l]); D.define('FAR_N',len(l))
    # the loudspeakers: three turns, eight widths, three distances
    px=np.concatenate([np.asarray(i)[np.asarray(i)[...,3]>110][:,:3] for i in imgs]).astype(np.float32); AP=fit(px)
    nums=[S.add(asboard(AP*(1-h)+hz*h)) for h in (.02,.22,.45)]
    W_=(7,10,13,16,24,32,40,51); shapes=[]; hw=[]   # a column of sprites is 16 points: sizes up to 16 take one
    for im in imgs:
        for w in W_:
            hh=max(3,round(w*im.height/im.width)); q=np.array(im.resize((w,hh),Image.BOX)); v=np.zeros(((hh+15)//16*16,(w+15)//16*16),np.uint8); i,_=near(q[...,:3].reshape(-1,3).astype(np.float32),AP)
            ox=(v.shape[1]-w)//2; v[v.shape[0]-hh:,ox:ox+w]=np.where(q[...,3]>110,i.reshape(hh,w)+1,0); hw.append((v.shape[1]//2,v.shape[0]))
            for d in range(3):
                cells=[]
                for y in range(v.shape[0]//16):
                    row=[]
                    for x in range(v.shape[1]//16):
                        t=v[y*16:y*16+16,x*16:x*16+16]
                        if t.any(): code,fl=T.put(t,'speakers'); row.append((code,attr(nums[d],fl)))
                        else: row.append(None)
                    cells.append(row)
                out=[]; strips(cells,0,0,out); shapes.append(out)
    # which can be seen, where and how large: worked out here for every second step, so that the program only copies them
    idx=[]; out=[]; most=0
    for st in range(0,600,2):
        near_=[]; far_=[]
        for z,isnear,sx,sy,wide,kind,d in seen(st):
            if z>FARTHEST*64: continue
            q=sum(wide>=t for t in (9,12,15,21,28,36,46)); sh=(kind*8+q)*3+(0 if d<45 else 1 if d<75 else 2); w2,hh=hw[kind*8+q]
            for x,y,h,c in shapes[sh]:
                x+=sx-w2; y+=sy-hh
                if -8<x<312 and y<224 and y+16*h>0: (near_ if isnear else far_).append((x,y,h,c))
        idx+=[len(out),len(near_),len(far_)]; out+=near_+far_; most=max(most,len(near_)+len(far_))
    D.longs('amp_idx',idx); D.strips('amp_st',out); say(f'  loudspeakers: up to {most} columns at once')
def race(S,P,same):
    say('RACE')
    figures(S,1,'1',[(f't{i}',i,i%3,P['cars'],3,'cars') for i in range(6)]+[('screen',6,5,P['screen'],1,'screen'),('gate',7,11,P['screen'],2,'gate')],list(range(8)),same); cams(1,'1')
    sky=mirror(frames('1/sky')[0])
    g=[layer_pic(frames(f'1/ground{k}')[0]) for k in range(15)]
    a=frames('1/ground0')[0][...,3]>127; top=int(np.argmax(a[:,LEFT+110:LEFT+210].any(1))); D.define('ROAD_TOP',top)
    D.words('ROADW',[0 if y<top else min(256,round((y-top+2)*256/(224-top))) for y in range(224)])
    gp=plate(S,'ground',g,10,cols=(56,424),dith=6,same=same.get('ground',30))
    sp=plate(S,'skyR',[layer_pic(sky)],8,cols=(68,444),dith=10)
    hi=gp['rows'][0]; full=gp['full'].all(1)
    while hi<gp['rows'][1] and not full[hi:gp['rows'][1]].all(): hi+=1
    put_plate(sp,0,min(16,hi)); put_plate(gp)
    # where the two nearest cars leave exhaust: five puffs each, x, y, size
    pu=[]; path=np.fromfile(f'{CUT}/1/path.s16','<i2').reshape(600,48,3)
    for s in range(600):
        for i in (0,1):
            x=path[s,i,0]/16; y=path[s,i,1]/16
            for k in range(5):
                q=(s/60*1.7+k*.2+i*.1)%1; pu+=[round(x+math.sin(k*2.3+i)*8*q-8),round(y-4+q*30-8),int(q*3)]
    D.words('PUFFS',pu)
def crowd(S,P,same):
    say('CROWD')
    figures(S,2,'2',[('com',0,1,P['mike'],2,'mike'),('laugh',1,180,5,1,'laugh')],[0,1,11],same); cams(2,'2')
    room=frames('2/room'); l=[layer_pic(mirror(room[max(k,1)])) for k in range(len(room))]
    D.define('ROOM_EVERY',P['room'])
    put_plate(plate(S,'room',l,14,cols=(96,416),dith=8,same=same.get('room',4)))
    cats=frames('2/cats'); l=[layer_pic(cats[k]) for k in range(len(cats))]; D.define('CATS_EVERY',P['crowd'])
    put_plate(plate(S,'cats',l,8,cols=(96,416),dith=0,same=same.get('crowd',40)))
    a=cats[10][...,3]>127; D.define('CATS_TOP',int(np.argmax(a.mean(1)>.05)))
def battle(S,P,same):
    say('BATTLE')
    figures(S,3,'3',[(f'k{i}',i,i%6,P['kittens'],1,'kittens') for i in range(7)]+[(f'p{i}',7+i,i,P['players'],2,'players') for i in range(4)],list(range(45)),same); cams(3,'3')
    back=frames('3/back'); l=[layer_pic(mirror(back[max(k,1)])) for k in range(len(back))]
    bp=plate(S,'stage',l,16,cols=(96,416),dith=8,same=same.get('stage',110))
    pit=frames('3/pit'); D.define('PIT_EVERY',P['pit']); l2=[layer_pic(pit[k]) for k in range(len(pit))]
    pp=plate(S,'pit',l2,6,cols=(96,416),dith=0,same=same.get('pit',40))
    path=np.fromfile(f'{CUT}/3/path.s16','<i2').reshape(600,48,3)
    say("  players' feet at",[int(path[100,7+i,1])//16 for i in range(4)])
    # fire: the Dreamcast's own flames, 24 pictures, laid over the stage behind them because the console cannot let light shine through
    fr=frames('3/fire'); under=l[2][16:240,:,:3].astype(np.float32); fires=[]
    for f in fr:
        a_=f[...,3:4].astype(np.float32)/255; light=f[...,:3]*a_; c=np.clip(under+light,0,255); v=light.max(2)
        mask=(v>70)&((v>150)|(np.indices((224,PW)).sum(0)%2==0)); g=np.concatenate([c,np.where(mask[...,None],255,0)],2).astype(np.uint8)
        g[:,:LEFT]=0; g[:,LEFT+320:]=0; fires.append(layer_pic(g))
        fires[-1][:16,:,3]=0; fires[-1][240:,:,3]=0
    D.define('FIRE_EVERY',P['fire'])
    fp=plate(S,'fire',fires,6,cols=(96,416),dith=8,same=20); idx=[]; st=[]
    for m in fp['maps']:   # as strips, not as a layer: a column without flames then costs no sprite
        cells=[[tuple(int(v) for v in m[c,r]) if m[c,r,0] else None for c in range(fp['cols'])] for r in range(m.shape[1])]; out=[]; strips(cells,fp['x0']-LEFT,-16,out); idx+=[len(st),len(out)]; st+=out
    D.longs('fire_idx',idx); D.strips('fire_st',st); D.define('fire_n',fp['n'])
    # the stage only as far down as the pit does not hide it (the pit moves up to 8 points down with the beat: a row more)
    g=pp['full'].all(1); hi=pp['rows'][0]
    while hi<pp['rows'][1] and not g[hi:pp['rows'][1]].all(): hi+=1
    put_plate(bp,0,min(16,hi+1)); put_plate(pp)
    strings(S,path)
def strings(S,path):
    """the strings, for every fourth step: bows through three points, drawn as the Dreamcast places them, in columns of 16 by 16 tiles"""
    n=S.add(asboard([(188,166,188),(138,112,142),(196,156,92),(146,108,70)])); idx=[]; st=[]; most=0
    pt=lambda q:(float(q[0])/16,float(q[1])/16)
    for s in range(0,600,4):
        cells={}   # (column, row) -> pieces of lines inside this tile
        def segment(a,b,gold):
            (ax,ay),(bx,by)=a,b
            if (ax,ay)==(bx,by): return
            x0,x1=sorted((ax,bx)); y0,y1=sorted((ay,by))
            for cx in range(max(0,int(x0)//16),min(19,int(x1)//16)+1):
                for cy in range(max(0,int(y0)//16),min(13,int(y1)//16)+1):
                    t0,t1=0.,1.
                    for p,q in ((-(bx-ax),ax-cx*16),(bx-ax,cx*16+16-ax),(-(by-ay),ay-cy*16),(by-ay,cy*16+16-ay)):
                        if p==0:
                            if q<0: t0=2
                        elif p<0: t0=max(t0,q/p)
                        else: t1=min(t1,q/p)
                    if t0>=t1: continue
                    e=[(int(round((ax+(bx-ax)*t-cx*16)/2)),int(round((ay+(by-ay)*t-cy*16)/2))) for t in (t0,t1)]
                    if e[0]!=e[1]: cells.setdefault((cx,cy),set()).add((min(e),max(e),int(gold)))
        for i in range(7):
            a,b,c=(path[s,20+i*3+q,:2].astype(float) for q in range(3)); last=pt(a)
            for k in range(1,7):
                m=(6-k)/6; o=k/6; p=pt(a*m*m+b*2*m*o+c*o*o); segment(last,p,i==0); last=p
            if path[s,20+i*3,2]>300 and not i&1:
                e=[path[s,q,:2].astype(float) for q in range(41,45)]; q=i*171/1024; segment(pt(e[0]+(e[2]-e[0])*q),pt(e[1]+(e[3]-e[1])*q),False)
        grid=[[None]*20 for _ in range(14)]
        for (cx,cy),segs in cells.items():
            t=np.zeros((16,16),np.uint8)
            for (x0,y0),(x1,y1),gold in sorted(segs,key=lambda g:-g[2]):
                x0,y0,x1,y1=2*x0,2*y0,2*x1,2*y1; m=max(abs(x1-x0),abs(y1-y0),1)
                for j in range(m+1):
                    x=min(15,int(x0+(x1-x0)*j/m)); y=min(15,int(y0+(y1-y0)*j/m)); t[y,x]=3 if gold else 1
                    if gold:
                        if abs(x1-x0)<abs(y1-y0) and x<15 and j&1: t[y,x+1]=4
                        elif abs(x1-x0)>=abs(y1-y0) and y<15 and j&1: t[y+1,x]=4
            if t.any(): code,fl=T.put(t,'strings'); grid[cy][cx]=(code,attr(n,fl))
        out=[]; strips(grid,0,0,out); idx+=[len(st),len(out)]; st+=out; most=max(most,len(out))
    D.longs('str_idx',idx); D.strips('str_st',st); say(f'  strings: up to {most} sprites')

def pages(S4,S5):
    say('pages')
    for n,(S,name) in enumerate(((S4,'title'),(S5,'result'))):
        a=np.array(np.fromfile(f'{CUT}/page{n+4}.rgba','u1').reshape(PH,PW,4)); a[...,3]=255; a[:,:LEFT+8]=a[:,LEFT+8:LEFT+9]; a[:,LEFT+312:]=a[:,LEFT+311:LEFT+312]
        if n==1: a[14:214,LEFT+22:LEFT+298,:3]=(224,112,140); a[16:212,LEFT+24:LEFT+296,:3]=(26,10,18)
        if n==0: a[:-4]=a[4:].copy() # the title a little higher: the name stays clear of the cat's chin
        put_plate(plate(S,name,[layer_pic(a)],24,cols=(96,416),dith=8,same=0),1,15)

# ---------------------------------------------------------------- letters and the bar: the fix layer, in front of everything
WORDS=((240,228,200),(255,208,64),(224,112,140),(184,168,176),(200,216,72),(255,96,80))
def fix_data():
    F=np.zeros((4096,8,8),np.uint8)
    for i in range(32,96):
        a=M.FONT[i-32]; o=np.zeros((8,8),np.uint8); o[1:,1:][a[:-1,:-1]]=2; o[a]=1; F[i]=o
    for k in range(9): F[128+k][4:7,:]=3; F[128+k][4:7,:k]=4
    out=bytearray()
    for t in F:
        for x in (4,6,0,2):
            out+=(t[:,x]|t[:,x+1]<<4).tobytes()
    return bytes(out)
def fix_palettes(S):
    for i,c in enumerate(WORDS+((0,0,0),(0,0,0))): S.pal[i,1:5]=[neoc(c),neoc((12,4,8)),neoc((58,16,30)),neoc((255,210,64))]

# ---------------------------------------------------------------- the recording, for the sound chip's sample player
PCM_RATE=8e6/432
def adpcm(x):
    """the YM2610's 4 bit numbers (ADPCM-A): 12 bit sound, high half of a byte first"""
    ST=[16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552]; MOVE=(-1,-1,-1,-1,2,5,7,9)
    p=i=0; o=bytearray(len(x))
    for n,v in enumerate(x):
        d=v-p; s=8 if d<0 else 0; st=ST[i]; q=int(abs(d)*4/st); q=7 if q>7 else q
        e=st*(2*q+1)//8
        if not -2048<=p+(-e if s else e)<=2047:   # the chip would wrap round
            while q and not -2048<=p+(-e if s else e)<=2047: q-=1; e=st*(2*q+1)//8
        p+=-e if s else e; i+=MOVE[q]; i=0 if i<0 else 48 if i>48 else i; o[n]=s|q
    if len(o)&1: o.append(8)
    return bytes(o[i]<<4|o[i+1] for i in range(0,len(o),2))
def music(L):
    """five pieces (the title and the four scenes), so that each scene's sound starts with its picture. 68 to 1 lengths as the Dreamcast's seconds"""
    w=os.environ.get('MUSIC') or H+'/show/out/music.wav'; assert os.path.exists(w),'the recording is missing: show/build.sh puts it at show/out/music.wav'
    G=L['sound'].get('gain',[1.]*4); rate=PCM_RATE
    r=subprocess.run(['ffmpeg','-v','error','-i',w,'-t','46','-ac','1','-ar',str(round(rate)),'-af','highpass=f=40','-f','s16le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,'<i2').astype(float)/16
    out=bytearray(); table=[]
    for i,(a,b) in enumerate(((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46))):
        g=G[max(0,i-1)]; y=x[round(a*rate):round(b*rate)]*g
        lim=1800; m=np.abs(y)>lim*.8; y=np.where(m,np.sign(y)*(lim*.8+lim*.2*np.tanh((np.abs(y)-lim*.8)/(lim*.2))),y)   # soft top
        q=adpcm(np.round(y).astype(int).tolist()); q+=b'\x80'*(-len(q)%256)
        start=len(out)//256; out+=q; table.append((start,len(out)//256-1))
    assert len(out)<=0x100000,'the recording does not fit the sample memory'
    return bytes(out),table

# ----------------------------------------------------------------
def check_number(P):
    """what the sparks of neocd_dust.h come to: the same code, run on this computer"""
    t=tempfile.mkdtemp(); open(t+'/a.c','w').write('#include <stdio.h>\n#include <string.h>\ntypedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;\nstatic s16 sn(u16 a);\n#include "neocd_dust.h"\nint main(void){ pushes_fill(); check=0; for (u16 p=0;p<4;p++) { dust_start(p); for (step=0;step<600;step++) dust_step(p); } printf("%08X",check); return 0; }\nstatic s16 sn(u16 a){return 0;}\n')
    subprocess.run(['gcc','-w','-fwrapv','-fsigned-char','-I',E,t+'/a.c','-o',t+'/a'],check=True); r=subprocess.run([t+'/a'],capture_output=True,text=True,check=True).stdout; shutil.rmtree(t); return r

CUT=None
def main(L,limits,O,draft):
    global CUT
    O=os.path.abspath(O); P=L['every_figure']; same=L.get('alike',{})
    CUT=cut(P)
    S=[Scene() for _ in range(6)]
    for k in range(6): fix_palettes(S[k])
    flight(S[0],P,same); race(S[1],P,same); crowd(S[2],P,same); battle(S[3],P,same); pages(S[4],S[5])
    for k in range(4): small_things(S[k],k)
    used={k:v for k,v in sorted(T.where.items(),key=lambda x:-x[1])}
    say('sprite memory:',len(T.list),'of',SPRITES,'tiles;',', '.join(f'{k} {v}' for k,v in used.items()))
    if len(T.list)>SPRITES and not draft: sys.exit(f'TOO BIG: {len(T.list)} tiles for {SPRITES}: raise [every_figure] or [alike]')
    for k in range(6): D.words(f'PAL{k}',S[k].pal.reshape(-1)); say(f'  scene {k}: {S[k].next} lists of colours')
    D.words('SINE',[round(16384*math.sin(i*math.pi/512)) for i in range(1280)])
    D.finish(POOL)
    os.makedirs(O+'/src',exist_ok=True)
    spr=T.data()[:SPRITES*128]; fix=fix_data(); pcm,table=music(L); num=check_number(P)
    open(O+'/src/sprites.bin','wb').write(spr); open(O+'/src/fix.bin','wb').write(fix); open(O+'/src/pcm.bin','wb').write(pcm); open(O+'/src/assets.bin','wb').write(D.b)
    D.define('EXPECT',f'0x{num}ul'); D.define('VERSION',f'"{L.get("version",1)}"'); D.define('CONSOLE',f'"{L["name"].upper()}"')
    open(O+'/src/data.h','w').write(f'/* data.h : made by make_neocd.py from {os.path.basename(limits)} and the Dreamcast show, don\'t change it */\n'+'\n'.join(D.H)+'\n')
    open(O+'/src/pieces.s','w').write('; where the pieces of the recording are in the sample memory (first and last page of 256 bytes)\n\t.area _CODE\n_pieces::\n'+''.join(f'\t.dw {a},{b}\n' for a,b in table))
    for n in os.listdir(E):
        if re.fullmatch(r'(console|start|build|link|snd)_neocd\..*|neocd_dust\.h',n): shutil.copy(E+'/'+n,O+'/src/'+n)
    open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT.cue] : makes the game from src/ (with it the .iso beside it)\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_neocd.sh "$O"\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(limits,O+'/limits.toml')
    json.dump(dict(name=L['name'],file=L.get('file'),group=L.get('group'),core=L.get('core'),check=num,every=L['show']['every'],version=L.get('version',1),film=len(spr)+len(D.b),music=len(pcm),camera=L['show'].get('camera','moves'),tiles=len(T.list)),open(O+'/made.json','w'),indent=1)
    say(f"{L['name']}: sprites {len(T.list)} tiles, tables {len(D.b)//1024} KB, music {len(pcm)//1024} KB; check number will be {num}; {O}")
