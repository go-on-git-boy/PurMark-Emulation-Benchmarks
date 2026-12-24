# gen.py OUTDIR : draws everything the game shows and makes its tables, notes and sounds; writes assets.bin and assets.h. Own drawings and sounds, made by the lines below
import math,random,re,subprocess,sys,os
import numpy as np
from PIL import Image,ImageDraw
OUT=sys.argv[1]; R=random.Random(16); DATA=bytearray(); HEAD=[]
def blob(name,b,t="u8"):
    while len(DATA)&3: DATA.append(0)
    HEAD.append(f"#define {name} ((const {t}*)(assets+{len(DATA)}))\n#define {name}_n {len(b)}"); DATA.extend(b)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def words(l): return np.array(list(l),dtype=">u2").tobytes()
# ---- things, drawn 8 times too large in a square of 64
def canvas(): im=Image.new("RGBA",(512,512)); return im,ImageDraw.Draw(im)
def sc(p): return [(x*8,y*8) for x,y in p]
def car():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); q=lambda a,b,c,f,k,r=3:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k))
    e(6,55,58,63,"202028"); q(7,44,18,62,"181818"); q(46,44,57,62,"181818"); d.polygon(sc([(15,30),(20,16),(44,16),(49,30)]),fill=rgb("a01020")); d.polygon(sc([(19,29),(22,19),(42,19),(45,29)]),fill=rgb("80c0f0")); d.polygon(sc([(19,29),(22,19),(30,19),(25,29)]),fill=rgb("d0f0ff"))
    q(5,28,59,53,"d02030",6); q(8,30,56,37,"ff6060",3); q(5,46,59,56,"801020",3); q(9,38,20,44,"ffe060",2); q(44,38,55,44,"ffe060",2); q(24,40,40,47,"f0f0f0",1); q(14,24,50,28,"801020",1); q(22,53,28,57,"606068",1); q(36,53,42,57,"606068",1); return im
def tree():
    im,d=canvas(); d.rectangle((28*8,40*8,36*8,63*8),fill=rgb("704020")); d.rectangle((28*8,40*8,31*8,63*8),fill=rgb("a06030"))
    for x,y,r,c in ((32,28,20,"105020"),(20,34,14,"105020"),(44,34,14,"105020"),(32,18,15,"107030"),(22,28,13,"209040"),(40,24,13,"107030"),(28,16,10,"30b050"),(20,26,7,"60d060"),(30,12,6,"60d060"),(40,20,5,"30b050")): d.ellipse(((x-r)*8,(y-r)*8,(x+r)*8,(y+r)*8),fill=rgb(c))
    return im
def ship(b):
    im,d=canvas(); f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("405070",(2,36),(32,24),(62,36),(56,42),(32,36),(8,42)); f("7090c0",(2,36),(32,24),(32,31),(8,40)); f("c03040",(2,36),(9,33),(11,39),(7,42)); f("c03040",(62,36),(55,33),(53,39),(57,42)); f("a0b8d8",(24,18),(32,10),(40,18),(41,44),(23,44)); f("d0e0f0",(24,18),(32,10),(32,44),(25,44)); f("204080",(27,18),(32,13),(37,18),(36,26),(28,26)); f("60c0ff",(28,18),(32,14),(32,25),(29,25)); f("c03040",(30,4),(34,4),(35,22),(29,22))
    for x in (22,36): d.ellipse((x*8,40*8,(x+7)*8,48*8),fill=rgb("ffb030")); d.ellipse(((x+2)*8,42*8,(x+5)*8,46*8),fill=rgb("ffffc0"))
    return im.rotate(b,Image.BICUBIC)
def critter(k):
    im,d=canvas(); s=math.sin(k*math.pi/2); c=math.cos(k*math.pi/2); y=abs(s)*3; e=lambda a,b,x,f,h:d.ellipse((a*8,(b-y)*8,x*8,(f-y)*8),fill=rgb(h))
    for sgn,h in ((1,"903010"),(-1,"c05018")):
        x=30+sgn*s*12; d.line(sc([(32,46-y),(x,56-y),(x+2,60-max(0,sgn*c)*6)]),fill=rgb(h),width=52); d.ellipse(((x-3)*8,(56-max(0,sgn*c)*6)*8,(x+11)*8,(63-max(0,sgn*c)*6)*8),fill=rgb("402818"))
    e(12,8,52,54,"e07020"); e(15,10,46,42,"ff9830"); e(20,28,50,53,"ffd890"); e(30,14,44,32,"ffffff"); e(42,15,54,31,"ffffff"); e(37,19,44,30,"181828"); e(48,20,54,29,"181828"); e(44,32,56,40,"c03030"); d.polygon(sc([(18,14-y),(14,2-y),(28,9-y)]),fill=rgb("e07020")); d.polygon(sc([(38,9-y),(48,1-y),(48,14-y)]),fill=rgb("e07020")); d.line(sc([(16,34-y),(8-s*5,42-y+s*4)]),fill=rgb("c05018"),width=44); return im
def robot(hit):
    im,d=canvas(); q=lambda a,b,c,f,k,r=2:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k)); q(18,46,28,62,"404858"); q(36,46,46,62,"404858"); q(14,57,29,63,"282c38"); q(35,57,50,63,"282c38"); q(4,24,14,48,"586478"); q(50,24,60,48,"586478"); q(12,20,52,50,"788498",5); q(16,22,34,46,"a8b4c4",4); q(20,28,44,42,"303848"); q(24,31,40,39,"ff4030" if not hit else "ffffff"); q(20,4,44,20,"8894a8",4); q(23,8,41,14,"101018"); q(25,9,31,13,"ffd040"); q(33,9,39,13,"ffd040"); d.line(sc([(32,4),(32,0)]),fill=rgb("c0c8d8"),width=16)
    return Image.blend(im,Image.composite(Image.new("RGBA",im.size,(255,255,255,255)),Image.new("RGBA",im.size),im.split()[3]),.55) if hit else im
def crystal(k):
    im,d=canvas(); w=(26,17,5,17)[k]; f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("20a0c0",(32,2),(32+w,22),(32,62),(32-w,22)); f("80f0ff",(32,2),(32-w,22),(32,62)); f("ffffff",(32,2),(32-w*.4,22),(32+w*.4,22)); return im
def swap(a,b,c): return lambda im:Image.merge("RGBA",[im.split()[k] for k in (a,b,c,3)])
def autumn(im): r,g,b,a=(np.array(v).astype(int) for v in im.split()); return Image.fromarray(np.dstack([np.minimum(255,r+g*3//4),g*3//4,b//2,a]).astype(np.uint8),"RGBA")
same=lambda im:im
HUD=[rgb(x) for x in "000000 ffffff 101828 ffd040 50d0ff 90a0b0 405068 ff6050 60e080 203048 c0c8d0 000000 000000 000000 000000 000000".split()]
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
def letter(c,k=1):
    a=np.zeros((8,8),np.uint8)
    for y in range(8):
        for x in range(8):
            if F[ord(c)-32][2+y]>>x&1: a[y,x]=k
    return a
def tex(k):
    t=[]; n=random.Random(k)
    for x in range(32):
        for y in range(32):
            if k==0: r=y//8; m=(x+(r&1)*8)%16; c=1 if y%8==7 or m==15 else 6+(r*5+(x+(r&1)*8)//16*3)%4+(2 if y%8==0 or m==0 else 0)
            elif k==1: c=2 if x%16==0 or y%16==0 else 12 if x%16==1 or y%16==1 else 8+(x//16+y//16)%2; c=14 if (x%16-3)**2+(y%16-3)**2<3 or (x%16-13)**2+(y%16-13)**2<3 else c
            elif k==2: c=3 if x%8==0 else 7+(x//8*3)%4+(1 if n.random()<.2 else 0); c=1 if y in (4,27) and x%8 else c
            else: c=5 if y<3 or y>28 else 15 if 9<y<22 and 6<x<25 and (x+y)%6<3 else 13 if 8<y<23 and 5<x<26 else 7+(x+y)%2
            t.append(c)
    return t
WP=[[tuple(int(b*(.15+i*.06)) for b in base) for i in range(16)] for base in ((255,110,70),(150,180,220),(200,140,70),(110,190,150))]
WP[3][15]=(120,255,240); WP[3][13]=(10,60,60); WP[1][14]=(255,230,150)
CEIL=[(int(20+i*2.5),int(24+i*3),int(44+i*5)) for i in range(16)][::-1]; FLOOR=[(30+i*6,26+i*5,24+i*4) for i in range(16)]
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000400000001","1000400000040001","1000000400000001","1111111111111111"]
blob("MAZE",bytes(int(ch) for r in MZ for ch in r))
def choose(rows,n=239):
    """the n colours that fit a scene's colours best (a list of arrays of colours, with how often each counts)"""
    c=np.concatenate([np.asarray(r[0]).reshape(-1,3).astype(float) for r in rows]); w=np.concatenate([np.full(np.asarray(r[0]).size//3,r[1],float) for r in rows])
    u,i=np.unique(np.rint(c).astype(int),axis=0,return_inverse=True); w=np.bincount(i.ravel(),w)**.6; c=u.astype(float)
    if len(c)<=n: return np.vstack([c,np.zeros((n-len(c),3))])
    p=[c[w.argmax()]]; d=((c-p[0])**2).sum(1)
    for _ in range(n-1): k=(d*w).argmax(); p.append(c[k]); d=np.minimum(d,((c-c[k])**2).sum(1))
    p=np.array(p)
    for _ in range(12):
        a=((c[:,None]-p[None])**2).sum(2).argmin(1); s=np.bincount(a,w,n)
        for k in range(3): p[:,k]=np.where(s>0,np.bincount(a,w*c[:,k],n)/np.maximum(s,1e-9),p[:,k])
    return np.rint(p)
def near(a,p,at=1):
    """colours to their numbers"""
    a=np.asarray(a).astype(float); f=np.rint(a.reshape(-1,3)); u,i=np.unique(f,axis=0,return_inverse=True); return (((u[:,None]-p[None])**2).sum(2).argmin(1)+at)[i.ravel()].reshape(a.shape[:-1]).astype(np.uint8)
def smooth(x,y,p,seed):
    """soft noise that wraps round, p points a wave at first"""
    r=np.random.default_rng(seed); H,W=y; o=np.zeros((H,W)); a=1.
    while p>=2:
        gh,gw=H//p,W//p; v=r.random((gh,gw)); yy,xx=np.mgrid[0:H,0:W]; f=lambda t:t*t*(3-2*t); u=f(xx%p/p); q=f(yy%p/p); i,j=yy//p,xx//p; o+=a*((v[i,j]*(1-u)+v[i,(j+1)%gw]*u)*(1-q)+(v[(i+1)%gh,j]*(1-u)+v[(i+1)%gh,(j+1)%gw]*u)*q); a*=x; p//=2
    return (o-o.min())/(o.max()-o.min())
# ---- the pictures of things: each once in 63 colours of its own and in 3 sizes, a line's first and last point beside it; its colourings are lists of the scene's colours
def shade(im):
    a=np.array(im).astype(float); y,x=np.mgrid[0:512,0:512]/512; a[:,:,:3]=np.clip(a[:,:,:3]*(1.16-.42*y-.1*x)[:,:,None]+(12*(1-y))[:,:,None],0,255); return Image.fromarray(a.astype(np.uint8),"RGBA")
class Thing:
    def __init__(s,name,ims,fs):
        ims=[shade(i) for i in ims]; s.name=name; q=[[np.array(i.convert("RGBa").resize((n,n),Image.BOX).convert("RGBA")) for n in (128,64,32)] for i in ims]; s.pal=choose([(a[...,:3][a[...,3]>127],1) for i in q for a in i],63)
        d=bytearray(); e=bytearray()
        for i in q:
            for a in i:
                c=np.where(a[...,3]>127,near(a[...,:3],s.pal),0).astype(np.uint8); d+=c.tobytes()
                for l in c: w=np.nonzero(l)[0]; e+=bytes((w[0],w[-1]+1) if len(w) else (0,0))
        blob(name,bytes(d)); blob(name+"_E",bytes(e)); one=Image.fromarray(np.dstack([s.pal.astype(np.uint8)[None],np.full((1,63),255,np.uint8)]),"RGBA"); s.cols=[np.array(f(one))[0,:,:3].astype(float) for f in fs]
    def lists(s,p): blob(s.name+"_C",b"".join(b"\0"+near(c,p).tobytes() for c in s.cols))
OWN=[rgb(x) for x in "ffffff 101828 ffd040 50d0ff 90a0b0 404858".split()]
def palette(name,p): q=np.zeros((256,3),int); q[1:1+len(p)]=p; q[250:]=OWN; blob(name,q.astype(np.uint8).tobytes())
def white(im): a=np.array(im).astype(int); a[...,:3]=(a[...,:3]*45+255*55)//100; return Image.fromarray(a.astype(np.uint8),"RGBA")
# ---- the sky all round, 1024 by 224: 0 to 143 far away, 144 to 223 mountains and hills
W,H=1024,224; yy,xx=np.mgrid[0:H,0:W]; t=np.clip(yy/200,0,1)[:,:,None]; S=np.array([20,48,150.])*(1-t)+np.array([205,228,255.])*t
c=smooth(.55,(256,1024),128,21)[:H]; band=np.clip(1-abs(yy-70)/85,0,1); k=np.clip((c*.75+band*.3-.62)/.16,0,1)[:,:,None]; lit=np.clip(.72+(c-np.roll(c,-5,0))*5,.55,1)[:,:,None]; S=S*(1-k)+np.array([255,252,248.])*lit*k
w=lambda x,k,p:np.sin(x*2*np.pi*k/W+p); X=np.arange(W); n=smooth(.6,(256,1024),64,5)[:H]
for a,cl,hz in ((176+w(X,3,1)*12+w(X,7,2)*9+w(X,17,0)*4+w(X,41,1)*2-n[0]*12,(104,120,168),.45),(196+w(X,2,4)*8+w(X,5,1)*6+w(X,13,3)*4+w(X,37,3)*1.5,(52,86,84),.12)):
    m=yy>a[None]; l=(.75+n*.5+np.clip((np.roll(a,-6)-np.roll(a,6))[None]*.03,-.2,.25))[:,:,None]; g=np.array(cl)*l*(1-hz)+np.array([190,212,246])*hz; top=(yy<a[None]+7*n+1)&(hz>.3); g=np.where(top[:,:,None],g*.4+140,g); S=np.where(m[:,:,None],g,S)
S=np.clip(S,0,255); SP=choose([(np.rint(S/2)*2,1)],110); blob("SKY",near(np.rint(S/2)*2,SP).tobytes())
def sky_list(name,p): blob(name,b"\0"+near(SP,p).tobytes())
# ---- the land: heights and colours, 256 by 256, both wrap round
N=512; yy,xx=np.mgrid[0:N,0:N]; rg=np.random.default_rng(11); H=np.zeros((N,N))
for o in range(2,10):
    g=1<<o; v=rg.normal(0,1,(g,g)); st=N//g; a=xx//st; b=yy//st; f=lambda t:t*t*(3-2*t); u=f(xx%st/st); q=f(yy%st/st); H+=.5**(o*.95)*((v[b,a]*(1-u)+v[b,(a+1)%g]*u)*(1-q)+(v[(b+1)%g,a]*(1-u)+v[(b+1)%g,(a+1)%g]*u)*q)
H=(H-H.min())/(H.max()-H.min()); H=np.clip((H-.36)/.64,0,1)**1.35*200; water=H<1; lt=(np.roll(H,1,1)-np.roll(H,-1,1))*.18+(np.roll(H,1,0)-np.roll(H,-1,0))*.1; nz=rg.random((N,N))
band=np.where(water,0,np.where(H<7,1,np.where(H<32,2,np.where(H<62,3,np.where(H<96,4,np.where(H<130,5,np.where(H<152,6,7)))))))
band=np.where(~water&(nz<.25)&(band<7),np.minimum(band+1,7),band); L=np.clip(4+np.rint(-lt*2.2+(nz-.5)*1.2),0,7).astype(int); L=np.where(water,3+(nz<.2)+((yy//5+xx//13)%5==0),L); C=band*8+L
base=[(30,84,170),(208,190,120),(70,150,50),(44,116,40),(96,116,56),(128,104,76),(150,142,136),(240,244,250)]; pal=[tuple(v*(.5+.125*l) for v in b) for b in base for l in range(8)]; haze=(186,212,246)
LAND=np.array([tuple(min(255,p*(1-f)+h*f) for p,h in zip(c,haze)) for k in range(8) for f in ((k/7)**1.5*.86,) for c in pal])
T=Thing("SHIP",[ship(b) for b in (18,0,-18)],[same,swap(1,0,2),swap(2,1,0),swap(2,0,1),white]); P=choose([(LAND,60),(SP,8)]+[(c,6) for c in T.cols]); palette("FLIGHT_P",P[:249]); T.lists(P); sky_list("SKY_F",P)
blob("LAND",words((C|H.astype(int)<<8).ravel()),"u16"); blob("LAND_C",near(LAND,P).tobytes())
FAR=100; z=8; st=[]
for i in range(FAR): st+=[round(320*256/z),i*8//FAR*64]; z+=4 if i<20 else 8 if i<50 else 16 if i<80 else 32
blob("land_steps",words(st),"u16")
# ---- the road from above, 256 across and 64 along, the grass 128 by 64: in 63 colours, darker and bluer in 8 steps
nz=np.random.default_rng(3).random((64,256)); so=smooth(.7,(64,256),16,9); u,v=np.meshgrid(np.arange(256),np.arange(64)); d=abs(u-127.5)/127.5; g=(74+nz*22+so*30)[:,:,None]*np.array([1,1,1.06]); g=np.where(((d<.02)&(v<36))[:,:,None],235-nz[:,:,None]*25,g); g=np.where(((d>.84)&(d<.87))[:,:,None],225,g); e=np.where((v//16%2==0)[:,:,None],np.array([208,40,40]),np.array([240,240,240])); g=np.where((d>.92)[:,:,None],e-nz[:,:,None]*20,g)
nz=np.random.default_rng(4).random((64,128)); so=smooth(.8,(64,128),32,10); h=np.array([52,138,52])*(.72+so*.4+nz*.2)[:,:,None]; h=np.where((so>.72)[:,:,None],h*[1.5,1.05,.9],h); RP=choose([(np.rint(g/3)*3,1),(np.rint(h/3)*3,1)],63); blob("ROADTOP_T",near(g,RP).tobytes()); blob("GRASS_T",near(h,RP).tobytes())
FOG=np.concatenate([np.vstack([[0,0,0],RP])*(1-f)+np.array([176,200,226])*f for f in (0,.06,.14,.24,.36,.48,.6,.72)])
T1=Thing("CAR",[car()],[same,swap(2,1,0),swap(1,0,2),swap(0,0,2)]); T2=Thing("TREE",[tree()],[same,autumn]); P=choose([(FOG,8),(SP,3)]+[(c,6) for c in T1.cols+T2.cols]); palette("RACE_P",P[:249]); T1.lists(P); T2.lists(P); sky_list("SKY_R",P); blob("ROAD_C",near(FOG,P).tobytes())
# ---- the maze: 4 walls of 128 by 128, column after column, a floor and a ceiling of 64 by 64, all in 8 lights
W4=[]
for k in range(4):
    a=np.array(tex(k),np.uint8).reshape(32,32); c=np.array(WP[k])[np.kron(a,np.ones((4,4),np.uint8))].astype(float); m=np.kron(a,np.ones((4,4),int)); nb=(np.roll(m,1,1)!=m)*18.-(np.roll(m,-1,1)!=m)*18.+(np.roll(m,1,0)!=m)*10.-(np.roll(m,-1,0)!=m)*10.; W4.append(np.clip(c*(.82+smooth(.8,(128,128),16,40+k)*.36)[:,:,None]+nb[:,:,None]*(m>5)[:,:,None],0,255))
n=smooth(.8,(64,64),16,50)[:,:,None]; vv,uu=np.mgrid[0:64,0:64]; FL=np.array([112,98,84])*(.6+n*.6); FL=np.where(((uu%32<1)|(vv%32<1))[:,:,None],FL*.45,FL); CE=np.array([60,70,100])*(.6+n*.6); CE=np.where(((uu%64<3)|(vv%64<3))[:,:,None],CE*1.7,CE)
A=np.concatenate([np.array(W4).reshape(-1,3),FL.reshape(-1,3),CE.reshape(-1,3)]); WPAL=choose([(np.rint(A/3)*3,1)],120); blob("WALLS",near(np.array(W4),WPAL).tobytes()); blob("FLOOR_T",near(FL,WPAL).tobytes()); blob("CEIL_T",near(CE,WPAL).tobytes()); WL=np.concatenate([np.vstack([[0,0,0],WPAL,np.zeros((7,3))])*(1-d*.112) for d in range(8)])
sp=Image.new("RGBA",(512,512)); q=ImageDraw.Draw(sp)
for r,c in ((250,"ff4020"),(200,"ff8020"),(150,"ffc040"),(85,"ffffff")): q.ellipse((256-r,256-r,256+r,256+r),fill=rgb(c))
T1=Thing("ROBOT",[robot(0)],[same,white]); T2=Thing("SPARK",[sp],[same]); P=choose([(WL,12)]+[(c,6) for c in T1.cols+T2.cols]); palette("BATTLE_P",P[:249]); T1.lists(P); T2.lists(P); blob("WALL_C",near(WL,P).tobytes())
# ---- the crowd: a garden from above, 1024 by 512, wraps round both ways
yy,xx=np.mgrid[0:512,0:1024]; r=np.random.default_rng(5); t=2*np.pi; a=np.sin(xx*t/512+np.sin(yy*t/256)*1.2)+np.sin(yy*t/256+np.sin(xx*t/1024)*2); s1=np.tile(smooth(.6,(256,256),32,61),(2,4)); s2=np.tile(smooth(.9,(64,64),8,62),(8,16)); G=np.where((s2>.62)[:,:,None],np.array([66,150,66]),np.where((s1>.5)[:,:,None],np.array([50,130,58]),np.array([44,118,52])))
wv=(yy+(np.sin(xx*t/64)*4).astype(int))%16; G=np.where((a<-.9)[:,:,None],np.array([146,166,90]),G); G=np.where((a<-1.05)[:,:,None],np.where((wv<2)[:,:,None],np.array([96,156,220]),np.where((wv<6)[:,:,None],np.array([48,112,180]),np.array([40,98,168]))),G); p=abs(a-.55); G=np.where((p<.25)[:,:,None],np.array([132,102,58]),G); G=np.where((p<.2)[:,:,None],np.where((s2>.66)[:,:,None],np.array([164,132,80]),np.array([186,154,100])),G)
for i in range(260):
    x,y=int(r.integers(0,1024)),int(r.integers(0,512)); k=[(224,88,120),(240,192,64),(176,112,224),(240,240,240)][i%4]
    if a[y,x]<-.95 or p[y,x]<.3: continue
    for u in range(-5,6):
        for v in range(-5,6):
            d=math.hypot(u,v); f=abs(math.sin(math.atan2(v,u)*2.5))*2+3
            if d<f: G[(y+v)%512,(x+u)%1024]=(255,240,160) if d<1.6 else [c*(1-.05*d) for c in k]
T1=Thing("CRITTER",[critter(k) for k in range(4)],[same,swap(2,1,0),swap(1,0,2),white]); T2=Thing("GEM",[crystal(k) for k in range(4)],[same]); P=choose([(np.rint(G/2)*2,.2)]+[(c,30) for c in T1.cols+T2.cols]); palette("CROWD_P",P[:249]); T1.lists(P); T2.lists(P); blob("GARDEN",near(np.rint(G/2)*2,P).tobytes())
q=np.zeros((256,3),int); q[250:]=OWN; q[0]=(16,24,40); q[1:4]=[(255,96,80),(96,224,128),(255,208,64)]; blob("PAGE_P",q.astype(np.uint8).tobytes()); blob("LETTERS",bytes(F[i][2+j]&255 for i in range(64) for j in range(8)))
# ---- numbers
blob("SINE",np.array([round(256*math.sin(i*math.pi/512)) for i in range(1024)],">i2").tobytes(),"s16")
# ---- sound for the four channels: 8 bits with a sign, numbers for the speed (PAL, 3546895 a second divided by them)
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]; CLOCK=3546895
rng=np.random.default_rng(5); per=lambda n,p:round(p/2**(n/12)); blob("TUNE",words(per(n,268) for n in TUNE),"u16"); blob("BASS",words(per(n+24,428) for n in BASS),"u16")
def sample(name,x): v=np.clip(np.rint(x*120),-127,127).astype(np.int8); v=v[:len(v)//2*2]; v[:2]=0; blob(name,v.tobytes(),"s8")
FS=CLOCK/268; t=np.arange(int(FS*.55))/FS; f=261.6; e=np.minimum(1,(.55-t)/.02); sample("S_LEAD",sum(np.sin(2*np.pi*f*h*t+h)*np.exp(-t*(4+h*2.4))/h**.8 for h in range(1,8))*e*.42)
FS=CLOCK/428; t=np.arange(int(FS*.27))/FS; f=65.4; x=sum(np.sin(2*np.pi*f*h*t)/h*np.exp(-t*h*1.5) for h in range(1,12)); sample("S_BASS",x*np.minimum(1,(.27-t)/.03)*np.exp(-t*2)*.6)
FS=CLOCK/428; n=8192; t=np.arange(n)/FS
for nm,c in (("S_MINOR",(0,3,7)),("S_MAJOR",(0,4,7))): x=sum(np.sin(2*np.pi*round(130.8*2**(k/12)*h*(1+d)*n/FS)*np.arange(n)/n+h*k+d*900)/h**1.5 for k in c for h in range(1,7) for d in (-.004,.004)); sample(nm,x/np.abs(x).max()*.95)
blob("PADS",words(per(n,428) for n in (0,-4,-2,-5)),"u16"); FS=CLOCK/214; t=np.arange(16384)/FS
sample("S_KICK",(np.sin(2*np.pi*(45*t+60*.03*(1-np.exp(-t/.03))))*np.exp(-t/.09)*.95)[:5000]); sample("S_SNARE",(rng.normal(0,.3,16384)*np.exp(-t/.05)+np.sin(2*np.pi*185*t)*np.exp(-t/.04)*.4)[:4000]); hn=np.diff(rng.normal(0,.25,16385)); sample("S_HAT",(hn*np.exp(-t/.018))[:1400])
lo=np.convolve(rng.normal(0,1,16384+63),np.hanning(64)/14,"valid"); sample("S_BOOM",(lo*np.exp(-t/.16)*.8+np.sin(2*np.pi*60*t)*np.exp(-t/.1)*.3)[:8000])
os.makedirs(OUT,exist_ok=True); open(OUT+"/assets.bin","wb").write(DATA); open(OUT+"/assets.h","w").write("/* made by gen.py */\nextern const unsigned char assets[];\n"+"\n".join(HEAD)+"\n"); print("assets",len(DATA))
