"""make_vsmile.py : the part of make.py for the VTech V.Smile. The Dreamcast program itself draws the backdrops, grounds and every figure apart (the cutter of the Neo Geo CD, neocd_cut/).
This file puts them together for the console, picture by picture (30 a second), the way console_neocd.c does it on the Neo Geo while it runs: what is left for the V.Smile is to copy.
Two layers of 16x16 tiles of 64 colours (sky and ground, stage and pit), sprites of 16 to 64 points for everything in front, 256 colours for each scene."""
import os,sys,math,json,shutil,subprocess,tempfile,wave,numpy as np
from PIL import Image, ImageDraw
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E=H+'/engine'; sys.path[:0]=[H,E]
import make as M, make_neocd as N
N.DEFS=['-DSX=.5f','-DOFF=0','-DSH=240']; N.PH=240
PW,PH,LEFT=N.PW,N.PH,N.LEFT
def layer_pic(f):
    pic=np.zeros((256,PW,4),np.uint8); pic[PAD:PAD+PH]=f; pic[:PAD]=f[0]; pic[PAD+PH:]=f[-1]; return pic
TOP=0               # the cutter draws all 240 lines of the console
PAD=8               # lines above and below the screen in a layer's picture, for its moves
DATA_AT=0x10000     # place (in words) where the data begins in the cartridge; the program is before it
RATE=16000
def say(*a): print(*a,flush=True)
def frames(p): return N.frames(p)

# ---------------------------------------------------------------- the cartridge
class Rom:
    def __init__(s): s.w=[np.zeros(1024,np.uint16)]; s.n=1024     # tile number 0 is nothing
    def add(s,a,align=1):
        a=np.asarray(a,np.uint16).reshape(-1); pad=(-s.n)%align
        if pad: s.w.append(np.zeros(pad,np.uint16)); s.n+=pad
        at=s.n; s.w.append(a); s.n+=len(a); return at
    def addr(s,at): return DATA_AT+at

# ---------------------------------------------------------------- colours
def rgb555(c): r,g,b=((int(round(float(v)))*31+127)//255 for v in c); return r<<10|g<<5|b
class Lut:
    """nearest colour of a list, for all 32768 colours the console has"""
    def __init__(s,pal):
        s.pal=np.asarray(pal,np.float32); g=np.arange(32)*255/31; c=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
        i=[];e=[]
        for part in np.array_split(c,8): a,b=N.near(part,s.pal); i.append(a); e.append(b)
        s.i=np.concatenate(i).astype(np.uint8); s.e=np.concatenate(e)
    def key(s,px): q=(np.asarray(px,np.int32)*31+127)//255; return q[...,0]<<10|q[...,1]<<5|q[...,2]
def fit(px,n):
    px=np.asarray(px,np.float32).reshape(-1,3)
    if len(px)>40000: px=px[np.random.RandomState(3).choice(len(px),40000,False)]
    return N.fit(px,n)

SIZES=(16,32,64)
def pack4(v):
    """h x w numbers 0..15 -> words, as the picture chip reads them: the first point in the high half of the first byte"""
    return np.frombuffer(bytes((v[:,0::2]<<4|v[:,1::2]).reshape(-1).astype(np.uint8)),'<u2')
class Tiles:
    """every block of the sprites and layers, each kept once. Sizes are 24 words times a power of two, stored biggest first, so that each stands at a multiple of its size"""
    def __init__(s): s.blocks={}; s.list=[]
    def put(s,v):
        k=(v.shape,v.tobytes()); i=s.blocks.get(k)
        if i is None: i=s.blocks[k]=len(s.list); s.list.append(v.copy())
        return i
    def place(s,rom):
        ch=[0]*len(s.list); base=rom.add(np.zeros(0,np.uint16),0x40)
        rom.add(np.zeros((-base)%1024 if base%1024 else 0,np.uint16))
        base=rom.add(np.zeros(1024,np.uint16),0x40); assert (DATA_AT+base)%0x40==0
        f=font(); assert len(f)%1024==0; rom.add(f)    # the letters first: a map's number for them does not reach far
        order=sorted(range(len(s.list)),key=lambda i:-s.list[i].size)
        for i in order:
            w=pack4(s.list[i]); at=rom.add(w)-base; assert at%len(w)==0 and at//len(w)<65536,(at,len(w)); ch[i]=at//len(w)
        return ch,(DATA_AT+base)//0x40
T=Tiles()

NBG,NFIG=8,7        # lists of 15 colours for the layers and for the figures; the 16th list is the letters'
class Scene:
    """16 lists of 16 colours, number 0 of each is see-through"""
    def __init__(s): s.pal=[0x8000]*256; s.luts=[]; s.bg=[]
    def groups(s,cells,n,first,thr):
        r=np.random.RandomState(2); t=cells[(cells[...,3]>thr).sum(1)>8]; c=t[...,:3].astype(np.int32); g=((c[...,1]>c[...,0]+15)&(t[...,3]>thr)).sum(1)>=3; rare=t[g][:40]; t=t[r.permutation(len(t))[:1800]]
        if len(rare): t=np.concatenate([t]+[rare]*6)   # the green eyes are small and would lose their colour
        on=t[...,3]>thr; x=t[...,:3].astype(np.float32)
        k=np.maximum(on.sum(1),1)[:,None]; m=(x*on[...,None]).sum(1)/k; sd=np.sqrt((((x-m[:,None])**2)*on[...,None]).sum(1)/k); feat=np.concatenate([m,sd*.7],1)
        C=feat[r.choice(len(feat),n,False)]
        for _ in range(20):
            a=((feat[:,None]-C[None])**2).sum(2).argmin(1); C=np.stack([feat[a==i].mean(0) if (a==i).any() else feat[r.randint(len(feat))] for i in range(n)])
        for _ in range(5):
            P=[fit(x[a==i][on[a==i]] if (a==i).any() else x[on],15) for i in range(n)]; L=[Lut(p) for p in P]
            err=np.stack([(l.e[l.key(x)]*on).sum(1) for l in L],1); a=err.argmin(1)
        for i,l in enumerate(L): b=(first+i)*16; s.pal[b+1:b+1+len(l.pal)]=[rgb555(c) for c in l.pal]
        return L
    def layers(s,cells,n=NBG): s.bg=s.groups(cells,n,0,127)
    def figures(s,cells): s.luts=s.groups(cells,NFIG,NBG,110)
    def words_pal(s):
        o=np.array(s.pal,np.uint16)
        for i,c in enumerate(N.WORDS): o[241+i]=rgb555(c)
        o[247]=rgb555((12,4,8)); o[248]=0; o[240]=0x8000; return o

# ---------------------------------------------------------------- a picture of anything in front, cut into sprites
def square_up(x0,y0,w,h): return next(v for v in SIZES if v>=w),next(v for v in SIZES if v>=h)
def boxes(on,x0,y0,x1,y1,out):
    """covers the set points of on[y0:y1,x0:x1] with sprites: (x, y, width, height)"""
    ys=np.flatnonzero(on[y0:y1,x0:x1].any(1))
    if not len(ys): return 0
    xs=np.flatnonzero(on[y0:y1,x0:x1].any(0)); a,b,c,d=x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1
    w,h=square_up(0,0,c-a,d-b); mine=[(int(a),int(b),w,h)]; cost=w*h
    if w*h>16*32:   # worth two halves?
        best=None
        for cut in ((0,) if w>=h else (1,)):
            sub=[]
            if cut==0: m=a+w//2; k=boxes(on,a,b,m,d,sub)+boxes(on,m,b,c,d,sub)
            else: m=b+h//2; k=boxes(on,a,b,c,m,sub)+boxes(on,a,m,c,d,sub)
            if k<cost*.7: best=(k,sub)
        if best: out.extend(best[1]); return best[0]
    out.extend(mine); return cost
def cut_thing(rgb,on,S,x=0,y=0,bank=None):
    """rgb: h x w x 3, on: h x w. -> list of (x, y, width, height, block, bank) in the given place"""
    out=[]
    if not on.any(): return out
    ys,xs=np.where(on); found=[]
    for gy in range(int(ys.min()),int(ys.max())+1,64):
        for gx in range(int(xs.min()),int(xs.max())+1,64):
            boxes(on,gx,gy,min(gx+64,on.shape[1]),min(gy+64,on.shape[0]),found)
    done=np.zeros_like(on)
    for a,b,w,h in found:
        o=np.zeros((h,w),bool); px=np.zeros((h,w,3),np.uint8); q=on[b:b+h,a:a+w]&~done[b:b+h,a:a+w]; o[:q.shape[0],:q.shape[1]]=q; px[:q.shape[0],:q.shape[1]]=rgb[b:b+h,a:a+w]; done[b:b+h,a:a+w]=True
        if not o.any(): continue
        L=S.luts; k=L[0].key(px)
        j=bank if bank is not None else int(np.argmin([(l.e[k]*o).sum() for l in L])); v=np.where(o,L[j].i[k]+1,0).astype(np.uint8)
        out.append((x+a,y+b,w,h,T.put(v),NBG+j))
    return out

class Figure:
    """the pictures of one figure, cut when first needed; a picture that looks like the one before is that one again"""
    def __init__(s,S,a,same=90,thr=110): s.S,s.a,s.same,s.thr=S,a,same,thr; s.got={}; s.last=None
    def get(s,k):
        if k not in s.got:
            f=np.array(s.a[k]); f[:,:LEFT-24,3]=0; f[:,LEFT+344:,3]=0; on=f[...,3]>s.thr
            if not on.any(): s.got[k]=[]; return []
            ys,xs=np.where(on); b=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1); c=np.where(on[...,None],f[...,:3],0)[b[1]:b[3],b[0]:b[2]].astype(np.float32)
            if s.last and s.last[0].shape==c.shape and ((s.last[0]-c)**2).mean()<s.same: o,ob,l=s.last; s.got[k]=[(x+b[0]-ob[0],y+b[1]-ob[1],w,h,t,p) for x,y,w,h,t,p in l]
            else: l=cut_thing(f[...,:3],on,s.S,-LEFT,TOP); s.got[k]=l; s.last=(c,b,l)
        return s.got[k]
def moved(l,dx,dy): return [(x+dx,y+dy,w,h,t,p) for x,y,w,h,t,p in l]

# ---------------------------------------------------------------- the layers
class Plate:
    """pictures of a layer as maps of 32 by 16 squares of 16 points, with a list of colours for each. Column 0 of a map is column c0*16 of the cut pictures, line 0 is PAD lines above the screen's line 0"""
    def __init__(s,S,pics,c0,same,dith=9.,rows=None):
        s.c0=c0; s.maps=[]; s.lists=[]; D=N.dither(16,16,dith).reshape(16,16,1); prev={}
        for f in pics:
            f=np.asarray(f); m=np.zeros((16,32),np.int64); ml=np.zeros((16,32),np.int64)
            for r in range(16):
                for c in range(32):
                    x=(c0+c)*16
                    if x+16>PW: continue
                    q=f[r*16:r*16+16,x:x+16]; on=q[...,3]>127
                    if not on.any(): prev.pop((r,c),None); continue
                    px=q[...,:3].astype(np.float32); pv=prev.get((r,c))
                    if pv is not None and np.array_equal(pv[2],on) and ((px-pv[1])**2)[on].mean()<same: m[r,c]=pv[0]+1; ml[r,c]=pv[3]; continue
                    X=np.clip(px+D,0,255); L=S.bg; K=L[0].key(X); j=int(np.argmin([(l.e[K]*on).sum() for l in L]))
                    v=np.where(on,L[j].i[K]+1,0).astype(np.uint8); t=T.put(v); m[r,c]=t+1; ml[r,c]=j; prev[(r,c)]=(t,px,on,j)
            s.maps.append(m); s.lists.append(ml)
    def __getitem__(s,k): return s.maps[k],s.lists[k]
def scroll(plate,dx,dy):
    """the layer's two scroll numbers for a picture moved by dx,dy"""
    return (-(plate.c0*16-LEFT+dx))&511,(PAD-dy)&255

class Data:
    """the pictures of the four scenes, as the program reads them"""
    def __init__(s): s.scenes=[[] for _ in range(4)]

def wave_(a,k): return int(k*math.sin(a*2*math.pi/1024))
def clip(v,a): return max(-a,min(a,v))
class Cut:
    def __init__(s,part): s.path=np.fromfile(f'{CUT}/{part}/path.s16','<i2').reshape(600,48,3).astype(np.int64); s.cam=np.fromfile(f'{CUT}/{part}/cam.f32','<f4').reshape(600,3,4).astype(float)
    def project(s,step,x,y,z):
        v=s.cam[step]@np.array([x,y,z,1.])
        if v[2]<3: return None
        return v[0]/v[2],v[1]/v[2]+TOP
def figure(c,F,i,first,every,anchor,step,scene):
    n=len(F.a); k=0
    if step>first: k=min(n-1,(step-first)//every)
    if scene==0 and i<6 and step>=375 and first+k*every<375 and k+1<n: k+=1
    l=F.get(k)
    if not l: return []
    a=c.path[step,anchor]; b=c.path[first+k*every,anchor]; dx=int(a[0]-b[0]+8)>>4; dy=int(a[1]-b[1]+8)>>4
    if abs(dx)>90 or abs(dy)>90: dx=dy=0
    return moved(l,dx,dy)

# ---------------------------------------------------------------- sparks, drops and dust: the Neo Geo's own numbers, worked out here
def dust_run():
    """for the four scenes, for every step: place and life of every spark (neocd_dust.h run on this computer)"""
    t=tempfile.mkdtemp(); open(t+'/a.c','w').write('#include <stdio.h>\n#include <string.h>\ntypedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32;\n#include "neocd_dust.h"\nint main(void){ pushes_fill(); for (u16 p=0;p<4;p++) { dust_start(p); for (step=0;step<600;step++) { dust_step(p); for (int i=0;i<MANY;i++) { s16 o[4]={bits[i].x>>10,bits[i].y>>10,bits[i].z>>10,bits[i].life}; fwrite(o,2,4,stdout); } } } return 0; }\n')
    subprocess.run(['gcc','-O2','-w','-fwrapv','-fsigned-char','-I',E,t+'/a.c','-o',t+'/a'],check=True); r=subprocess.run([t+'/a'],capture_output=True,check=True).stdout; shutil.rmtree(t)
    return np.frombuffer(r,'<i2').reshape(4,600,96,4)
def dots(S,k):
    base=np.array([(255,208,160),(255,144,168),(255,224,192),(255,160,64)][k],float); bg=np.array([(150,55,80),(170,80,100),(90,35,40),(90,40,55)][k],float)
    gy,gx=np.mgrid[0:16,0:16]-7.5; rr=np.hypot(gx,gy*1.29); out=[]
    for rad,f in ((1.4,.35),(1.0,.5),(.7,.65)):
        rgb=np.zeros((16,16,3),np.uint8); rgb[:]=base*(1-f)+bg*f; rgb[rr<rad*.45]=base*(1-f*.5)+bg*f*.5
        out.append(cut_thing(rgb,rr<rad,S))
    return out
def dust_pic(c,d,scene,step,D):
    o=[]
    for x,y,z,life in d[scene,step]:
        if life<=0: continue
        p=c.project(step,x/64,y/64,z/64)
        if not p or not (-8<p[0]<328 and -8<p[1]<248): continue
        k=(1 if life>60 else 2) if scene in (1,2) else 0 if life>80 else 1 if life>40 else 2
        o+=moved(D[k],int(p[0])-8,int(p[1])-8)
    return o

# ---------------------------------------------------------------- how far the scene is: the Dreamcast's bar at the top right
def bar(s):
    fill=round(54*(s+1)/600); v=np.zeros((16,64),np.uint8); v[0:5,0:56]=7; v[1:4,1:1+fill]=2
    return [(250,14,64,16,T.put(v),15)]
# ---------------------------------------------------------------- the four scenes
def sample_cells(arrays):
    """squares of 16 points out of the figures' pictures, for choosing colours"""
    out=[]
    for a in arrays:
        for f in a[::max(1,len(a)//8)]:
            on=f[:,:,3]>110
            if not on.any(): continue
            ys,xs=np.where(on); y0,x0=int(ys.min()),int(xs.min()); h=(int(ys.max())+1-y0+15)//16*16; w=(int(xs.max())+1-x0+15)//16*16
            c=np.zeros((h,w,4),np.uint8); q=f[y0:y0+h,x0:x0+w]; c[:q.shape[0],:q.shape[1]]=q
            t=c.reshape(h//16,16,w//16,16,4).transpose(0,2,1,3,4).reshape(-1,256,4); t=t[(t[...,3]>110).sum(1)>8]
            if len(t): out.append(t[np.random.RandomState(len(out)).permutation(len(t))[:80]])
    return np.concatenate(out)
def layer_sample(pics):
    """squares of 16 points out of a layer's pictures, for choosing colours"""
    a=np.concatenate([np.asarray(p)[PAD:PAD+240,LEFT:LEFT+320].reshape(15,16,20,16,4).transpose(0,2,1,3,4).reshape(-1,256,4) for p in pics[::max(1,len(pics)//8)]]); return a

def mark(what):
    s=sum(t.size for t in T.list)//2//1024
    if what: say(f'    {what}: {s-mark.last} KB')
    mark.last=s
mark.last=0
def flight(S,d,P):
    say('FLIGHT'); c=Cut('0'); mark('')
    fr=[frames(f'0/h{i}') for i in range(6)]+[frames('0/screen')]
    sky=N.mirror(frames('0/sky')[0]); land=[layer_pic(frames(f'0/land{k}')[0]) for k in range(30)]; skyp=layer_pic(sky)
    def hsh(x,y):
        h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
    Wd=[]
    def hill(x): return 2.6*math.sin((x*.0143+.159)*6.2832)+1.2*math.sin(x*.0334*6.2832)
    for k in range(26):
        for i in range(13):
            x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10
            Wd.append((round(x*64),round(wz*64),round((3+hsh(i+60,k)*2.6)*64),(i*7+k*3)%3,round((.85+hsh(i+7,k)*.5)*256),int(hsh(i+90,k)*256),round(hill(x)*64)))
    def seen(s):
        """(z, near?, x, y, width, kind, depth) of every loudspeaker at step s, as the Dreamcast places them"""
        travel=s*64//15; base=travel//384; cm=c.cam[s]; o=[]
        for j in range(17):
            for x,wz,size,kind,hf,ph,hy in Wd[(base+j)*13:(base+j)*13+13]:
                z=wz-travel
                if -384<x<384 and z<22*64: continue
                if z<-12*64 or z>90*64: continue
                y=hy-19
                if z<14*64 and -896<x<896: y-=(14*64-z)*27>>6
                v=cm@np.array([x/64,y/64,z/64,1.])
                if v[2]<3: continue
                sx=int(v[0]//v[2]); sy=int(v[1]//v[2]); wide=int(size*746/(v[2]*256))
                if sx<-24 or sx>344 or sy<50 or sy>290 or wide<5: continue
                o.append((z,v[2]<20,sx,sy,wide,kind,v[2]))
        return o
    Th=np.fromfile(f'{CUT}/things.rgba','u1').reshape(-1,PH,PW,4); imgs=[]
    for k in (0,2,4):
        on=Th[k][...,3]>110; ys,xs=np.where(on); imgs.append(Image.fromarray(np.array(Th[k][ys.min():ys.max()+1,xs.min():xs.max()+1])))
    hz=np.array((200,112,88),np.float32); FARTHEST=N.FARTHEST
    behind=Image.new('RGBA',(PW,PH))
    for z,_,sx,sy,wide,kind,depth in sorted(seen(300),key=lambda v:-v[0]):
        if z<=FARTHEST*64: continue
        im=imgs[kind]; hh=max(3,round(wide*im.height/im.width)); q=np.array(im.resize((wide,hh),Image.BOX)).astype(np.float32); q[...,:3]=q[...,:3]*.55+hz*.45; q[...,3]=np.where(q[...,3]>110,255,0)
        if 0<=LEFT+sx-wide//2 and sy-hh>=0: behind.alpha_composite(Image.fromarray(q.astype(np.uint8),'RGBA'),(LEFT+sx-wide//2,sy-hh))
    behind=np.array(behind); far=np.array(frames('0/far')[0]); far=np.where(behind[...,3:4]>0,behind,far); far[:,:LEFT-40,3]=0; far[:,LEFT+360:,3]=0
    S.layers(np.concatenate([layer_sample([skyp]),layer_sample(land)]))
    shades={}
    def speaker(kind,q,dist):
        W_=(7,10,13,16,24,32,40,51); w=W_[q]; im=imgs[kind]; hh=max(3,round(w*im.height/im.width))
        if (kind,q,dist) not in shades:
            a=np.array(im.resize((w,hh),Image.BOX)).astype(np.float32); h=(.02,.22,.45)[dist]; rgb=(a[...,:3]*(1-h)+hz*h).astype(np.uint8)
            shades[(kind,q,dist)]=(cut_thing(rgb,a[...,3]>110,S),w,hh)
        return shades[(kind,q,dist)]
    cells=np.concatenate([sample_cells(fr),sample_cells([far[None]])]+[sample_cells([np.pad(np.array(i),((0,PH-i.height),(0,512-i.width),(0,0)))[None]]) for i in imgs])
    S.figures(cells)
    F=[Figure(S,a) for a in fr]; D=dots(S,0); farl=cut_thing(far[...,:3],far[...,3]>110,S,-LEFT,TOP)
    mark('figures'); lp=Plate(S,land,(LEFT-32)//16,45); sp=Plate(S,[skyp],(LEFT-32)//16,0); mark('layers')
    def seen_far(s): p=c.project(s,0,0,100); return p
    ref=seen_far(300)
    for s in range(0,600,2):
        near_=[]; dist_=[]
        for z,isnear,sx,sy,wide,kind,depth in sorted(seen(s),key=lambda v:-v[0]):
            if z>FARTHEST*64: continue
            q=sum(wide>=t for t in (9,12,15,21,28,36,46)); l,w,hh=speaker(kind,q,0 if depth<45 else 1 if depth<75 else 2); x=sx-w//2; y=sy-hh+TOP
            if -40<x<320 and y<240 and y+hh>0: (near_ if isnear else dist_).extend(moved(l,x,y))
        o=[]; p=seen_far(s)
        if p and ref: o+=moved(farl,int(p[0]-ref[0]),int(p[1]-ref[1]))
        o+=dist_+dust_pic(c,DUST,0,s,D)
        for i in range(6,-1,-1): o+=figure(c,F[i],i,i,P['cats'] if i<6 else P['screen'],i if i<6 else 6,s,0)
        o+=near_
        t=s%60; k=(t+1)>>1; m=lp[0 if k>=30 else k]
        sway=-wave_(s*1024//900,28)
        d.scenes[0].append((o+bar(s),sp[0],scroll(sp,sway,0),m,scroll(lp,0,0),None,0))
    mark('FLIGHT sprites')

def race(S,d,P):
    say('RACE'); c=Cut('1')
    fr=[frames(f'1/t{i}') for i in range(6)]+[frames('1/screen'),frames('1/gate')]
    skyp=layer_pic(N.mirror(frames('1/sky')[0])); g=[layer_pic(frames(f'1/ground{k}')[0]) for k in range(15)]
    S.layers(np.concatenate([layer_sample([skyp]),layer_sample(g)])); S.figures(sample_cells(fr))
    F=[Figure(S,a) for a in fr]; D=dots(S,1)
    a=frames('1/ground0')[0][...,3]>127; top=int(np.argmax(a[:,LEFT+110:LEFT+210].any(1)))
    wd=[0 if y<top else min(256,round((y-top+2)*256/(PH-top))) for y in range(PH)]
    gp=Plate(S,g,(LEFT-32)//16,45); sp=Plate(S,[skyp],(LEFT-32)//16,0); mark('RACE layers')
    ref=c.project(40,0,0,-6)[0]
    who=[(i,i%3,P['cars']) for i in range(6)]+[(6,5,P['screen']),(7,11,P['screen'])]
    for s in range(0,600,2):
        o=dust_pic(c,DUST,1,s,D)
        for i in range(7,-1,-1): o+=figure(c,F[i],i,who[i][1],who[i][2],i,s,1)
        for i in (0,1):
            x=c.path[s,i,0]/16; y=c.path[s,i,1]/16
            for k in range(5):
                q=(s/60*1.7+k*.2+i*.1)%1; o+=moved(D[2 if q>.66 else 1],int(x+math.sin(k*2.3+i)*8*q-8),int(y-4+q*30-8)+TOP)
        r=(s*11//15)%15; p=c.project(s,0,0,-6); off=clip(int(p[0]-ref),48) if p else 0
        sx,sy=scroll(gp,0,0); line=np.full(256,sx,np.int64)
        for y in range(PH): line[(y+PAD)&255]=(sx-(off*wd[y]>>8))&511
        d.scenes[1].append((o+bar(s),sp[0],scroll(sp,-wave_(s*1024//700,24),0),gp[r],(0,sy),line,2))
    mark('RACE sprites')

def crowd(S,d,P):
    say('CROWD'); c=Cut('2')
    mike=frames('2/com'); laugh=frames('2/laugh')
    room=frames('2/room'); rm=[layer_pic(N.mirror(room[max(k,1)])) for k in range(len(room))]; cats=frames('2/cats'); cp=[layer_pic(cats[k]) for k in range(len(cats))]
    S.layers(np.concatenate([layer_sample(rm),layer_sample(cp)])); S.figures(sample_cells([mike,laugh]))
    F=[Figure(S,mike),Figure(S,laugh)]; D=dots(S,2)
    eyes=[]
    for rx,ry,ri in ((2.1,1.4,.75),(3.1,2.0,1.15),(4.2,2.6,1.6),(4.6,2.9,1.7)):
        gy,gx=np.mgrid[0:16,0:16]-7.5; rgb=np.zeros((16,16,3),np.uint8); rgb[:]=(160,130,140); rgb[np.hypot(gx,gy)<ri]=(60,34,40); eyes.append(cut_thing(rgb,np.hypot(gx/rx,gy/ry)<1,S))
    ca=cats[10][...,3]>127; top=int(np.argmax(ca.mean(1)>.05))
    bg=Plate(S,rm,LEFT//16-6,6); fg=Plate(S,cp,LEFT//16-6,90,dith=0); mark('CROWD layers')
    for s in range(0,600,2):
        o=dust_pic(c,DUST,2,s,D)
        o+=figure(c,F[0],0,0,P['mike'],0,s,2); o+=figure(c,F[1],1,180,5,1,s,2)
        if 198<s<300 or s>552:
            for i in range(14):
                t=(s*32//60+i*64//14)&63
                if t<58:
                    p=c.project(s,(487-9*t+wave_(i*379,192))/64,(295+5*t+wave_(i*717+s*3,64))/64,(320-4*t)/64)
                    if p: o+=moved(eyes[0 if t<16 else 1 if t<32 else 2 if t<46 else 3],int(p[0])-8,int(p[1])-8)
        w=lambda t,a:c.path[t,11 if a is None else a]
        k=min(s//P['room'],len(rm)-1); r=k*P['room'] if k else 1; rdx=int(c.path[s,2,0]-c.path[r,2,0])>>4; rdy=int(c.path[s,2,1]-c.path[r,2,1])>>4
        kk=0 if s<2 else min((s-2)//P['crowd'],len(cp)-1); r2=min(599,2+kk*P['crowd']); dx=clip(int(c.path[s,2,0]-c.path[r2,2,0])>>4,4); up=int(c.path[s,2,1]-c.path[r2,2,1])>>4
        if 192<s<234 or s>552: hop=int(16384*math.sin((s*2253//60)*2*math.pi/1024))>>12; up+=abs(hop)
        sx,sy=scroll(fg,0,up); line=np.full(256,sx,np.int64)
        for y in range(top,PH): line[(y+PAD)&255]=(sx-int(dx+dx*(y-top)*2/max(1,PH-top)))&511
        d.scenes[2].append((o+bar(s),bg[k],scroll(bg,clip(rdx,24),clip(rdy,8)),fg[kk],(0,sy),line,2))
    mark('CROWD sprites')

def battle(S,d,P):
    say('BATTLE'); c=Cut('3')
    fr=[frames(f'3/k{i}') for i in range(7)]+[frames(f'3/p{i}') for i in range(4)]
    back=frames('3/back'); l=[layer_pic(N.mirror(back[max(k,1)])) for k in range(len(back))]; pit=frames('3/pit'); l2=[layer_pic(pit[k]) for k in range(len(pit))]
    fire=frames('3/fire'); under=l[2][PAD:PAD+PH,:,:3].astype(np.float32); fires=[]
    for f in fire:
        a_=f[...,3:4].astype(np.float32)/255; light=f[...,:3]*a_; col=np.clip(under+light,0,255); v=light.max(2)
        mask=(v>70)&((v>150)|(np.indices((PH,PW)).sum(0)%2==0)); q=np.concatenate([col,np.where(mask[...,None],255,0)],2).astype(np.uint8)
        q[:,:LEFT]=0; q[:,LEFT+320:]=0; fires.append(q)
    S.layers(np.concatenate([layer_sample(l),layer_sample(l2)])); S.figures(np.concatenate([sample_cells(fr),sample_cells([np.stack(fires)])]))
    F=[Figure(S,a) for a in fr]; D=dots(S,3); FF=Figure(S,np.stack(fires),same=30)
    bg=Plate(S,l,LEFT//16-6,110); fg=Plate(S,l2,LEFT//16-6,40,dith=0); mark('BATTLE layers')
    who=[(i%6,P['kittens']) for i in range(7)]+[(i,P['players']) for i in range(4)]
    STR=[(188,166,188),(138,112,142),(196,156,92),(146,108,70)]; strings={}
    def string_pic(s):
        im=Image.new('RGB',(320,240)); on=Image.new('1',(320,240)); a=ImageDraw.Draw(im); b=ImageDraw.Draw(on); path=c.path
        def line(p,q,col,wide=1): p=(p[0],p[1]+TOP); q=(q[0],q[1]+TOP); a.line([p,q],fill=col,width=wide); b.line([p,q],fill=1,width=wide)
        pt=lambda v:(float(v[0])/16,float(v[1])/16)
        for i in range(7):
            p0,p1,p2=(path[s,20+i*3+q,:2].astype(float) for q in range(3)); last=pt(p0)
            for k in range(1,7):
                m=(6-k)/6; o_=k/6; p=pt(p0*m*m+p1*2*m*o_+p2*o_*o_); line(last,p,STR[2] if i==0 else STR[0],2 if i==0 else 1); last=p
            if path[s,20+i*3,2]>300 and not i&1:
                e=[path[s,q,:2].astype(float) for q in range(41,45)]; q=i*171/1024; line(pt(e[0]+(e[2]-e[0])*q),pt(e[1]+(e[3]-e[1])*q),STR[1])
        return cut_thing(np.array(im),np.array(on),S)
    way=lambda s,r:(int(c.path[s,11,0]-c.path[r,11,0])>>4,int(c.path[s,11,1]-c.path[r,11,1])>>4)
    for s in range(0,600,2):
        n=len(fire); q=s>>2; f=q%n
        o=list(FF.get(f)); o=moved(o,*way(s,min(599,100+f*4)))
        o+=dust_pic(c,DUST,3,s,D)
        u=min(149,(s+2)>>2)
        if u not in strings: strings[u]=string_pic(u*4)
        o+=strings[u]
        for i in range(10,-1,-1): o+=figure(c,F[i],i,who[i][0],who[i][1],i,s,3)
        k=min(s//50,len(l)-1); r=k*50 if k else 1
        kk=0 if s<1 else min((s-1)//P['pit'],len(l2)-1); r2=min(599,1+kk*P['pit']); hop=abs(int(16384*math.sin((s*2048//60)*2*math.pi/1024))>>12)
        dx,dy=way(s,r2); bx,by=way(s,r)
        d.scenes[3].append((o+bar(s),bg[k],scroll(bg,clip(bx,24),clip(by,8)),fg[kk],scroll(fg,clip(dx,24),min(8,hop)),None,0))

def page_layer(S,n):
    a=np.array(np.fromfile(f'{CUT}/page{n+4}.rgba','u1').reshape(PH,PW,4)); a[...,3]=255; a[:,:LEFT+8]=a[:,LEFT+8:LEFT+9]; a[:,LEFT+312:]=a[:,LEFT+311:LEFT+312]
    if n==1: a[26:232,LEFT+38:LEFT+282,:3]=(224,112,140); a[28:230,LEFT+40:LEFT+280,:3]=(26,10,18)
    pic=layer_pic(a); S.layers(layer_sample([pic]),NBG+NFIG)   # nothing stands in front of a page: all lists are the backdrop's
    return Plate(S,[pic],LEFT//16,0)

# ---------------------------------------------------------------- letters: 8 points, 16 colours, one set for each of 6 colours
def font():
    out=[]
    for c in range(6):
        for i in range(32,96):
            a=M.FONT[i-32]; o=np.zeros((8,8),np.uint8); o[1:,1:][a[:-1,:-1]]=7; o[a]=c+1
            out.append(np.frombuffer(bytes((o[:,0::2]<<4|o[:,1::2]).reshape(-1)),'<u2'))
    return np.concatenate(out)

# ---------------------------------------------------------------- the recording: 8 bits, one voice, five pieces so that each scene's sound starts with its picture
def music(L,rom):
    w=os.environ.get('MUSIC') or next((p for p in (H+'/show/out/music.wav',H+'/../consoles/32x/source/music.wav') if os.path.exists(p)),None); assert w,'the recording is missing: MUSIC=music.wav'
    r=subprocess.run(['ffmpeg','-v','error','-i',w,'-t','50','-ac','1','-ar',str(RATE),'-af','highpass=f=40','-f','s16le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,'<i2').astype(float)/256; G=L['sound'].get('gain',[1.]*4); where=[]
    x=np.concatenate([x,np.zeros(max(0,50*RATE-len(x)))])
    for i,(a,b) in enumerate(((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46),(46,50))):
        y=x[round(a*RATE):round(b*RATE)]*G[max(0,min(3,i-1))]; lim=126.; m=np.abs(y)>lim*.8; y=np.where(m,np.sign(y)*(lim*.8+lim*.2*np.tanh((np.abs(y)-lim*.8)/(lim*.2))),y)
        q=np.clip(np.round(y)+128,0,254).astype(np.uint8).tobytes()+b'\xff\xff'
        if len(q)&1: q+=b'\xff'
        where.append(DATA_AT+rom.add(np.frombuffer(q,'<u2')))
    return where

def check_number():
    t=tempfile.mkdtemp(); open(t+'/a.c','w').write('#include <stdio.h>\ntypedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;\n#define ZP\n#define NB 10\n#include "logic.h"\nint main(void){ u8 p; ck=ch=0; for (p=0;p<4;p++) { logic_start(p); while (step<600) logic(); } printf("%04X%04X",ch,ck); return 0; }\n')
    subprocess.run(['gcc','-w','-I',E,t+'/a.c','-o',t+'/a'],check=True); r=subprocess.run([t+'/a'],capture_output=True,text=True,check=True).stdout; shutil.rmtree(t); return r

CUT=None; DUST=None
def main(L,limits,O,draft):
    global CUT,DUST
    O=os.path.abspath(O); P=L['every_figure']
    CUT=N.CUT=N.cut(P); DUST=dust_run()
    S=[Scene() for _ in range(6)]; d=Data()
    flight(S[0],d,P); race(S[1],d,P); crowd(S[2],d,P); battle(S[3],d,P)
    mark('BATTLE sprites'); say('pages'); pages=[page_layer(S[4],0),page_layer(S[5],1)]
    rom=Rom()
    ch,seg_tiles=T.place(rom); base=seg_tiles*0x40
    say('tiles:',len(T.list),'blocks,',sum(t.size for t in T.list)//2//1024,'KB')
    zero=DATA_AT+rom.add(np.zeros(1024,np.uint16))
    def mapwords(m): return np.concatenate([np.array([ch[v-1] if v else 0 for v in m[0].reshape(-1)],np.uint16),np.frombuffer(m[1].astype(np.uint8).tobytes(),'<u2')])   # 512 tile numbers, then a byte each for the list of colours
    maps={}
    def map_at(m):
        w=mapwords(m); k=w.tobytes()
        if k not in maps: maps[k]=DATA_AT+rom.add(w)
        return maps[k]
    most=0; at=[]; lists={}; lines={}
    def sprite_words(o):
        nonlocal most
        o=[q for q in o if -q[2]<q[0]<320 and -q[3]<q[1]<240]; assert len(o)<=256 or True
        if len(o)>256: o=o[-256:]
        most=max(most,len(o)); w=[]
        for x,y,wd,hg,t,bank in o:
            hs=SIZES.index(wd)+1; vs=SIZES.index(hg)+1
            w+=[ch[t],(x-160+wd//2)&511,(128-y-hg//2)&511,1|hs<<4|vs<<6|bank<<8|2<<12]
        return np.array(w,np.uint16),len(o)
    over=0
    for p in range(4):
        E_=[]
        for o,m0,s0,m1,s1,line,lm in d.scenes[p]:
            over=max(over,len(o)); w,n=sprite_words(o); k=w.tobytes()
            if k not in lists: lists[k]=DATA_AT+rom.add(w)
            la=0
            if line is not None:
                lk=line.astype(np.uint16).tobytes()
                if lk not in lines: lines[lk]=DATA_AT+rom.add(line.astype(np.uint16))
                la=lines[lk]
            l,m0_,m1_=lists[k],map_at(m0),map_at(m1)
            E_+=[l&65535,l>>16,n,m0_&65535,m0_>>16,m1_&65535,m1_>>16,s0[0],s0[1],s1[0],s1[1],la&65535,la>>16,lm,0,0]
        at.append(DATA_AT+rom.add(np.array(E_,np.uint16)))
    say('sprites a picture: up to',over,'(256 the chip has)')
    pals=[DATA_AT+rom.add(S[k].words_pal()) for k in range(6)]; pg=[map_at(p[0]) for p in pages]
    snd=music(L,rom)
    words=np.concatenate(rom.w); total=(DATA_AT+len(words))*2
    say(f'cartridge: {total/1048576:.2f} MB of 8')
    if total>8*1048576 and not draft: sys.exit('TOO BIG: raise [every_figure]')
    num=check_number(); ph=round(RATE*524288/281250)
    arr=lambda n,v:f'static const u16 {n}[{len(v)}]={{{",".join(str(x) for x in v)}}};'
    lo=lambda v:[x&65535 for x in v]; hi=lambda v:[x>>16 for x in v]
    H_=[f'/* data.h : made by make_vsmile.py from {os.path.basename(limits)} and the Dreamcast show, don\'t change it */',
        arr('at_lo',lo(at)),arr('at_hi',hi(at)),arr('pal_lo',lo(pals)),arr('pal_hi',hi(pals)),arr('page_lo',lo(pg)),arr('page_hi',hi(pg)),arr('piece_lo',lo(snd)),arr('piece_hi',hi(snd)),
        f'#define zero_lo {zero&65535}',f'#define zero_hi {zero>>16}',f'#define SEG {seg_tiles}','#define FONT_CH 64',
        f'#define LAYER0 {1|1<<4|1<<6|0<<12}',f'#define LAYER1 {1|1<<4|1<<6|1<<12}',
        f'#define PAGE_SX {scroll(pages[0],0,0)[0]}',f'#define PAGE_SY {scroll(pages[0],0,0)[1]}',f'#define PHASE_HI {ph>>16}',f'#define PHASE_LO {ph&65535}',
        f'#define EXPECT_HI 0x{num[:4]}',f'#define EXPECT_LO 0x{num[4:]}',f'#define VERSION "{L.get("version",1)}"',f'#define CONSOLE "{L["name"].upper()}"']
    os.makedirs(O+'/src',exist_ok=True)
    open(O+'/src/data.h','w').write('\n'.join(H_)+'\n'); open(O+'/src/assets.bin','wb').write(words.astype('<u2').tobytes())
    for n in ('console_vsmile.c','build_vsmile.sh','logic.h','unspcc.py'): shutil.copy(E+'/'+n,O+'/src/'+n)
    open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT.bin] : makes the game from src/\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_vsmile.sh "$O"\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(limits,O+'/limits.toml')
    json.dump(dict(name=L['name'],file=L.get('file'),group=L.get('group'),core=L.get('core'),check=num,every=L['show']['every'],version=L.get('version',1),film=total,music=0,camera='moves',tiles=len(T.list)),open(O+'/made.json','w'),indent=1)
    say(f"{L['name']}: check number will be {num}; {O}")
