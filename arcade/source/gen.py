# gen.py OUTDIR : draws all pictures, packs them for the board's picture chip (gfx.bin, 2 MB), makes the tables and maps for the program (assets.h, assets.bin) and the drums
import sys,re,subprocess,math,random
import numpy as np
from PIL import Image
from art import *
OUT=sys.argv[1]; GFX=np.zeros((0x200000//64,8,8),np.uint8) # 32768 cells of 64 bytes
H=["/* made by gen.py */"]; BIN=bytearray()
def data(n,b): 
    while len(BIN)&3: BIN.append(0)
    H.append(f"#define {n} (assets+{len(BIN)})\n#define {n}_n {len(b)}"); BIN.extend(b)
def w16(l): return np.array(list(l),dtype=">u2").tobytes()
def col(c):
    """12 bits of colour and 4 of light: the nearest that the board can show"""
    best=None
    for l in range(15,2,-1):
        k=l+2; q=[min(15,round(v/k)) for v in c[:3]]; e=sum((a*k-v)**2 for a,v in zip(q,c)); 
        if best is None or e<best[0]-2: best=(e,l<<12|q[0]<<8|q[1]<<4|q[2])
    return best[1]
PAL=[[0]*16 for _ in range(4*32)]
def pal(layer,i,p): # p: 15 colours; number 15 is always see-through
    PAL[layer*32+i]=([col(c) for c in p]+[0]*16)[:15]+[0]
def planes(a): # h x w (w a multiple of 8) of 4-bit numbers to bytes, 8 points are 4 bytes
    h,w=a.shape; b=a.reshape(h,w//8,8); return np.stack([np.packbits(b>>p&1,axis=2)[...,0] for p in range(4)],2).reshape(h,w//2).astype(np.uint8)
RAW=bytearray(b"\xff"*0x200000); used={}
def put8(code,a): p=planes(np.hstack([a,a])); RAW[code*64:code*64+64]=p.tobytes()
def put16(code,a): RAW[code*128:code*128+128]=planes(a).tobytes()
def put32(code,a): RAW[code*512:code*512+512]=planes(a).tobytes()
def see(a): return np.where(a==0,15,a-1).astype(np.uint8) # 0 was "nothing here"
n16=0x800; n32=0xC00
# ---- blocks of 16 by 16 for things in front: they lie in rows of 16, a thing is a rectangle in them
shelf=[0,0x800,0]
def thing(a):
    """a: h x w numbers, 0 is nothing. Returns the code and the size bits"""
    h,w=a.shape; H_,W_=-(-h//16),-(-w//16); b=np.zeros((H_*16,W_*16),np.uint8); b[H_*16-h:,:w]=a; a=see(b)
    if shelf[0]+W_>16: shelf[1]+=shelf[2]*16; shelf[0]=0; shelf[2]=0
    c=shelf[1]+shelf[0]; shelf[0]+=W_; shelf[2]=max(shelf[2],H_)
    for y in range(H_):
        for x in range(W_): put16(c+y*16+x,a[y*16:y*16+16,x*16:x*16+16])
    return c,(W_-1)<<8|(H_-1)<<12
def sizes(im,p,l): return [thing(quant(small(im,n,-(-n//16)*16),p)) for n in l]
def table(n,l): H.append(f"static const u16 {n}[][2]={{{','.join('{0x%x,0x%x}'%t for t in l)}}};")
SZ_=[8,12,16,24,32,40,48,64,80,96]
table("SHIP_",sum((sizes(ship(b),SHIP,[8,12,16,24,32,48,64,80]) for b in (24,0,-24)),[]))
table("CAR_",sizes(car(),CAR,SZ_)); table("TREE_",sizes(tree(),TREE,SZ_))
table("CRIT_",sum((sizes(critter(k),CRIT,[48,64,96]) for k in range(4)),[]))
table("ROBO_",sizes(robot(0),ROBO,[48,64,96])); table("CRYS_",sum((sizes(crystal(k),CRYS,[24]) for k in range(4)),[]))
def boom(k,n=48):
    g=np.random.default_rng(9); y,x=np.mgrid[0:n,0:n]-(n-1)/2; a=np.arctan2(y,x); r=np.hypot(x,y)/(n/2); e=(.35+.13*k)*(1+.13*np.sin(a*7+k)+.09*np.sin(a*13+2*k)); hole=max(0,k-2)*.17*(1+.3*np.sin(a*5+k)); v=(e-r)/e
    c=np.where((r<e)&(r>hole),np.clip(1+(1-v)*8+(k*1.1)+g.random((n,n))*1.5,1,14),0); return c.astype(np.uint8)
FIRE=[(0,0,0)]+[(255,255,240),(255,250,190),(255,240,130),(255,220,80),(255,190,50),(255,150,30),(250,110,20),(225,75,20),(190,50,20),(150,40,25),(110,40,35),(80,45,45),(60,50,55),(40,40,48),(20,20,28)]
table("BOOM_",[thing(boom(k)) for k in range(6)])
gy,gx=np.mgrid[0:16,0:16]-7.5; rr=np.hypot(gx,gy); table("SHOT_",[thing(np.where(rr<r*.45,1,np.where(rr<r*.7,3,np.where(rr<r*.9,5,np.where(rr<r,7,0)))).astype(np.uint8)) for r in (3.5,5,6.5,8)])
# ---- letters: 64 signs from space on, at their own codes
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
def letter(c): return np.array([[F[ord(c)-32][2+y]>>x&1 for x in range(8)] for y in range(8)],np.uint8)
for i in range(64):
    a=letter(chr(32+i)); put8(32+i,np.where(a>0,0,15).astype(np.uint8)); b=np.kron(a,np.ones((2,2),np.uint8))
    for k in range(4): put8(0x80+i*4+k,np.where(b[(k>>1)*8:(k>>1)*8+8,(k&1)*8:(k&1)*8+8]>0,0,15).astype(np.uint8))
def label(t):
    q=np.zeros((16,16*(-(-(len(t)*8+6)//16))),np.uint8); q[1:14,:len(t)*8+4]=2
    for i,ch in enumerate(t): l=letter(ch); q[4:12,2+i*8:10+i*8]=np.where(l>0,1,q[4:12,2+i*8:10+i*8])
    return q
table("NAME_",[thing(label(t)) for t in ("FLIGHT","RACE","CROWD","BATTLE")])
def bar(k): a=np.full((16,16),0,np.uint8); a[3:13]=2; a[5:11,:k]=3; return a
table("BAR_",[thing(bar(k)) for k in range(17)])
HUD=[rgb(x) for x in "000000 ffffff 101828 ffd040 50d0ff 90a0b0 405068 ff6050 60e080".split()]
# ---- thin pictures of 8 by 8: haze and rain
def cells8(a,start):
    M={}; m=np.zeros((a.shape[0]//8,a.shape[1]//8),int); n=start
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            t=a[y*8:y*8+8,x*8:x*8+8]; k=t.tobytes()
            if (t==15).all(): m[y,x]=32; continue
            if k not in M: M[k]=n; put8(n,t); n+=1
            m[y,x]=M[k]
    assert n<=0x1000,n; print("8x8 to",hex(n)); return m,n
fy,fx=np.mgrid[0:64,0:512]; v=6+4*np.sin(fx*2*np.pi/128+np.sin(fy/7))+3*np.sin(fx*2*np.pi/256*3+fy/5)-abs(fy-32)/4
haze=np.where((v>6.5)&(((fx+fy*2)&3)<np.clip((v-6.5)/2,0,2)),np.clip(9-v,0,9),15).astype(np.uint8); mh,n8=cells8(haze,0x200)
g=np.random.default_rng(3); rain=np.full((256,512),15,np.uint8)
for i in range(330):
    x,y,l=g.integers(0,512),g.integers(0,256),g.integers(5,14)
    for k in range(l): rain[(y+k*2)%256,(x-k)%512]=rain[(y+k*2+1)%256,(x-k)%512]=min(8,2+l//2-k//3)
mr,n8=cells8(rain,n8); HAZE=[(250-i*8,250-i*6,255-i*3) for i in range(15)]; RAIN=[(210-i*10,225-i*10,255-i*8) for i in range(15)]
# ---- pictures behind: each cell takes one of several palettes of 15 colours
def many(im,ts,npal,see_through=None):
    a=np.asarray(im.convert("RGB")).astype(float); h,w=a.shape[0]//ts,a.shape[1]//ts; c=a.reshape(h,ts,w,ts,3).swapaxes(1,2).reshape(h*w,-1,3); f=np.concatenate([c.mean(1),c.std(1)*.8,np.percentile(c,90,axis=1)*.5],1)
    r=np.random.default_rng(1); C=f[r.choice(len(f),npal,replace=False)]
    for _ in range(25):
        k=((f[:,None]-C[None])**2).sum(2).argmin(1)
        for i in range(npal):
            if (k==i).any(): C[i]=f[k==i].mean(0)
            else: C[i]=f[r.integers(len(f))]
    P=[]
    for i in range(npal):
        q=c[k==i].reshape(-1,3) if (k==i).any() else np.zeros((1,3)); s=Image.fromarray(q.astype(np.uint8)[None]).quantize(15,Image.MEDIANCUT,kmeans=2); p=np.array((s.getpalette()+[0]*48)[:45]).reshape(15,3); P.append(p.astype(float))
    # colours as the board has them, then the nearest with a little pattern
    def real(v): l=(v>>12)+2; return [(v>>8&15)*l,(v>>4&15)*l,(v&15)*l]
    P=[np.array([real(col(x)) for x in p],float) for p in P]; E=np.array([((c-p[((c[:,:,None]-p[None,None])**2).sum(3).argmin(2)])**2).sum((1,2)) for p in P]); k=E.argmin(0)
    by=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; d=np.tile(by,(ts//4,ts//4)).reshape(-1,1)*11; o=np.zeros((h,w,ts,ts),np.uint8)
    for i in range(h*w): o[i//w,i%w]=((c[i][:,None]+d[:,None]-P[k[i]][None])**2).sum(2).argmin(1).reshape(ts,ts)
    return o,k.reshape(h,w),[[tuple(x) for x in p] for p in P]
def backs(name,im,first,npal):
    """32 by 32"""
    global n32; o,k,P=many(im,32,npal); M={}; m=[]
    for i,p in enumerate(P): pal(3,first+i,p)
    for y in range(o.shape[0]):
        for x in range(o.shape[1]):
            b=o[y,x].tobytes()
            if b not in M: M[b]=n32; put32(n32,o[y,x]); n32+=1
            m+= [M[b],first+int(k[y,x])]
    print(name,"32x32 to",hex(n32)); assert n32<0xffd; data(name,w16(m)); H.append(f"#define {name}_w {o.shape[1]}\n#define {name}_h {o.shape[0]}")
def noise(w,h,cx,cy,seed):
    q=np.random.default_rng(seed).random((cy+1,cx)); q[cy]=q[0]; y,x=np.mgrid[0:h,0:w].astype(float); x=x*cx/w; y=y*cy/h; xi,yi=x.astype(int),y.astype(int); f=lambda t:t*t*(3-2*t); u,v=f(x-xi),f(y-yi); X=(xi+1)%cx
    return (q[yi,xi]*(1-u)+q[yi,X]*u)*(1-v)+(q[yi+1,xi]*(1-u)+q[yi+1,X]*u)*v
def fbm(w,h,cx,cy,seed,n=5): return sum(noise(w,h,cx<<i,cy<<i,seed+i)*.5**(i+1) for i in range(n))
def sky():
    W,HH=1024,160; y,x=np.mgrid[0:HH,0:W].astype(float); t=np.clip(y/130,0,1)[...,None]; im=(1-t)*np.array([30,70,170])+t*np.array([200,225,250]); c=np.clip((fbm(W,HH,6,3,11)-.47+.0006*(70-y))*4.2,0,1); li=np.clip(.75+(fbm(W,HH,6,3,11)-np.roll(np.roll(fbm(W,HH,6,3,11),6,0),4,1))*3.5,.55,1.1); im=im*(1-c[...,None])+(np.array([255,252,248])*li[...,None])*c[...,None]
    for base,amp,sd,cx,cc,sn in ((104,62,40,5,(126,146,192),1),(124,46,50,8,(88,108,146),1),(141,30,60,11,(48,80,80),0)):
        r=fbm(W,2,cx,1,sd,6)[0]; top=base-(r-.3)*amp*1.6; d=y-top[None]; q=fbm(W,HH,cx*4,6,sd+3,5); rid=np.abs(q-.48)*2; lx=(np.roll(q,-2,1)-np.roll(q,2,1))*9; f=np.clip(.92+lx-rid*.35,.45,1.3)[...,None]; m=np.array(cc)*f; k=np.clip((20-d*.8+(q-.5)*70-np.maximum(0,top[None]-base+38)*1.3)/7,0,1)[...,None]*sn; m=m*(1-k)+np.array([236,241,250])*np.clip(f*.35+.66,.6,1.05)*k; h=np.clip(d/90,0,.5)[...,None]; m=m*(1-h)+np.array([170,195,220])*h; im=np.where(d[...,None]>0,m,im)
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8))
def space():
    """a planet with rings over a nebula, larger than on the other consoles"""
    a=np.asarray(picture(3).convert('RGB').resize((608,480),Image.LANCZOS).crop((0,60,608,316))).astype(float); k=np.arange(96)[None,:,None]/96; b=a[:,:512].copy(); b[:,:96]=a[:,:96]*k+a[:,512:]*(1-k); return Image.fromarray(b.astype(np.uint8)) # its end goes over into its beginning
def city():
    W,HH=512,256; y,x=np.mgrid[0:HH,0:W].astype(float); t=np.clip(y/200,0,1)[...,None]; im=(1-t)*np.array([28,12,52])+t*np.array([250,110,50]); c=np.clip((fbm(W,HH,4,4,5)-.42)*3,0,1)[...,None]; im=im*(1-c*.65)+np.array([120,40,70])*c*.65; s=np.hypot(x-350,(y-120))/44; im=np.where((s<1)[...,None],np.array([255,225,140]),im+np.exp(-np.clip(s-1,0,9)*1.5)[...,None]*np.array([90,60,20]))
    g=np.random.default_rng(8)
    for layer,(cc,lo,hi) in enumerate((((88,44,84),80,150),((56,30,64),110,190),((26,18,40),150,215))):
        X=0
        while X<W:
            w=int(g.integers(18,46)); top=int(g.integers(lo,hi)); b=(x>=X)&(x<X+w)&(y>=top); f=.8+.4*((x-X)/w); im=np.where(b[...,None],np.array(cc)*f[...,None],im); win=b&(((x-X)%6)<3)&(((y-top)%9)<4)&(y>top+5)&(x>X+3)&(x<X+w-3); lit=np.random.default_rng(int(X)*7+layer).random((40,16))[np.clip(((y-top)//9).astype(int),0,39),np.clip(((x-X)//6).astype(int),0,15)]<.36; im=np.where((win&lit)[...,None],np.array([255,200,100])*(.45+.2*layer),im); X+=w+int(g.integers(0,5))
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8))
backs("SKY",sky(),0,9); backs("SPACE",space(),9,11); backs("CITY",city(),20,12)
# ---- the layer in the middle, 16 by 16
MID=[shelf[1]+shelf[2]*16+16]
def mids(name,im,first,npal,m0=None):
    """im: picture (own palettes) or (numbers, palette number)"""
    if isinstance(im,tuple): a,pn=im; h,w=a.shape[0]//16,a.shape[1]//16; o=see(a).reshape(h,16,w,16).swapaxes(1,2); k=np.full((h,w),pn)-first
    else:
        o,k,P=many(im,16,npal)
        for i,p in enumerate(P): pal(2,first+i,p)
    M={}; m=[]
    for y in range(o.shape[0]):
        for x in range(o.shape[1]):
            b=o[y,x].tobytes()
            if b not in M:
                if MID[0]==0x1fff: MID[0]+=1
                M[b]=MID[0]; put16(MID[0],o[y,x]); MID[0]+=1
            m+= [M[b],first+int(k[y,x])]
    print(name,"16x16 to",hex(MID[0])); assert MID[0]<=0x2fff; data(name,w16(m)); H.append(f"#define {name}_w {o.shape[1]}\n#define {name}_h {o.shape[0]}")
def land():
    N=512; yy,xx=np.mgrid[0:N,0:N].astype(float); wrap=lambda d:np.minimum(np.abs(d),N-np.abs(d)); R=random.Random(16); L=np.array([rgb(x) for x in "204818 2c6020 38782c 509838 70b048 90c858 b8b050 988038 705828 2858a0 3878c0 68a8e0 c8c0a8 a09888 183c14 e0d8c0".split()],float)
    pts=[(R.randrange(N),R.randrange(N),R.choice([1,2,3,4,5,6,7,2,3])) for _ in range(90)]; D=np.stack([wrap(xx-a)+wrap(yy-b) for a,b,_ in pts]); o=np.argsort(D,0)[:2]; near=np.take_along_axis(D,o,0); c=np.array([q[2] for q in pts])[o[0]]
    row=np.where(c%2==1,xx+yy/2,yy).astype(int); c=np.where((c>=5)&(row%6<2),c-1,c); lum=.8+.12*np.array([(i*7)%4 for i in range(90)])[o[0]]; c=np.where(near[1]-near[0]<4,14,c); rv=160+60*np.sin(yy*2*np.pi/N)+20*np.sin(yy*6*np.pi/N); dd=wrap(xx-rv); c=np.where(dd<26,np.where(dd<16+3*np.sin(yy/9),9,10),np.where(dd<30,12,c)); rd=360+50*np.sin(xx*2*np.pi/N)+14*np.sin(xx*8*np.pi/N); e=np.abs(yy-rd); c=np.where(e<9,np.where(e<6,13,15),c); im=L[c]*lum[...,None]*(.86+.28*fbm(N,N,16,16,70))[...,None]
    for i in range(420):
        x,y=R.randrange(N),R.randrange(N)
        if c[y,x] in (9,10,12,13,15): continue
        r=R.randrange(3,8); q=wrap(xx-x)**2+wrap(yy-y)**2<r*r; im=np.where(q[...,None],np.where(((xx-x)+(yy-y)<0)[...,None],np.array([70,140,50]),np.array([20,64,20])),im)
    return im
LAND=land(); FRAMES=16
def view(f,W=512,HH=112):
    """the land seen from a plane, f sixteenths of a drawing further on"""
    s=np.zeros((HH,W,3)); S=2; x=(np.arange(W*S)-W*S/2+.5)/S
    for y in range(HH):
        for q in (0.25,.75):
            z=46*150/(y+q+9.); u=(x*z/150+256)%512; v=(-z*1.0-f*512/FRAMES)%512; k=max(0,min(1,(z-150)/620)); b=max(1,int(z/110)); r=sum(LAND[int(v+j*z/150)%512][((u+j).astype(int))%512] for j in range(b))/b; r=r.reshape(W,S,3).mean(1); s[y]+=(r*(1-k)+np.array([185,208,232])*k)/2
    return s
L=np.vstack([view(f) for f in range(FRAMES)]); mids("LAND",Image.fromarray(np.clip(L,0,255).astype(np.uint8)),0,8)
def road(f):
    """the road; f eighths of a light and a dark stripe further on"""
    a=np.zeros((112,512,3)); g=np.random.default_rng(2).random((112,512))
    for y in range(112):
        h=(y+3)*1.55; n=(y+3)*.17; k=min(1,(y+14)/60); z=lambda t:(11000/(t+5.)+f*16)%128>=64; q=[z(y+t) for t in (.1,.3,.5,.7,.9)]; m=sum(q)/5; d=np.abs(np.arange(512)-255.5)[:,None]; mixc=lambda p,o:np.array(p)*m+np.array(o)*(1-m); G=g[y][:,None]
        c=mixc((64,150,60),(48,128,48))*(.9+.2*G); c=np.where(d<h+n,mixc((225,60,50),(240,240,240)),c); c=np.where(d<h,mixc((104,104,112),(96,96,104))*(.94+.12*G),c); w=(d<max(.6,h*.022))|(np.abs(d-h*.5)<max(.5,h*.016)); c=np.where(w,c*(1-m)+245*m,c); c=np.where(np.abs(d-h*.93)<max(.5,h*.015),245,c); a[y]=c*k+np.array([190,205,210])*(1-k)
    return a
mids("ROAD",Image.fromarray(np.clip(np.vstack([road(f) for f in range(8)]),0,255).astype(np.uint8)),8,4)
GROUND=[rgb(x) for x in "000000 207028 30a038 60d050 704828 8c6038 583818 a8784c 105020 189040 ffd040 ff6080 ffffff 40b848 402810 c09060".split()]
def ground():
    W=1024; w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p); q=np.zeros((256,W),np.uint8)
    def earth(x,y,top): return 3 if y<top+2 else 2 if y<top+5+(x*7%4) else 4 if y>top+14 and (x*5+y*3)%13 else 6 if y>top+14 else 5 if (x*3+y*7)%17 else 7
    for x in range(W):
        top=200+int(3*w(x,16,0)+2*w(x,37,1)); bush=top-3-int(max(0,20*abs(w(x,11,.6))-7+3*w(x,117,0)))
        for y in range(bush,256): q[y,x]=earth(x,y,top) if y>=top else (8 if (x+y)%5 and y>bush+1 else 9 if y>bush else 13)
    for k,(X,Y,L_) in enumerate(((60,150,150),(300,110,120),(500,150,180),(760,120,140),(930,64,110),(150,70,110),(600,72,120))):
        for i in range(L_):
            x=(X+i)%W; b=int(12+9*math.sin(i*math.pi/L_)+2*math.sin(i*.9))
            for y in range(Y,Y+b): q[y,x]=earth(x,y,Y)
    return q
for i,p in ((12,GROUND),): pal(2,i,p[1:])
mids("GROUND",(ground(),12),12,1)
def boss():
    """a large machine, 256 by 224"""
    im=Image.new("RGBA",(1024,896)); d=ImageDraw.Draw(im); q=lambda a,b,c,f,k,r=4:d.rounded_rectangle((a*4,b*4,c*4,f*4),r*4,fill=rgb(k)); e=lambda a,b,c,f,k:d.ellipse((a*4,b*4,c*4,f*4),fill=rgb(k))
    for s in (0,1):
        m=(lambda a,c:(256-c,256-a)) if s else (lambda a,c:(a,c)); Q=lambda a,b,c,f,k,r=4:q(*(lambda t:(t[0],b,t[1],f))(m(a,c)),k,r); E=lambda a,b,c,f,k:e(*(lambda t:(t[0],b,t[1],f))(m(a,c)),k)
        Q(60,150,100,214,"404858"); Q(66,152,80,206,"586478"); Q(48,200,108,222,"282c38",8); Q(54,202,100,210,"404858"); Q(4,70,44,150,"586478",12); Q(10,76,24,140,"788498",6); E(0,54,52,104,"788498"); E(8,58,38,84,"a8b4c4"); Q(8,140,40,176,"404858",6); E(6,160,42,196,"303848"); E(14,168,34,188,"ff4030"); E(19,172,28,181,"ffd040")
    q(44,50,212,166,"788498",26); q(54,56,150,120,"a8b4c4",20); q(70,84,186,152,"303848",10); q(78,90,178,146,"101018",8)
    for i in range(5): q(84+i*19,96,97+i*19,140,"404858",2); q(86+i*19,99,95+i*19,120,"586478",2)
    e(100,88,156,144,"c0c8d8"); e(106,94,150,138,"8894a8"); e(112,100,144,132,"ff4030"); e(118,104,136,120,"ffd040"); q(88,8,168,58,"8894a8",12); q(94,12,130,30,"a8b4c4",8); q(98,24,158,44,"101018",5); q(103,28,124,40,"ffd040",3); q(132,28,153,40,"ffd040",3); q(72,14,86,36,"586478",3); q(170,14,184,36,"586478",3); d.line([(100*4,8*4),(84*4,-8)],fill=rgb("c0c8d8"),width=12); d.line([(156*4,8*4),(172*4,-8)],fill=rgb("c0c8d8"),width=12)
    for i in range(9): e(58+i*17,156,64+i*17,162,"c0c8d8")
    return quant(im.resize((256,224),Image.BOX),ROBO)
pal(2,13,ROBO[1:]); pal(2,14,[tuple((v+255)//2 for v in c) for c in ROBO[1:]]); mids("BOSS",(boss(),13),13,1)
# ---- palettes of the things in front and of the letters
S_=lambda i,p:pal(0,i,p[1:])
for i,p in enumerate((SHIP,hue(SHIP,swap(1,0,2)),hue(SHIP,swap(2,1,0)),hue(SHIP,swap(2,0,1)),CAR,hue(CAR,swap(2,1,0)),hue(CAR,swap(1,0,2)),hue(CAR,swap(0,0,2)),TREE,hue(TREE,swap(1,0,2)),CRIT,hue(CRIT,swap(1,0,2)),hue(CRIT,swap(2,1,0)),hue(CRIT,swap(0,2,1)),hue(CRIT,swap(2,0,1)),hue(CRIT,swap(1,2,0)),CRYS,ROBO,hue(ROBO,swap(0,2,1)),FIRE,hue(FIRE,swap(2,1,0)),HUD,hue(FIRE,swap(1,0,2)),[tuple((v+510)//3 for v in c) for c in ROBO])): S_(i,p)
for i,c in enumerate(((255,255,255),(255,208,64),(80,208,255),(144,160,176),(96,224,128),(255,96,80))): pal(1,i,[c]*15)
pal(1,8,HAZE); pal(1,9,RAIN); pal(1,10,[(180-i*8,120-i*6,150-i*6) for i in range(15)])
RAW[0xffd*512:0xffd*512+512]=planes(np.zeros((32,32),np.uint8)).tobytes(); pal(3,31,[(16,24,40)]*15); PG=col((16,24,40)); data("PALETTE",w16(sum(PAL,[]))); H.append(f"#define PAGE_COLOUR 0x{PG:x}")
data("HAZE_M",w16(mh.flatten())); data("RAIN_M",w16(mr.flatten()))
si=[round(256*math.sin(i*math.pi/128)) for i in range(320)]; H.append("static const s16 SINE[320]={"+",".join(map(str,si))+"};")
open(OUT+"/assets.h","w").write("\n".join(H)+"\n"); open(OUT+"/assets.bin","wb").write(BIN); open(OUT+"/gfx.bin","wb").write(RAW); print("tables",len(BIN))
# ---- drums and a cymbal as numbers of 4 bits for the sample chip, 7,576 a second
ST=[16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552]
def adpcm(x):
    p=i=0; o=[]
    for v in x:
        d=v-p; s=8 if d<0 else 0; q=min(7,int(abs(d)*4/ST[i])); st=ST[i]; p+=(-1 if s else 1)*(st//8+(st if q&4 else 0)+(st//2 if q&2 else 0)+(st//4 if q&1 else 0)); p=max(-2048,min(2047,p)); i=max(0,min(48,i+[-1,-1,-1,-1,2,4,6,8][q])); o.append(s|q)
    return bytes(o[i]<<4|o[i+1] for i in range(0,len(o)&~1,2))
g=np.random.default_rng(5); T=lambda s:np.arange(int(7576*s))/7576.
def kick(): t=T(.35); return np.sin(2*np.pi*(48*t+60*.035*(1-np.exp(-t/.035))))*np.exp(-t/.1)*1900
def snare(): t=T(.3); return g.normal(0,1,len(t))*np.exp(-t/.07)*650+np.sin(2*np.pi*190*t)*np.exp(-t/.05)*900
def crash(): t=T(1.6); return g.normal(0,1,len(t))*np.exp(-t/.5)*560
def bang(): t=T(1.1); n=np.convolve(g.normal(0,1,len(t)),np.ones(6)/2.5,"same"); return n*np.exp(-t/.28)*1000+np.sin(2*np.pi*(60*t-14*t*t))*np.exp(-t/.3)*900
def tom(): t=T(.4); return np.sin(2*np.pi*(110*t+25*.08*(1-np.exp(-t/.08))))*np.exp(-t/.12)*1700
def voice(): t=T(.9); f=130*(1+.12*np.sin(t*5)); s=sum(np.sin(2*np.pi*np.cumsum(f)/7576*k)*np.exp(-((130*k-a)/170)**2) for k in range(1,24) for a in (650,1150,2500)); return np.clip(s*560,-1900,1900)*np.clip(t*20,0,1)*np.clip((.9-t)*6,0,1)
R_=bytearray(b"\x80"*0x40000); at=0x400
for i,v in enumerate((kick(),snare(),crash(),bang(),tom(),voice())):
    b=adpcm(np.clip(v,-2000,2000)); e=at+len(b)-1; R_[(i+1)*8:(i+1)*8+6]=bytes([at>>16,at>>8&255,at&255,e>>16,e>>8&255,e&255]); R_[at:e+1]=b; at=(e+256)&~255
print("samples",hex(at)); open(OUT+"/samples.bin","wb").write(R_)
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
def kc(n): n+=47; return (n//12)<<4|[0,1,2,4,5,6,8,9,10,12,13,14][n%12] # n 0 is middle C; the chip counts from C sharp
open(OUT+"/notes.h","w").write("/* made by gen.py */\n"+"".join(f"static const unsigned char {n}[]={{{','.join(map(str,map(kc,v)))}}};\n" for n,v in (("tune",TUNE),("tune5",[v+7 for v in TUNE]),("high",[v+12 for v in TUNE]),("bass",BASS))))
