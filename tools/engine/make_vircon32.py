"""make_vircon32.py : the part of make.py for Vircon32. The Dreamcast program itself draws the backdrops, grounds and every figure apart (the cutter of the Neo Geo CD, neocd_cut/),
at 480 x 360 in the middle of the console's 640 x 360. This file cuts them into tiles of 32 points and writes, for each of the 2400 steps, what is drawn where;
console_vircon32.c draws it, 60 new pictures a second. The placing of everything is that of make_vsmile.py."""
import os,sys,math,json,shutil,subprocess,tempfile,numpy as np
from PIL import Image, ImageDraw
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E=H+'/engine'; sys.path[:0]=[H,E]
import make as M, make_neocd as N, make_vsmile as V
K=1.5                       # the console's picture against the 320 x 240 the placing numbers were made for
SW,SH,BAR=480,360,80        # the picture, and the black at each side of it
PAD=12; TILE=32
def setup():
    N.DEFS=['-DSX=.75f','-DOFF=0','-DSH=360','-DPW=672']; N.PW,N.PH=672,360; V.PH=360
PW,PH,LEFT=672,360,N.LEFT
def say(*a): print(*a,flush=True)
def frames(p): return N.frames(p)
def layer_pic(f):
    pic=np.zeros((PH+2*PAD,PW,4),np.uint8); pic[PAD:PAD+PH]=f; pic[:PAD]=f[0]; pic[PAD+PH:]=f[-1]; return pic
def mirror(f):
    f=np.array(f); l,h=LEFT+12,LEFT+SW-12; f[:,:l]=f[:,l:2*l][:,::-1]; f[:,h:]=f[:,2*h-PW:h][:,::-1]; f[...,3]=255; return f
def clean(a):
    a=np.array(a); a[a[...,3]<8]=0; return a

# ---------------------------------------------------------------- the tiles, each kept once
class Tiles:
    def __init__(s): s.known={}; s.list=[]
    def put(s,t):
        """t: TILE x TILE x 4 -> number of the tile, or -1 if nothing is in it"""
        on=t[...,3]>0
        if not on.any(): return -1
        k=t.tobytes(); i=s.known.get(k)
        if i is None:
            ys=np.where(on.any(1))[0]; xs=np.where(on.any(0))[0]; i=s.known[k]=len(s.list)
            s.list.append((t[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1].copy(),int(xs[0]),int(ys[0])))
        return i
T=Tiles()
def cut(img,x,y):
    """img: h x w x 4 whose point 0,0 belongs at x,y of the picture -> list of (tile, x, y)"""
    on=img[...,3]>0
    if not on.any(): return []
    ys=np.where(on.any(1))[0]; xs=np.where(on.any(0))[0]; y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
    c=img[y0:y1,x0:x1]; out=[]
    for r in range(0,y1-y0,TILE):
        for q in range(0,x1-x0,TILE):
            t=np.zeros((TILE,TILE,4),np.uint8); p=c[r:r+TILE,q:q+TILE]; t[:p.shape[0],:p.shape[1]]=p; i=T.put(t)
            if i>=0: out.append((i,int(x+x0+q),int(y+y0+r)))
    return out
def seen_on(l): return [(t,a,b) for t,a,b in l if BAR*-1-TILE<a<SW+BAR and -TILE<b<SH]

class Figure:
    """the pictures of one figure, cut when first needed; a picture that looks like the one before is that one again"""
    def __init__(s,a,same=14): s.a,s.same=a,same; s.got={}; s.last=None
    def get(s,k):
        if k not in s.got:
            f=clean(s.a[k]); f[:,:LEFT-36]=0; f[:,LEFT+SW+36:]=0; on=f[...,3]>0
            if not on.any(): s.got[k]=[]; return []
            ys,xs=np.where(on); b=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1); c=f[b[1]:b[3],b[0]:b[2]].astype(np.float32)
            if s.last and s.last[0].shape==c.shape and ((s.last[0]-c)**2).mean()<s.same: o,ob,l=s.last; s.got[k]=[(t,x+b[0]-ob[0],y+b[1]-ob[1]) for t,x,y in l]
            else: l=cut(f,-LEFT,0); s.got[k]=l; s.last=(c,b,l)
        return s.got[k]
def moved(l,dx,dy): return [(t,x+dx,y+dy) for t,x,y in l]

class Plate:
    """pictures of a layer as tiles; line PAD of a layer's picture is line 0 of the screen"""
    def __init__(s,pics,same=10):
        s.lists=[]; prev={}
        for f in pics:
            f=clean(f[:,LEFT-48:LEFT+SW+48]); h,w=f.shape[:2]; l=[]
            for r in range(0,h,TILE):
                for c in range(0,w,TILE):
                    t=np.zeros((TILE,TILE,4),np.uint8); p=f[r:r+TILE,c:c+TILE]; t[:p.shape[0],:p.shape[1]]=p; a=t.astype(np.float32); pv=prev.get((r,c))
                    if pv is not None and ((a-pv[0])**2).mean()<same: i=pv[1]
                    else: i=T.put(t); prev[(r,c)]=(a,i)
                    if i>=0: l.append((i,c-48,r-PAD))
            s.lists.append(l)
    def __getitem__(s,k): return s.lists[k]

SHEARS=[]   # whole pictures of a layer that is bent line by line: (picture, first line in the layer's picture)
def shear_plate(pics):
    out=[]; known={}
    for f in pics:
        f=clean(f[:,LEFT-90:LEFT+SW+90]); ys=np.where((f[...,3]>0).any(1))[0]
        y0,y1=(int(ys[0]),int(ys[-1])+1) if len(ys) else (0,1); k=(y0,f[y0:y1].tobytes())
        if k not in known: known[k]=len(SHEARS); SHEARS.append((f[y0:y1].copy(),y0))
        out.append(known[k])
    return out

# ---------------------------------------------------------------- what is drawn at each step
# commands: ('s', list of (tile,x,y), dx, dy) ; ('h', shear picture, x, y, bend) ; ('l', segments) ; ('b', 1 light adds / 0 normal)
def S_(l,dx=0,dy=0): return ('s',l,int(dx),int(dy))

def dots(k):
    base=np.array([(255,208,160),(255,144,168),(255,224,192),(255,160,64)][k],float); bg=np.array([(150,55,80),(170,80,100),(90,35,40),(90,40,55)][k],float)
    gy,gx=np.mgrid[0:64,0:64]/4-8+.125; rr=np.hypot(gx,gy*1.29); out=[]
    for rad,f in ((2.1,.35),(1.5,.5),(1.05,.65)):
        big=np.zeros((64,64,4),np.float32); big[...,:3]=base*(1-f)+bg*f; big[rr<rad*.45,:3]=base*(1-f*.5)+bg*f*.5; big[...,3]=np.where(rr<rad,255,0)
        a=big.reshape(16,4,16,4,4).mean((1,3)); out.append(cut(clean(np.clip(a+.5,0,255).astype(np.uint8)),-8,-8))
    return out
def dust_pic(c,d,scene,step,D):
    o=[]
    for x,y,z,life in d[scene,step]:
        if life<=0: continue
        p=c.project(step,x/64,y/64,z/64)
        if not p or not (-12<p[0]<SW+12 and -12<p[1]<SH+12): continue
        k=(1 if life>60 else 2) if scene in (1,2) else 0 if life>80 else 1 if life>40 else 2
        o+=moved(D[k],int(p[0]),int(p[1]))
    return S_(o)

class Cut(V.Cut): pass
def figure(c,F,i,first,every,anchor,step,scene):
    n=len(F.a); k=0
    if step>first: k=min(n-1,(step-first)//every)
    if scene==0 and i<6 and step>=375 and first+k*every<375 and k+1<n: k+=1
    l=F.get(k)
    if not l: return S_([])
    a=c.path[step,anchor]; b=c.path[first+k*every,anchor]; dx=int(a[0]-b[0]+8)>>4; dy=int(a[1]-b[1]+8)>>4
    if abs(dx)>135 or abs(dy)>135: dx=dy=0
    return S_(l,dx,dy)

def flight(P,dust):
    say('FLIGHT'); c=Cut('0'); out=[]
    fr=[frames(f'0/h{i}') for i in range(6)]+[frames('0/screen')]
    land=[layer_pic(frames(f'0/land{k}')[0]) for k in range(30)]; skyp=layer_pic(mirror(frames('0/sky')[0]))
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
                sx=int(v[0]//v[2]); sy=int(v[1]//v[2]); wide=int(size*746*K/(v[2]*256))
                if sx<-36 or sx>SW+36 or sy<75 or sy>SH+75 or wide<7: continue
                o.append((z,v[2]<20,sx,sy,wide,kind,v[2]))
        return o
    Th=np.fromfile(f'{N.CUT}/things.rgba','u1').reshape(-1,PH,PW,4); imgs=[]
    for k in (0,2,4):
        on=Th[k][...,3]>110; ys,xs=np.where(on); imgs.append(Image.fromarray(np.array(Th[k][ys.min():ys.max()+1,xs.min():xs.max()+1])))
    hz=np.array((200,112,88),np.float32); FAR=N.FARTHEST*64
    behind=Image.new('RGBA',(PW,PH))
    for z,_,sx,sy,wide,kind,depth in sorted(seen(300),key=lambda v:-v[0]):
        if z<=FAR: continue
        im=imgs[kind]; hh=max(4,round(wide*im.height/im.width)); q=np.array(im.resize((wide,hh),Image.BOX)).astype(np.float32); q[...,:3]=q[...,:3]*.55+hz*.45
        if 0<=LEFT+sx-wide//2 and sy-hh>=0: behind.alpha_composite(Image.fromarray(q.astype(np.uint8),'RGBA'),(LEFT+sx-wide//2,sy-hh))
    far=Image.fromarray(np.array(frames('0/far')[0]),'RGBA'); far.alpha_composite(behind); far=clean(np.array(far)); far[:,:LEFT-60]=0; far[:,LEFT+SW+60:]=0
    shades={}
    def speaker(kind,wide,dist):
        im=imgs[kind]; w=min(96,max(7,wide)); w=w if w<24 else w//3*3 if w<48 else w//6*6; hh=max(4,round(w*im.height/im.width))
        if (kind,w,dist) not in shades:
            a=np.array(im.resize((w,hh),Image.BOX)).astype(np.float32); h=(.02,.22,.45)[dist]; a[...,:3]=a[...,:3]*(1-h)+hz*h; shades[(kind,w,dist)]=(cut(clean(a.astype(np.uint8)),0,0),w,hh)
        return shades[(kind,w,dist)]
    F=[Figure(a) for a in fr]; D=dots(0); farl=cut(far,-LEFT,0)
    lp=Plate(land); sp=Plate([skyp])
    ref=c.project(300,0,0,100)
    for s in range(600):
        near_=[]; dist_=[]
        for z,isnear,sx,sy,wide,kind,depth in sorted(seen(s),key=lambda v:-v[0]):
            if z>FAR: continue
            l,w,hh=speaker(kind,wide,0 if depth<45 else 1 if depth<75 else 2); x=sx-w//2; y=sy-hh
            if -60<x<SW and y<SH and y+hh>0: (near_ if isnear else dist_).extend(moved(l,x,y))
        o=[S_(sp[0],-V.wave_(s*1024//900,42),0)]
        t=s%60; k=(t+1)>>1; o.append(S_(lp[0 if k>=30 else k]))
        p=c.project(s,0,0,100)
        if p and ref: o.append(S_(farl,p[0]-ref[0],p[1]-ref[1]))
        o+=[S_(dist_),dust_pic(c,dust,0,s,D)]
        for i in range(6,-1,-1): o.append(figure(c,F[i],i,i,P['cats'] if i<6 else P['screen'],i if i<6 else 6,s,0))
        o.append(S_(near_)); out.append(o)
    return out,None

def race(P,dust):
    say('RACE'); c=Cut('1'); out=[]
    fr=[frames(f'1/t{i}') for i in range(6)]+[frames('1/screen'),frames('1/gate')]
    skyp=layer_pic(mirror(frames('1/sky')[0])); g=[layer_pic(frames(f'1/ground{k}')[0]) for k in range(15)]
    F=[Figure(a) for a in fr]; D=dots(1)
    a=frames('1/ground0')[0][...,3]>127; top=int(np.argmax(a[:,LEFT+165:LEFT+315].any(1)))
    bend=[0 if y<top else min(256,round((y-top+3)*256/(PH-top))) for y in range(PH)]
    gp=shear_plate(g); sp=Plate([skyp])
    ref=c.project(40,0,0,-6)[0]
    who=[(i,i%3,P['cars']) for i in range(6)]+[(6,5,P['screen']),(7,11,P['screen'])]
    for s in range(600):
        r=(s*11//15)%15; p=c.project(s,0,0,-6); off=V.clip(int(p[0]-ref),72) if p else 0
        o=[S_(sp[0],-V.wave_(s*1024//700,36),0),('h',gp[r],0,0,off),dust_pic(c,dust,1,s,D)]
        # the screen on its wire stands behind everything; the towers of cars and the finish line go from far to near
        for i in [6]+sorted((0,1,2,3,4,5,7),key=lambda i:c.path[s,i,2]): o.append(figure(c,F[i],i,who[i][1],who[i][2],i,s,1))
        puffs=[]
        for i in (0,1):
            x=c.path[s,i,0]/16; y=c.path[s,i,1]/16
            for k in range(5):
                q=(s/60*1.7+k*.2+i*.1)%1; puffs+=moved(D[2 if q>.66 else 1],int(x+math.sin(k*2.3+i)*12*q-12),int(y-6+q*45-12))
        o.append(S_(puffs)); out.append(o)
    return out,bend

def crowd(P,dust):
    say('CROWD'); c=Cut('2'); out=[]
    mike=frames('2/com'); laugh=frames('2/laugh')
    room=frames('2/room'); rm=[layer_pic(mirror(room[max(k,1)])) for k in range(len(room))]; cats=frames('2/cats'); cp=[layer_pic(cats[k]) for k in range(len(cats))]
    F=[Figure(mike),Figure(laugh)]; D=dots(2)
    eyes=[]
    for rx,ry,ri in ((2.1,1.4,.75),(3.1,2.0,1.15),(4.2,2.6,1.6),(4.6,2.9,1.7)):
        k_=1.1
        gy,gx=np.mgrid[0:96,0:96]/4-12+.125; a=np.zeros((96,96,4),np.float32); a[...,:3]=(160,130,140); a[np.hypot(gx,gy)<ri*k_,:3]=(60,34,40); a[...,3]=np.where(np.hypot(gx/(rx*k_),gy/(ry*k_))<1,185,0)
        eyes.append(cut(clean(np.clip(a.reshape(24,4,24,4,4).mean((1,3))+.5,0,255).astype(np.uint8)),-12,-12))
    ca=cats[10][...,3]>127; top=int(np.argmax(ca.mean(1)>.05))
    bend=[0 if y<top else 256+round((y-top)*512/max(1,PH-top)) for y in range(PH)]
    bg=Plate(rm,same=3); fg=shear_plate(cp)
    for s in range(600):
        k=min(s//P['room'],len(rm)-1); r=k*P['room'] if k else 1; rdx=int(c.path[s,2,0]-c.path[r,2,0])>>4; rdy=int(c.path[s,2,1]-c.path[r,2,1])>>4
        kk=0 if s<2 else min((s-2)//P['crowd'],len(cp)-1); r2=min(599,2+kk*P['crowd']); dx=V.clip(int(c.path[s,2,0]-c.path[r2,2,0])>>4,6); up=int(c.path[s,2,1]-c.path[r2,2,1])>>4
        if 192<s<234 or s>552: up+=abs((int(16384*math.sin((s*2253//60)*2*math.pi/1024))*3//2)>>12)
        o=[S_(bg[k],V.clip(rdx,36),V.clip(rdy,12)),('h',fg[kk],0,up,dx),dust_pic(c,dust,2,s,D)]
        o+=[figure(c,F[0],0,0,P['mike'],0,s,2),figure(c,F[1],1,180,5,1,s,2)]
        e=[]
        if 198<s<300 or s>552:
            for i in range(14):
                t=(s*32//60+i*64//14)&63
                if t<58:
                    p=c.project(s,(487-9*t+V.wave_(i*379,192))/64,(295+5*t+V.wave_(i*717+s*3,64))/64,(320-4*t)/64)
                    if p: e+=moved(eyes[0 if t<16 else 1 if t<32 else 2 if t<46 else 3],int(p[0]),int(p[1]))
        o.append(S_(e)); out.append(o)
    return out,bend

STR=[(188,166,188),(138,112,142),(196,156,92),(146,108,70)]
def strings(path,s):
    """the strings as the Dreamcast places them: (x, y, length, angle, width, colour)"""
    seg=[]
    def line(p,q,col,wide):
        dx,dy=q[0]-p[0],q[1]-p[1]; n=math.hypot(dx,dy)
        if n<.5: return
        a=math.atan2(dy,dx); seg.append((p[0]+math.sin(a)*wide/2,p[1]-math.cos(a)*wide/2,n+.6,a%(2*math.pi),wide,col))
    pt=lambda v:(float(v[0])/16,float(v[1])/16)
    for i in range(7):
        p0,p1,p2=(path[s,20+i*3+q,:2].astype(float) for q in range(3)); last=pt(p0)
        for k in range(1,7):
            m=(6-k)/6; o_=k/6; p=pt(p0*m*m+p1*2*m*o_+p2*o_*o_); line(last,p,STR[2] if i==0 else STR[0],2 if i==0 else 1); last=p
        if path[s,20+i*3,2]>300 and not i&1:
            e=[path[s,q,:2].astype(float) for q in range(41,45)]; q=i*171/1024; line(pt(e[0]+(e[2]-e[0])*q),pt(e[1]+(e[3]-e[1])*q),STR[1],1)
    return seg

def battle(P,dust):
    say('BATTLE'); c=Cut('3'); out=[]
    fr=[frames(f'3/k{i}') for i in range(7)]+[frames(f'3/p{i}') for i in range(4)]
    back=frames('3/back'); l=[layer_pic(mirror(back[max(k,1)])) for k in range(len(back))]; pit=frames('3/pit'); l2=[layer_pic(pit[k]) for k in range(len(pit))]
    fire=[clean(f) for f in frames('3/fire')]
    for f in fire: f[:,:LEFT]=0; f[:,LEFT+SW:]=0
    F=[Figure(a) for a in fr]; D=dots(3); FF=Figure(np.stack(fire),same=6)
    bg=Plate(l,same=14); fg=Plate(l2)
    who=[(i%6,P['kittens']) for i in range(7)]+[(i,P['players']) for i in range(4)]
    way=lambda s,r:(int(c.path[s,11,0]-c.path[r,11,0])>>4,int(c.path[s,11,1]-c.path[r,11,1])>>4)
    for s in range(600):
        k=min(s//50,len(l)-1); r=k*50 if k else 1
        kk=0 if s<1 else min((s-1)//P['pit'],len(l2)-1); r2=min(599,1+kk*P['pit']); hop=abs((int(16384*math.sin((s*2048//60)*2*math.pi/1024))*3//2)>>12)
        dx,dy=way(s,r2); bx,by=way(s,r); f=(s>>2)%len(fire)
        o=[S_(bg[k],V.clip(bx,36),V.clip(by,12)),S_(fg[kk],V.clip(dx,36),min(12,hop)),('b',1),S_(FF.get(f),*way(s,min(599,100+f*4))),('b',0),dust_pic(c,dust,3,s,D),('l',strings(c.path,s))]
        for i in range(10,-1,-1): o.append(figure(c,F[i],i,who[i][0],who[i][1],i,s,3))
        out.append(o)
    return out,None

def pages():
    out=[]
    for n in (0,1):
        a=np.array(np.fromfile(f'{N.CUT}/page{n+4}.rgba','u1').reshape(PH,PW,4)); a[...,3]=255; a=a[:,LEFT:LEFT+SW].copy(); a[:,:12]=a[:,12:13]; a[:,SW-12:]=a[:,SW-13:SW-12]
        if n==1: a[39:348,57:423,:3]=(224,112,140); a[42:345,60:420,:3]=(26,10,18)
        out.append(cut(a,0,0))
    return out

# ---------------------------------------------------------------- the cartridge
def pack(items):
    """items: pictures (h x w x 4). Rows of 1024 points, the tallest first -> textures, and (texture, x, y) of each"""
    order=sorted(range(len(items)),key=lambda i:(-items[i].shape[0],-items[i].shape[1],i)); tex=[]; at=[None]*len(items); x=y=rowh=0; count=0
    for i in order:
        h,w=items[i].shape[:2]; assert w<=1024 and h<=1024
        if not tex or x+w>1024: x=0; y+=rowh; rowh=0
        if not tex or y+h>1024 or count>=3900: tex.append(np.zeros((1024,1024,4),np.uint8)); x=y=rowh=0; count=0
        tex[-1][y:y+h,x:x+w]=items[i]; at[i]=(len(tex)-1,x,y); x+=w; rowh=max(rowh,h); count+=1
    return tex,at
def font():
    """a sheet of the 64 letters, 8 x 8 each, white"""
    a=np.zeros((40,128,4),np.uint8); a[32:40,:8]=255
    for i in range(64):
        g=M.FONT[i]; a[i//16*8:i//16*8+8,i%16*8:i%16*8+8][g]=255
    return a
def check_number(): return V.check_number()
def wavs(L,W):
    w=os.environ.get('MUSIC') or next((p for p in (H+'/show/out/music.wav',H+'/../consoles/32x/source/music.wav') if os.path.exists(p)),None); assert w,'the recording is missing: MUSIC=music.wav'
    G=L['sound'].get('gain',[1.]*4)
    for i,(a,b) in enumerate(((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46),(46,50))):
        subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-af',f'atrim={a}:{b},asetpts=PTS-STARTPTS,volume={G[max(0,min(3,i-1))]},apad,atrim=0:{b-a}','-ar','44100','-ac','2','-c:a','flac','-sample_fmt','s16','-map_metadata','-1','-fflags','+bitexact',f'{W}/s{i}.flac'],check=True)

def main(L,limits,O,draft):
    setup(); O=os.path.abspath(O); P=L['every_figure']; src=O+'/src'; shutil.rmtree(src,ignore_errors=True); os.makedirs(src)
    N.CUT=N.cut(P); V.CUT=N.CUT; dust=V.dust_run()
    scenes=[f(P,dust) for f in (flight,race,crowd,battle)]; pg=pages()
    say('tiles:',len(T.list),' bent pictures:',len(SHEARS))
    items=[font()]+[p for p,_ in SHEARS]+[t[0] for t in T.list]; tex,at=pack(items); ns=len(SHEARS)
    say('textures:',len(tex)); assert len(tex)<=256
    # regions: every texture numbers its tiles from 0
    regions=[[] for _ in tex]; code=[0]*len(T.list)
    for i,(p,ox,oy) in enumerate(T.list):
        t,x,y=at[1+ns+i]; h,w=p.shape[:2]; code[i]=t<<16|len(regions[t]); regions[t].append((x,y,x+w-1,y+h-1,x-ox,y-oy))
    data=[]                                  # one long list of whole numbers
    def add(v): n=len(data); data.extend(v); return n
    xy=lambda x,y:((int(x)+4096)<<16)|(int(y)+4096)
    lists={}
    def list_at(l):
        k=tuple(l)
        if k not in lists: lists[k]=add([v for t,x,y in l for v in (code[t],xy(x,y))])
        return lists[k]
    sh=[add((at[1+i][0],at[1+i][1],at[1+i][2],p.shape[1],p.shape[0],y0)) for i,(p,y0) in enumerate(SHEARS)]
    most=0; points=0; segs={}
    def commands(o):
        nonlocal most,points
        c=[]; n=0; area=0
        for q in o:
            if q[0]=='s':
                l=[(t,x,y) for t,x,y in q[1] if -BAR-TILE<x+q[2]<SW+BAR and -TILE<y+q[3]<SH]
                if not l: continue
                c+=[0,list_at(l),len(l),xy(BAR+q[2],q[3])]; n+=len(l); area+=sum(T.list[t][0].shape[0]*T.list[t][0].shape[1] for t,_,_ in l)
            elif q[0]=='h': c+=[1,sh[q[1]],xy(BAR+q[2]-90,q[3]),q[4]]; p=SHEARS[q[1]][0]; n+=p.shape[0]; area+=p.shape[0]*p.shape[1]
            elif q[0]=='l':
                v=[]
                for x,y,ln,a,w,col in q[1]: v+=[xy(BAR*16+round(x*16),round(y*16)),round(ln*16),round(a*10000),round(w*16),0xA8<<24|col[2]<<16|col[1]<<8|col[0]]
                if v: c+=[2,add(v),len(v)//5,0]; n+=len(v)//5
            else: c+=[3,q[1],0,0]
        most=max(most,n); points=max(points,area); return c
    frame_at=[]; bends=[]
    for out,bend in scenes:
        t=[]
        for o in out: c=commands(o); t+=[add(c),len(c)//4]
        frame_at.append(add(t)); bends.append(add(bend or [0]*SH))
    page_at=[add((list_at(p),len(p))) for p in pg]
    reg_at=add([v for r in regions for v in [len(r)]+[x for q in r for x in q]])
    say(f'data: {len(data)*4/1048576:.1f} MB; up to {most} pieces and {points} points a picture')
    for i,t in enumerate(tex): Image.fromarray(t,'RGBA').save(f'{src}/t{i:03d}.png',compress_level=9)
    np.array(data,np.int64).astype('<u4').tofile(src+'/data.bin'); wavs(L,src)
    num=check_number()
    w=['0x%02X%02X%02X'%(c[2],c[1],c[0]) for c in N.WORDS]
    H_=[f'// data.h : made by make_vircon32.py from {os.path.basename(limits)} and the Dreamcast show, don\'t change it',
        f'embedded int[{len(data)}] D = "data.bin";',f'#define NTEX {len(tex)}',f'#define REG_AT {reg_at}',f'#define EXPECT 0x{num}',f'#define VERSION "{L.get("version",1)}"',f'#define CONSOLE "{L["name"].upper()}"',
        f'#define FONT_TEX {at[0][0]}',f'#define FONT_U {at[0][1]}',f'#define FONT_V {at[0][2]}']
    for i in range(4): H_+=[f'#define FRAMES{i} {frame_at[i]}',f'#define BEND{i} {bends[i]}']
    H_+=[f'#define PAGE{i} {page_at[i]}' for i in range(2)]+[f'#define WORD{i} (0xFF000000 | {v})' for i,v in enumerate(w)]
    open(src+'/data.h','w').write('\n'.join(H_)+'\n')
    for n in ('console_vircon32.c','build_vircon32.sh'): shutil.copy(E+'/'+n,src+'/'+n)
    open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT.v32] : makes the game from src/ (VT: the folder with the Vircon32 tools)\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_vircon32.sh "$O"\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(limits,O+'/limits.toml')
    json.dump(dict(name=L['name'],file=L.get('file'),group=L.get('group'),core=L.get('core'),check=num,every=L['show']['every'],version=L.get('version',1),music=0,camera='moves',tiles=len(T.list),textures=len(tex)),open(O+'/made.json','w'),indent=1)
    say(f"{L['name']}: check number will be {num}; {O}")
