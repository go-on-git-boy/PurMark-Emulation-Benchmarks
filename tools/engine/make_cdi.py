"""make_cdi.py OUT [scene ...] : PurMark for the Philips CD-i. The Dreamcast program draws backgrounds and figures apart (the cutter of the Neo Geo CD, neocd_cut/);
here they are turned into what the CD-i can show, and laid on the disc in the order the console needs them, between the sound.
Plane B: backgrounds (the picture chip reads them; a new start address for every line bends and moves them). Plane A: figures, drawn by the processor.
The console has 1 MB: each sector of the disc says where its bytes go, and this file plans when each thing comes and when its place is free again."""
import sys,os,math,struct,hashlib,zipfile,shutil,subprocess,tomllib,numpy as np
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E=H+'/engine'; sys.path[:0]=[H,E]
import make_vsmile as V, make_neocd as N
import cdi_disc
P=tomllib.load(open(H+'/consoles/vsmile.toml','rb'))['every_figure']
LEFT,PW,PH=N.LEFT,N.PW,N.PH; K=1.2          # a cut picture has 320 points to the screen, the CD-i 384
STEP=3; PICS=200; RATE=75                    # a new picture every 3 steps (20 a second), 75 sectors a second
AUDIO_EVERY=16                               # one sector in 16 is sound (18.9 kHz, one channel)
LATE=26                                      # sectors a piece of memory is kept after its last picture: a slow picture is still being drawn then
BW=512; X0=round(LEFT*K)-48                  # backgrounds: 512 points wide; point X0 of them is the screen's left edge
A_RING=(0x4D000,0x80000); B_RING=(0x20B000,0x280000)
BE=lambda f,*a:struct.pack('>'+f,*a)
def say(*a): print(*a,flush=True)
# ---------- colours and sprites
def quant(px,n):
    px=np.clip(np.asarray(px).reshape(-1,3),16,252).astype(np.uint8)
    if len(px)>400000: px=px[::len(px)//400000+1]
    q=Image.fromarray(px[None]).quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=2,dither=Image.Dither.NONE); p=np.array(q.getpalette()[:n*3]).reshape(-1,3)&0xfc
    return np.concatenate([p,np.zeros((n-len(p),3),int)])
def near(rgb,pal,dither=0):
    s=np.asarray(rgb,float).copy()
    if dither: y,x=np.mgrid[0:s.shape[0],0:s.shape[1]]; b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; s+=(b[y&3,x&3]*dither)[...,None]
    f=s.reshape(-1,3); o=np.zeros(len(f),int); Q=pal.astype(float)
    for i in range(0,len(f),65536): o[i:i+65536]=((f[i:i+65536,None]-Q[None])**2).sum(-1).argmin(1)
    return o.reshape(s.shape[:2]).astype(np.uint8)
def words(p): return b''.join(BE('BBBB',0,*map(int,c)) for c in p)
def enc(ix,m):
    """a sprite as draw_rows reads it"""
    h,w=ix.shape; rows=[]; d=b''
    for y in range(h):
        rows.append(len(d)); x=0; r=b''
        while x<w:
            if x&1==0 and x+1<w and m[y,x] and m[y,x+1]:
                e=x
                while e+1<w and m[y,e] and m[y,e+1]: e+=2
                n=(e-x)//2; L=n//2; B=bytes(ix[y,x:e])
                if L: r+=BE('HH',x,4+(33-L)*2)+B[:L*4]
                if n&1: r+=BE('HH',x+L*4,0)+B[L*4:]
                x=e
            else:
                if m[y,x]: r+=BE('HBB',x,0x80,ix[y,x])
                x+=1
        d+=r+b'\xff\xff'
    o=BE('hhhh',w,h,0,0)+b''.join(BE('H',v) for v in rows)+d; return o+b'\0'*(-len(o)%4)

class Scene:
    """one scene: its background, its colours, its figures, and for every picture what stands where"""
    def __init__(s): s.things={}; s.pics=[]; s.bg=b''; s.palA=None; s.palB=None; s.raw={}; s.last={}; s.cache={}; s.extra={}
    def picture(s,key,owner,rgb,m,x,y,same=250):
        """a figure's picture, its left upper corner at x,y on the CD-i's screen; one that looks like the one before is that one again"""
        p=s.last.get(owner)
        if p and p[1].shape==m.shape and m.any() and ((p[0][m].astype(float)-rgb[m])**2).mean()<same and (p[1]!=m).mean()<.08: s.cache[key]=(p[2],x,y)
        else: s.raw[key]=(rgb,m); s.last[owner]=(rgb,m,key); s.cache[key]=(key,x,y)
        return s.cache[key]
    def cut(s,key,owner,frame,lo=-30,hi=350,same=250):
        """frame: a picture of the cutter (320 points to the screen)"""
        if key not in s.cache:
            f=np.array(frame); f[:,:max(0,LEFT+lo),3]=0; f[:,LEFT+hi:,3]=0
            if not (f[...,3]>110).any(): s.cache[key]=None
            else:
                ys,xs=np.where(f[...,3]>110); x0=max(0,xs.min()-2)//5*5; x1=min(f.shape[1],(xs.max()+7)//5*5); f=f[:,x0:x1]
                g=np.array(Image.fromarray(f,'RGBA').resize((round((x1-x0)*K),PH),Image.BICUBIC)); on=g[...,3]>127; ys,xs=np.where(on); a,b,c,d=int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1
                s.picture(key,owner,g[b:d,a:c,:3],on[b:d,a:c],a+round((x0-LEFT)*K),b,same)
        return s.cache[key]
    def encode(s):
        px=np.concatenate([p[m] for p,m in s.raw.values()]); s.palA=np.concatenate([[(252,0,252)],quant(px,126),[(16,16,16)]])
        for key,(rgb,m) in s.raw.items():
            ix=near(rgb,s.palA[1:])+1; h,w=m.shape; L=[]
            for x in range(0,w,64):
                mm=m[:,x:x+64]
                if not mm.any(): continue
                ys=np.where(mm.any(1))[0]; mm=mm[ys[0]:ys[-1]+1]; ii=ix[ys[0]:ys[-1]+1,x:x+64]
                if mm.shape[1]&1: mm=np.pad(mm,((0,0),(0,1))); ii=np.pad(ii,((0,0),(0,1)))
                L.append((enc(ii,mm),x,int(ys[0])))
            s.things[key]=L

def bar(s,sc):
    """the Dreamcast's bar at the top right"""
    for n,st in enumerate(range(0,600,STEP)):
        fill=round(54*(st+1)/600); key=('bar',fill)
        if key not in sc.raw:
            v=np.zeros((5,56),int); v[:]=1; v[1:4,1:1+fill]=2; rgb=np.array([(0,0,0),(52,8,36),(255,200,56)],np.uint8)[v]
            rgb=np.array(Image.fromarray(rgb).resize((68,5),Image.NEAREST)); sc.raw[key]=(rgb,np.ones((5,68),bool))
        sc.pics[n][1].append((key,300,14))

# ---------------------------------------------------------------- FLIGHT
def over(a,b): al=b[...,3:4]/255.; return (a[...,:3]*(1-al)+b[...,:3]*al).astype(np.uint8)
def wide(a): return np.array(Image.fromarray(a).resize((round(PW*K),a.shape[0]),Image.BICUBIC))[:,X0:X0+BW]
def hsh(x,y):
    h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
def dust(sc,c,D,scene,s,base,haze):
    """the Dreamcast's sparks, as small round dots"""
    o=[]
    for r in range(3):
        key=('dot',r)
        if key not in sc.raw:
            w,h,f=((4,4,.2),(4,3,.45),(2,2,.6))[r]; m=np.ones((h,w),bool)
            if w==4: m[0,0]=m[0,-1]=m[-1,0]=m[-1,-1]=False
            rgb=np.zeros((h,w,3),np.uint8); rgb[:]=np.array(base)*(1-f)+np.array(haze)*f; sc.raw[key]=(rgb,m)
    for x,y,z,life in D[scene,s]:
        if life<=0: continue
        p=c.project(s,x/64,y/64,z/64)
        if not p or not (0<p[0]<316 and 0<p[1]<236): continue
        k=(1 if life>60 else 2) if scene in (1,2) else 0 if life>80 else 1 if life>40 else 2
        o.append((('dot',k),round(p[0]*K)&~1,int(p[1])))
    return o
def flight():
    say('FLIGHT'); sc=Scene(); c=V.Cut('0')
    F=[N.frames(f'0/h{i}') for i in range(6)]+[N.frames('0/screen')]
    def hill(x): return 2.6*math.sin((x*.0143+.159)*6.2832)+1.2*math.sin(x*.0334*6.2832)
    Wd=[]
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
                sx=int(v[0]//v[2]); sy=int(v[1]//v[2]); w=int(size*746/(v[2]*256))
                if sx<-24 or sx>344 or sy<50 or sy>290 or w<5: continue
                o.append((z,v[2]<20,sx,sy,w,kind,v[2]))
        return o
    Th=np.fromfile(f'{N.CUT}/things.rgba','u1').reshape(-1,PH,PW,4); imgs=[]
    for k in (0,2,4):
        on=Th[k][...,3]>110; ys,xs=np.where(on); imgs.append(Image.fromarray(np.array(Th[k][ys.min():ys.max()+1,xs.min():xs.max()+1])))
    hz=np.array((200,112,88),np.float32)
    behind=Image.new('RGBA',(PW,PH))
    for z,_,sx,sy,w,kind,depth in sorted(seen(300),key=lambda v:-v[0]):
        if z<=N.FARTHEST*64: continue
        im=imgs[kind]; hh=max(3,round(w*im.height/im.width)); q=np.array(im.resize((w,hh),Image.BOX)).astype(np.float32); q[...,:3]=q[...,:3]*.55+hz*.45; q[...,3]=np.where(q[...,3]>110,255,0)
        if 0<=LEFT+sx-w//2 and sy-hh>=0: behind.alpha_composite(Image.fromarray(q.astype(np.uint8),'RGBA'),(LEFT+sx-w//2,sy-hh))
    behind=np.array(behind); far=np.array(N.frames('0/far')[0]); far=np.where(behind[...,3:4]>0,behind,far); far[:,:LEFT-40,3]=0; far[:,LEFT+360:,3]=0
    sky=np.array(N.mirror(N.frames('0/sky')[0])); back=over(sky,far)
    L=[np.array(N.frames(f'0/land{k}')[0]) for k in (0,10,20)]
    al=L[0][...,3]>127; y0=int(np.argmax(al[:,LEFT:LEFT+320].any(1))); gl=PH-y0
    S=wide(back[:y0]); Gs=[wide(over(back,l)[y0:]) for l in L]
    sc.palB=quant(np.concatenate([S.reshape(-1,3)]+[g.reshape(-1,3) for g in Gs]),128)
    sc.bg=near(S,sc.palB,6).tobytes()+b''.join(near(g,sc.palB,5).tobytes() for g in Gs); sc.wd=[0]*240
    W_=(7,10,13,16,24,32,40,51)
    def speaker(kind,q,dist):
        w=W_[q]; im=imgs[kind]; hh=max(3,round(w*im.height/im.width)); key=('speaker',kind,q,dist)
        if key not in sc.raw:
            a=np.array(im.resize((round(w*K)&~1,hh),Image.BOX)).astype(np.float32); h=(.02,.22,.45)[dist]; rgb=(a[...,:3]*(1-h)+hz*h).astype(np.uint8); sc.raw[key]=(rgb,a[...,3]>110)
        return key,w,hh
    D=V.dust_run()
    for s in range(0,600,STEP):
        near_=[]; dist_=[]
        for z,isnear,sx,sy,w,kind,depth in sorted(seen(s),key=lambda v:-v[0]):
            if z>N.FARTHEST*64: continue
            q=sum(w>=t for t in (9,12,15,21,28,36,46)); key,ww,hh=speaker(kind,q,0 if depth<45 else 1 if depth<75 else 2); x=sx-ww//2; y=sy-hh
            if -40<x<320 and y<240 and y+hh>0: (near_ if isnear else dist_).append((key,round(x*K)&~1,y))
        o=dist_+dust(sc,c,D,0,s,(255,208,160),(150,55,80))
        for i in range(6,-1,-1):
            first=i if i<6 else 6; every=P['cats'] if i<6 else P['screen']; anchor=i if i<6 else 3
            n=len(F[i]); k=min(n-1,((s-first)//24*24)//every) if s>first else 0
            if i<6 and s>=375 and first+k*every<375 and k+1<n: k+=1
            g=sc.cut((i,k),i,F[i][k])
            if not g: continue
            a=c.path[s,anchor]; b=c.path[first+k*every,anchor]; dx=int(a[0]-b[0]+8)>>4; dy=int(a[1]-b[1]+8)>>4
            if abs(dx)>90 or abs(dy)>90: dx=dy=0
            o.append((g[0],g[1]+round(dx*K),g[2]+dy))
        o+=near_
        ph=((((s%60)+1)>>1)%30)//10; sway=round(-V.wave_(s*1024//900,28)*K)
        sc.pics.append(([(y0,BW,-sway,0),(gl,BW,y0*BW+ph*gl*BW,0)],o))
    bar(0,sc); return sc

# ---------------------------------------------------------------- RACE
def race():
    say('RACE'); sc=Scene(); c=V.Cut('1')
    F=[N.frames('1/'+n) for n in [f't{i}' for i in range(6)]+['screen','gate']]
    who=[(i,i%3,P['cars']) for i in range(6)]+[(6,5,P['screen']),(7,11,P['screen'])]
    EV=30
    sky=np.array(N.mirror(N.frames('1/sky')[0])); G=[np.array(N.frames(f'1/ground{k}')[0]) for k in (0,7)]
    def over(a,b): al=b[...,3:4]/255.; return (a[...,:3]*(1-al)+b[...,:3]*al).astype(np.uint8)
    def wide(a): return np.array(Image.fromarray(a).resize((round(PW*K),a.shape[0]),Image.BICUBIC))[:,X0:X0+BW]
    al=G[0][...,3]>127; top=int(np.argmax(al[:,LEFT+110:LEFT+210].any(1))); y0=int(np.argmax(al[:,LEFT-40:LEFT+360].any(1)))
    S=wide(sky[:,:,:3]); Gs=[wide(over(sky,g)[y0:]) for g in G]
    sc.palB=quant(np.concatenate([S[:y0+40].reshape(-1,3)]+[g.reshape(-1,3) for g in Gs]),128)
    sc.bg=near(S[:y0],sc.palB,7).tobytes()+b''.join(near(g,sc.palB,5).tobytes() for g in Gs); gl=PH-y0
    sc.wd=[0 if y<top else min(256,round((y-top+2)*256/(PH-top))) for y in range(PH)]
    D=V.dust_run(); ref=c.project(40,0,0,-6)[0]
    for s in range(0,600,STEP):
        o=[]
        for i in range(7,-1,-1):
            first,anchor,every=who[i]; k=min(len(F[i])-1,((s-first)//EV*EV)//every) if s>first else 0
            g=sc.cut((i,k),i,F[i][k])
            if not g: continue
            a=c.path[s,anchor]; b=c.path[first+k*every,anchor]; dx=int(a[0]-b[0]+8)>>4; dy=int(a[1]-b[1]+8)>>4
            if abs(dx)>90 or abs(dy)>90: dx=dy=0
            o.append((g[0],g[1]+round(dx*K),g[2]+dy))
        p=c.project(s,0,0,-6); off=max(-48,min(48,int(p[0]-ref))) if p else 0
        ph=(s*11//15)%15; ph=0 if ph<4 or ph>=11 else 1; sway=round(-V.wave_(s*1024//700,24)*K)
        bands=[(y0,BW,-sway,0),(gl,BW,y0*BW+ph*gl*BW,round(off*K))]     # (lines, bytes to the next line, where in the background, how much the road bends)
        sc.pics.append((bands,o))
    bar(0,sc); return sc

# ---------------------------------------------------------------- CROWD
def crowd():
    say('CROWD'); sc=Scene(); c=V.Cut('2')
    mike=N.frames('2/com'); laugh=N.frames('2/laugh'); room=N.frames('2/room'); cats=N.frames('2/cats')
    k0=len(room)//2; ref=k0*P['room'] if k0 else 1; rm=np.array(N.mirror(room[max(k0,1)]))[:,:,:3]
    ca=np.array(cats[10])[...,3]>127; top=int(np.argmax(ca.mean(1)>.05)); y0=max(0,top-8); ry0=y0-12
    def padded(a,u,d): return np.concatenate([np.repeat(a[:1],u,0),a,np.repeat(a[-1:],d,0)])
    aud={}
    for kk in range(0,len(cats),2):
        aud[kk]=wide(padded(over(rm,np.array(cats[kk])),0,24)[ry0:ry0+(PH-y0)+24])
    room_=wide(padded(rm,8,8)[:y0+16])
    sc.palB=quant(np.concatenate([room_.reshape(-1,3)]+[a.reshape(-1,3) for a in list(aud.values())[::3]]),128)
    sc.bg=near(room_,sc.palB,6).tobytes()
    for kk,a in aud.items(): sc.extra[('audience',kk)]=near(a,sc.palB,6).tobytes()
    sc.wd=[0 if y<top else 256+round((y-top)*512/max(1,PH-top)) for y in range(PH)]
    D=V.dust_run()
    for r,(rx,ry,ri) in enumerate(((2.1,1.4,.75),(3.1,2.0,1.15),(4.2,2.6,1.6),(4.6,2.9,1.7))):
        gy,gx=np.mgrid[0:6,0:12]; gx=(gx-5.5)/K; gy=gy-2.5; rgb=np.zeros((6,12,3),np.uint8); rgb[:]=(160,130,140); rgb[np.hypot(gx,gy)<ri]=(60,34,40); sc.raw[('eye',r)]=(rgb,np.hypot(gx/rx,gy/ry)<1)
    F=[mike,laugh]; who=[(0,P['mike'],0,24),(180,5,1,10)]
    for s in range(0,600,STEP):
        o=dust(sc,c,D,2,s,(255,224,192),(90,35,40))
        for i,(first,every,anchor,ev) in enumerate(who):
            if i==1 and s<first: continue
            n=len(F[i]); k=min(n-1,((s-first)//ev*ev)//every) if s>first else 0
            g=sc.cut((i,k),i,F[i][k],same=200)
            if not g: continue
            a=c.path[s,anchor]; b=c.path[first+k*every,anchor]; dx=int(a[0]-b[0]+8)>>4; dy=int(a[1]-b[1]+8)>>4
            if abs(dx)>90 or abs(dy)>90: dx=dy=0
            o.append((g[0],g[1]+round(dx*K),g[2]+dy))
        if 198<s<300 or s>552:
            for i in range(14):
                t=(s*32//60+i*64//14)&63
                if t<58:
                    p=c.project(s,(487-9*t+V.wave_(i*379,192))/64,(295+5*t+V.wave_(i*717+s*3,64))/64,(320-4*t)/64)
                    if p and 4<p[0]<316 and 4<p[1]<236: o.append((('eye',0 if t<16 else 1 if t<32 else 2 if t<46 else 3),round(p[0]*K-6)&~1,int(p[1])-3))
        rdx=max(-24,min(24,int(c.path[s,2,0]-c.path[ref,2,0])>>4)); rdy=max(-8,min(8,int(c.path[s,2,1]-c.path[ref,2,1])>>4))
        kk=0 if s<2 else min((s-2)//P['crowd'],len(cats)-1); r2=min(599,2+kk*P['crowd']); dx=max(-4,min(4,int(c.path[s,2,0]-c.path[r2,2,0])>>4)); up=int(c.path[s,2,1]-c.path[r2,2,1])>>4
        if 192<s<234 or s>552: up+=abs(int(16384*math.sin((s*2253//60)*2*math.pi/1024))>>12)
        up=max(-12,min(12,up)); kk&=~1
        sc.pics.append(([(y0,BW,(8-rdy)*BW-round(rdx*K),0),(PH-y0,BW,(12-up)*BW,round(dx*K),('audience',kk))],o))
    bar(0,sc); return sc

# ---------------------------------------------------------------- BATTLE
def battle():
    say('BATTLE'); sc=Scene(); c=V.Cut('3')
    F=[N.frames(f'3/k{i}') for i in range(6)]+[N.frames('3/k6')]+[N.frames(f'3/p{i}') for i in range(4)]
    back=N.frames('3/back'); pit=N.frames('3/pit'); fire=N.frames('3/fire')
    B=[np.array(N.mirror(back[max(k,1)]))[:,:,:3] for k in range(len(back))]
    BP=448; Y0=12; Y1=168                        # a narrower backdrop: there is less of it to read from the disc
    def padded(a,u,d): return np.concatenate([np.repeat(a[:1],u,0),a,np.repeat(a[-1:],d,0)])
    def narrow(a): return wide(a)[:,16:16+BP]
    bk={}
    for k in range(0,6): bk[k]=narrow(padded(B[min(len(B)-1,k*2)],0,8))[Y0-8:Y1+10]
    pk={}
    for s in range(0,600,STEP):
        kk=0 if s<1 else min((s-1)//P['pit'],len(pit)-1); kk=kk//5*5
        if kk not in pk:
            t=min(599,1+kk*P['pit']); pk[kk]=narrow(padded(over(B[min(len(B)-1,t//50)],np.array(pit[kk])),0,24))[Y1-8:PH+10]
    black=np.zeros((1,BP,3),np.uint8)
    sc.palB=quant(np.concatenate([np.zeros((4000,3),np.uint8)]+[a.reshape(-1,3) for a in bk.values()]+[a.reshape(-1,3) for a in list(pk.values())[::3]]),128)
    sc.bg=near(black,sc.palB).tobytes()
    for k,a in bk.items(): sc.extra[('back',k)]=near(a,sc.palB,6).tobytes()
    for k,a in pk.items(): sc.extra[('pit',k)]=near(a,sc.palB,6).tobytes()
    sc.wd=[0]*240
    # the fire: the Dreamcast adds its light to the backdrop
    under=B[min(2,len(B)-1)].astype(np.float32); fires=[]
    for f in fire:
        f=np.array(f); light=f[...,:3]*(f[...,3:4]/255.); col=np.clip(under+light,0,255); v=light.max(2)
        mask=(v>70)&((v>150)|(np.indices((PH,PW)).sum(0)%2==0)); fires.append(np.concatenate([col,np.where(mask[...,None],255,0)],2).astype(np.uint8))
    D=V.dust_run()
    who=[(i%6,P['kittens']) for i in range(7)]+[(i,P['players']) for i in range(4)]
    STR=[(188,166,188),(138,112,142),(196,156,92),(146,108,70)]
    def strings(u):
        """the kittens' tails and the strings across the hall, one picture each, in pieces so that empty room costs little"""
        s=u*16; path=c.path; im=Image.new('RGB',(384,PH)); on=Image.new('1',(384,PH)); a=ImageDraw.Draw(im); b=ImageDraw.Draw(on)
        def line(p,q,col,wd=1): p=(p[0]*K,p[1]); q=(q[0]*K,q[1]); a.line([p,q],fill=col,width=wd); b.line([p,q],fill=1,width=wd)
        pt=lambda v:(float(v[0])/16,float(v[1])/16)
        for i in range(7):
            p0,p1,p2=(path[s,20+i*3+q,:2].astype(float) for q in range(3)); last=pt(p0)
            for k in range(1,7):
                m=(6-k)/6; o_=k/6; p=pt(p0*m*m+p1*2*m*o_+p2*o_*o_); line(last,p,STR[2] if i==0 else STR[0],2 if i==0 else 1); last=p
            if path[s,20+i*3,2]>300 and not i&1:
                e=[path[s,q,:2].astype(float) for q in range(41,45)]; q=i*171/1024; line(pt(e[0]+(e[2]-e[0])*q),pt(e[1]+(e[3]-e[1])*q),STR[1])
        rgb=np.array(im); m=np.array(on); out=[]
        for y in range(0,PH,56):
            for x in range(0,384,64):
                mm=m[y:y+56,x:x+64]
                if not mm.any(): continue
                ys,xs=np.where(mm); x0=xs.min()&~1; y0=ys.min(); key=('string',u,x,y); sc.raw[key]=(rgb[y+y0:y+ys.max()+1,x+x0:x+xs.max()+1],mm[y0:ys.max()+1,x0:xs.max()+1]); out.append((key,int(x+x0),int(y+y0)))
        return out
    way=lambda s,r:(int(c.path[s,11,0]-c.path[r,11,0])>>4,int(c.path[s,11,1]-c.path[r,11,1])>>4)
    cl=lambda v,m:max(-m,min(m,v)); ST={}
    for s in range(0,600,STEP):
        f=(s>>2)%len(fire); o=[]
        g=sc.cut(('fire',f),'fire',fires[f],same=60)
        if g: dx,dy=way(s,min(599,100+f*4)); o.append((g[0],(g[1]+round(dx*K))&~1,g[2]+dy))
        o+=dust(sc,c,D,3,s,(255,200,150),(120,40,90))
        u=s>>4
        if u not in ST: ST[u]=strings(u)
        o+=ST[u]
        for i in range(10,-1,-1):
            first,every=who[i]; n=len(F[i]); k=min(n-1,((s-first)//30*30)//every) if s>first else 0
            g=sc.cut((i,k),i,F[i][k],same=250)
            if not g: continue
            a=c.path[s,i]; b=c.path[first+k*every,i]; dx=int(a[0]-b[0]+8)>>4; dy=int(a[1]-b[1]+8)>>4
            if abs(dx)>90 or abs(dy)>90: dx=dy=0
            o.append((g[0],g[1]+round(dx*K),g[2]+dy))
        k=min(s//100,5); r=k*100 if k else 1; bx,by=way(s,r)
        kk=0 if s<1 else min((s-1)//P['pit'],len(pit)-1); kk=kk//5*5; r2=min(599,1+kk*P['pit']); dx,_=way(s,r2); hop=abs(int(16384*math.sin((s*2048//60)*2*math.pi/1024))>>12)
        sc.pics.append(([(Y0,0,-48,0),(Y1-Y0,BP,(8-cl(by,8))*BP-16-round(cl(bx,24)*K),0,('back',k)),(PH-Y1,BP,(8-min(8,hop))*BP-16-round(cl(dx,24)*K),0,('pit',kk))],o))
    bar(0,sc); return sc

# ---------------------------------------------------------------- the title and result pages, and the letters for the result's numbers
NAME='PHILIPS CD-I'; VERSION='2'
INK=[(240,232,224),(255,208,56),(232,112,144),(148,136,152),(96,224,144)]; WHITE,YELLOW,PINK,GREY,GREEN=range(5)
def letters(text):
    """text in the console's letters, 10 points wide and 8 lines: where it is inked"""
    o=np.zeros((8,8*len(text)),bool)
    for n,ch in enumerate(text):
        if ch!=' ': o[:,n*8:n*8+8]=V.M.FONT[ord(ch)-32]
    return o[:,(np.arange(10*len(text))*8)//10]
def shaded(m):
    """the letters with their dark edge below to the right -> (ink, edge)"""
    ink=np.zeros((m.shape[0]+1,m.shape[1]+2),bool); ink[:-1,:-2]=m; edge=np.zeros_like(ink); edge[1:,2:]=m; return ink,edge&~ink
def write(a,col,row,text,c):
    ink,edge=shaded(letters(text)); x=col*10-8; y=row*8; h,w=ink.shape; q=a[y:y+h,x:x+w]; q[edge]=(16,8,16); q[ink]=INK[c]
def page(n):
    f=np.array(np.fromfile(f'{N.CUT}/page{n+4}.rgba','u1').reshape(PH,PW,4))[:,:,:3]
    f[:,:LEFT+8]=f[:,LEFT+8:LEFT+9]; f[:,LEFT+312:]=f[:,LEFT+311:LEFT+312]
    a=np.array(Image.fromarray(f[:,LEFT:LEFT+320]).resize((384,PH),Image.BICUBIC))
    mid=lambda row,text,c:write(a,(40-len(text))//2,row,text,c)
    if n==0:
        mid(5,'EMULATION BENCHMARKS',WHITE); mid(24,NAME,WHITE); mid(26,'YOU ARE BEING MEASURED',PINK); write(a,2,28,'VERSION '+VERSION,GREY)
    else:
        a[26:232,46:338]=(224,112,140); a[28:230,48:336]=(26,10,18)
        mid(5,'YOU HAVE BEEN MEASURED',YELLOW); write(a,9,7,'SCENE',GREY); write(a,17,7,'GAME FPS',GREY); write(a,27,7,'LOWEST',GREY)
        for p,nm in enumerate(('FLIGHT','RACE','CROWD','BATTLE')): write(a,9,9+2*p,nm,WHITE)
        mid(17,'THAT IS ALL OF YOU.',YELLOW); write(a,6,19,'FULL SPEED',GREY); write(a,25,19,'SECONDS',GREY)
        write(a,6,21,'YOUR SPEED',GREY); write(a,25,21,'/ SECONDS',YELLOW); write(a,8,23,'SAME RUN CHECK',GREY); mid(27,NAME+', VERSION '+VERSION,GREY)
    sc=Scene(); sc.pal=quant(np.concatenate([a.reshape(-1,3)]+[np.tile(np.array(INK,np.uint8),(400,1))]),128)
    sc.data=near(a,sc.pal,4 if n==0 else 0).tobytes()
    sc.palA=np.zeros((128,3),int); sc.palA[0]=(252,0,252); sc.palA[1:6]=INK; sc.palA[6]=(16,8,16)
    return sc
def glyph(text,c):
    ink,edge=shaded(letters(text)); ix=np.where(ink,c+1,6).astype(np.uint8); return enc(ix,ink|edge)
GLYPHS='0123456789ABCDEF.'
def glyphs():
    return [glyph(ch,c) for c in (WHITE,YELLOW,GREEN,PINK) for ch in GLYPHS]+[glyph('AS IT SHOULD BE',GREEN),glyph('NOT AS IT SHOULD BE',PINK)]

# ---------------------------------------------------------------- the disc's plan
class Ring:
    """places in a part of the memory, each taken from a sector until another"""
    def __init__(s,lo,hi): s.lo,s.hi=lo,hi; s.live=[]
    def take(s,n,now,high=False):
        """the first free place of n bytes at sector now (high: the last one); None: nothing free"""
        s.live=[v for v in s.live if v[2]>now]; at=s.lo
        if high:
            at=s.hi-n
            for a,e,_ in sorted(s.live,reverse=True):
                if e<=at: break
                at=min(at,a-n)
            return at if at>=s.lo else None
        for a,e,_ in sorted(s.live):
            if at+n<=a: break
            at=max(at,e)
        return at if at+n<=s.hi else None
    def mark(s,at,n,until): s.live.append((at,at+n,until))
    def next_free(s,now): return min(v[2] for v in s.live if v[2]>now)

def plan(chunks,sectors):
    """chunks: dicts (data, need, free, ring). They are sent in the order they are needed, each as early as there is room. Sets 'at' in each; returns the data sectors"""
    out=[b'' for _ in range(sectors)]; segs=[[] for _ in range(sectors)]; room=[2040]*sectors; cur=16; worst=10**9
    def skip(i): return i%AUDIO_EVERY==0
    for c in sorted(chunks,key=lambda c:(c['need'],c['free'])):
        n=len(c['data']); ring=c['ring']
        while True:
            at=ring.take(n,cur,c.get('high',False))
            if at is not None: break
            cur=max(cur+1,ring.next_free(cur))
        ring.mark(at,n,c['free']); c['at']=at; done=0
        while done<n:
            while skip(cur) or room[cur]<12: cur+=1
            m=min(n-done,room[cur]-8)&~3; segs[cur].append(BE('IHH',at+done,m//4,0)+c['data'][done:done+m]); room[cur]-=8+m; done+=m
        worst=min(worst,c['need']-cur)
        assert cur<c['need'],('the disc is too slow here',c['name'],cur,c['need'])
    say(f'    disc: the closest thing arrives {worst} sectors before it is needed')
    return [b''.join(s)+BE('I',0) for s in segs]

def main(O,names=('flight','race','crowd','battle')):
    P_=V.P if hasattr(V,'P') else None
    CUT=N.cut(P); N.CUT=V.CUT=CUT; os.makedirs(O,exist_ok=True)
    start={'title':0,'flight':4.0,'race':14.5,'crowd':25.0,'battle':35.5,'result':46.0}
    MAKE={'battle':battle,'crowd':crowd,'flight':flight,'race':race}; scenes=[]; t=4.0
    for name in names:
        sc=MAKE[name](); sc.encode(); sc.name=name; sc.start=int(t*RATE)+16; scenes.append(sc); t+=10.5
    END=int((t+4)*RATE)+16; chunks=[]; ringA=Ring(*A_RING); ringB=Ring(*B_RING)
    when=lambda sc,n: sc.start+n*RATE*STEP//60
    for sc in scenes:
        use={}
        for n,(bands,o) in enumerate(sc.pics):
            for key,x,y in o: use.setdefault(key,[n,n])[1]=n
        sc.chunk={}
        for key,(a,b) in use.items():
            if key not in sc.things:
                rgb,m=sc.raw[key]; sc.things[key]=[(enc(near(rgb,sc.palA[1:])+1,m),0,0)]
            data=b''.join(p[0] for p in sc.things[key]); c=dict(name=(sc.name,key),data=data,need=when(sc,a)-2 if not isinstance(key[0],str) or key[0] in ('bar','string') else sc.start-2,free=when(sc,b)+LATE if not isinstance(key[0],str) or key[0] in ('bar','string') else when(sc,PICS)+LATE,ring=ringA); sc.chunk[key]=c; chunks.append(c)
        use={}
        for n,(bands,o) in enumerate(sc.pics):
            for b in bands:
                if len(b)>4: use.setdefault(b[4],[n,n])[1]=n
        sc.extrac={}
        for key,(a,b) in use.items():
            d=sc.extra[key]; e=dict(name=(sc.name,key),data=d+b'\0'*(-len(d)%4),need=when(sc,a)-2,free=when(sc,b)+LATE,ring=ringB); sc.extrac[key]=e; chunks.append(e)
        say(f'  {sc.name}: {len(sc.extrac)} more background pictures, {sum(len(e["data"]) for e in sc.extrac.values())//1024} KB')
        sc.bgc=dict(name=(sc.name,'background'),data=sc.bg+b'\0'*(-len(sc.bg)%4),need=sc.start-2,free=when(sc,PICS)+LATE,ring=ringB); chunks.append(sc.bgc)
        assert len(sc.bg)<=(B_RING[1]-B_RING[0])//2,len(sc.bg)
        say(f'  {sc.name}: background {len(sc.bg)//1024} KB, figures {sum(len(c["data"]) for c in sc.chunk.values())//1024} KB (strings {sum(len(c["data"]) for k,c in sc.chunk.items() if k[0]=='string')//1024}) in {len(sc.chunk)} pictures')
    say('  pages'); title,result=page(0),page(1)
    for sc,need,free,nm in ((title,100,scenes[0].start+LATE,'title'),(result,scenes[0].start+42*RATE,END+RATE*600,'result')):
        sc.bgc=dict(high=nm=='title',name=(nm,'page'),data=sc.data,need=need,free=free,ring=ringB); chunks.append(sc.bgc)
    data=plan(chunks,END)
    # ---- the film: in the start program. For each picture: its lines and its sprites
    film=b''; head=[]
    for sc in scenes:
        offs=[]
        for bands,o in sc.pics:
            offs.append(len(film)); items=[]
            for key,x,y in o:
                at=sc.chunk[key]['at']
                for d,dx,dy in sc.things[key]: items.append(BE('Ihh',at,(x+dx)&~1,y+dy)); at+=len(d)
            film+=BE('HH',len(bands),len(items))+b''.join(BE('HHIhh',b[0],b[1],(sc.extrac[b[4]] if len(b)>4 else sc.bgc)['at']+48+b[2],b[3],0) for b in bands)+b''.join(items)
        head.append((sc,offs))
    gat=[]
    for g in glyphs(): gat.append(len(film)); film+=g
    pals=b''.join(words(sc.palA)+words(sc.palB) for sc,_ in head)+b''.join(words(sc.palA)+words(sc.pal) for sc in (title,result))
    num=V.check_number(); say('  check number will be',num)
    open(O+'/film.bin','wb').write(film); open(O+'/pals.bin','wb').write(pals)
    open(O+'/data.h','w').write('/* made by make_cdi.py */\n'+f'#define SCENES {len(head)}\n#define PICS {PICS}\n#define END_SECTOR {END}\n'+f'#define TITLE_AT {title.bgc["at"]}\n#define RESULT_AT {result.bgc["at"]}\n#define RESULT_SECTOR {result.bgc["need"]}\n#define EXPECT_HI 0x{num[:4]}\n#define EXPECT_LO 0x{num[4:]}\n'+
      'static const long GLYPH_AT['+str(len(gat))+']={'+','.join(map(str,gat))+'};\n'+
      'static const long SCENE_AT[SCENES]={'+','.join(str(sc.start) for sc,_ in head)+'};\n'+
      'static const long FILM_AT[SCENES][PICS]={'+','.join('{'+','.join(map(str,offs))+'}' for _,offs in head)+'};\n'+
      'static const short WD[SCENES][240]={'+','.join('{'+','.join(map(str,sc.wd))+'}' for sc,_ in head)+'};\n')
    say('  sound'); snd=cdi_disc.sound(os.environ.get('MUSIC') or H+'/../consoles/32x/source/music.wav',(END-16)/RATE)
    disc=[]; a=0
    for i in range(END):
        if i<16: disc.append(('n',b''))
        elif i%AUDIO_EVERY==0: disc.append(('a',snd[a:a+2304])); a+=2304
        else: disc.append(('d',data[i]))
    pickle_=__import__('pickle'); pickle_.dump(disc,open(O+'/disc.pkl','wb'))
    for f in ('console_cdi.c','start_cdi.s','link_cdi.ld','build_cdi.sh','cdi_disc.py','logic.h'): shutil.copy(E+'/'+f,O)
    say(f'  film {len(film)//1024} KB, disc {END} sectors')

if __name__=='__main__': main(os.path.abspath(sys.argv[1]),sys.argv[2:] or ('flight','race','crowd','battle'))
