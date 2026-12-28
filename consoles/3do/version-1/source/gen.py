# gen.py OUTDIR : draws everything for the game: textures (64 x 64 and three smaller sizes, 32 colours each), models, land, track, the pictures behind, tables, the program for the sound chip, notes
import sys,re,math,random,subprocess
import numpy as np
from PIL import Image
from art import *
OUT=sys.argv[1]; HERE=sys.path[0]
def noise(w,h,cx,cy,seed):
    q=np.random.default_rng(seed).random((cy,cx)); y,x=np.mgrid[0:h,0:w].astype(float); x=x*cx/w; y=y*cy/h; xi,yi=x.astype(int),y.astype(int); f=lambda t:t*t*(3-2*t); u,v=f(x-xi),f(y-yi); X=(xi+1)%cx; Y=(yi+1)%cy
    return (q[yi,xi]*(1-u)+q[yi,X]*u)*(1-v)+(q[Y,xi]*(1-u)+q[Y,X]*u)*v
def fbm(w,h,cx,cy,seed,n=5): return sum(noise(w,h,min(w,cx<<i),min(h,cy<<i),seed+i)*.5**(i+1) for i in range(n))/(1-.5**n)
# ---- textures: name, picture, kind (0 whole, 1 with holes, 2 see-through)
S=64; yy,xx=np.mgrid[0:S,0:S].astype(float); T=[]
def tex(name,rgbf,kind=0,mask=None):
    a=np.clip(np.asarray(rgbf,float),0,255); T.append((name,a,kind,np.ones((S,S),bool) if mask is None else mask))
def C(h): return np.array(rgb(h),float)
def mix(a,b,t): t=np.asarray(t)[...,None]; return C(a)*(1-t)+C(b)*t
def lit(c,l): return np.broadcast_to(c,(S,S,3))*np.asarray(l)[...,None] if np.ndim(l) else np.broadcast_to(c,(S,S,3))*l
def edge(n): return np.minimum(np.minimum(xx,yy),np.minimum(63-xx,63-yy))<n
def bevel(c,n=3): m=np.ones((S,S)); m[:n]=1.35; m[:,:n]=np.maximum(m[:,:n],1.2); m[-n:]=.6; m[:,-n:]=np.minimum(m[:,-n:],.7); return np.asarray(c)*m[...,None]
N1=fbm(64,64,8,8,1); N2=fbm(64,64,4,4,2); N3=fbm(64,64,16,16,3); g=np.random.default_rng(5); W=g.random((S,S))
grass=mix("2c6824","6cae44",np.clip(N1*.7+W*.4-.05,0,1)); tex("GRASS",grass); tex("GRASS2",mix("3c7a2c","90bc50",np.clip(N2*.8+W*.35-.1,0,1)))
rows=(np.sin(yy*2*np.pi/8)*.5+.5); tex("FIELD",mix("8c7430","d8c058",np.clip(rows*.7+W*.35,0,1))); tex("SOIL",mix("5c3c20","94683c",np.clip(rows*.6+N3*.5,0,1)))
tex("ROCK",lit(C("8c8478"),.45+N1*.9)); tex("SNOW",mix("a8b4c8","ffffff",np.clip(N1*1.6-.2,0,1)))
wv=np.sin(xx*2*np.pi/32+np.sin(yy*2*np.pi/64*3)*1.5)+np.sin(yy*2*np.pi/16+np.sin(xx*2*np.pi/64*2)*2); tex("WATER",mix("1c5494","68b0e4",np.clip(.35+wv*.17+(wv>1.35)*.5,0,1))); tex("SAND",mix("b89c64","e8d49c",np.clip(N1*.6+W*.5,0,1)))
def road(marks):
    a=lit(C("585860"),.85+W*.2+N1*.12); 
    if marks: a=np.where((((xx>59))&(yy%64<34))[...,None],C("e8e8e0"),a)
    return a
tex("ROADL",road(1)); tex("ROADR",road(1)[:,::-1]); tex("KERB",np.where((yy<32)[...,None],lit(C("d83028"),.9+W*.15),lit(C("f0f0ec"),.88+W*.12)))
tex("ASPH",np.where(((xx<4)|(yy<4))[...,None],lit(C("70707c"),.9+W*.1),lit(C("44444e"),.8+N1*.5)))
tile=((xx//32+yy//32)%2); gr=((xx%32<2)|(yy%32<2)); tex("TILE",np.where(gr[...,None],C("6c5c80"),np.where((tile>0)[...,None],lit(C("e8d8b8"),.9+N1*.2),lit(C("a888c8"),.85+N1*.3))))
tex("STAR",np.where((np.abs(((np.hypot(xx-31.5,yy-31.5)/30)-(.62+.3*np.cos(np.arctan2(yy-31.5,xx-31.5)*5))))<.09)[...,None],C("ffe070"),lit(C("4c6cb8"),.85+N1*.3)))
br=((yy//8).astype(int)); bx=(xx+(br%2)*8)%16; tex("BRICK",np.where(((yy%8<1.5)|(bx<1.5))[...,None],C("b0a090"),lit(C("a84c38"),.75+((br*7+((xx+(br%2)*8)//16)*5)%4)*.1+W*.12)))
def windows(base,litc,seed):
    a=lit(C(base),.85+N1*.25).copy(); r=np.random.default_rng(seed)
    for j in range(4):
        for i in range(4):
            c=C(litc) if r.random()<.45 else C("202c48"); a[j*16+3:j*16+13,i*16+3:i*16+13]=c*(np.linspace(1.1,.75,10)[:,None,None]); a[j*16+3:j*16+13,i*16+8]=C(base)*.6
    return a
tex("BLDG",windows("5c5878","ffd878",4)); tex("BLDG2",windows("84604c","a8e0ff",9)); tex("ROOF",bevel(lit(C("50505c"),.8+N1*.4),4))
def plate(c,seed):
    a=bevel(lit(C(c),.9+N2*.2),3); a[30:32]*=.55; a[32]*=1.25; 
    for (y,x) in ((7,7),(7,56),(56,7),(56,56)): a[y-2:y+2,x-2:x+2]*=.5; a[y-2,x-2:x+2]*=2.2
    return a
tex("STEEL",plate("8898b4",1)); tex("DARK",plate("48506c",2)); a=plate("788498",3); 
for k in range(8): a[14+k*5:16+k*5,14:50]*=.35
tex("VENT",a); rr=np.hypot(xx-31.5,yy-31.5); tex("CORE",np.where((rr<26)[...,None],mix("fff0a0","ff3010",np.clip(rr/24,0,1)),plate("586074",4))); a=np.array(plate("98a8c0",5)); a[20:42,6:58]=C("181820"); a[24:38,10:28]=C("ffd840"); a[24:38,36:54]=C("ffd840"); a[27:31,12:18]=255; a[27:31,38:44]=255; tex("EYES",a)
tex("HULL",plate("b0c0dc",6)); a=np.array(plate("b0c0dc",7)); a[:,24:40]=C("c83040")*np.clip(.8+N1[:,24:40,None]*.4,0,2); tex("HULLR",a); tex("GLASS",mix("183878","a8e8ff",np.clip((63-yy)/64*.8+(np.abs(xx+yy-50)<7)*.4,0,1))); tex("JET",np.where((rr<22)[...,None],mix("ffffff","ff8020",np.clip(rr/22,0,1)),C("303848")))
PAINT=["d83030","3058d8","f0c030","30a850"]
for i,c in enumerate(PAINT): # side and top of the cars
    a=bevel(lit(C(c),.95+N2*.1),4); a[40:46]*=.6; a[10:12]*=1.4; tex("SIDE%d"%i,a)
a=np.array(lit(C("303038"),1.)); a[4:44,3:61]=mix("203050","b8e8ff",np.clip((xx+63-yy)/126,0,1))[4:44,3:61]; tex("WIND",a)
a=np.array(lit(C("404048"),1.)); a[16:44,3:16]=C("fff0a0"); a[16:44,48:61]=C("fff0a0"); a[20:48:4,18:46]=C("101014"); tex("NOSE",a); a=np.array(lit(C("404048"),1.)); a[14:40,3:18]=C("ff3020"); a[14:40,46:61]=C("ff3020"); a[24:50,22:42]=C("f0f0f0"); a[34:38,25:39]=C("202020"); tex("TAIL",a)
tex("TYRE",np.where((rr<13)[...,None],C("c8c8d0"),np.where((rr<30)[...,None],C("202024"),C("38383e"))))
FUR=["f08028","e83078","38b0f0","a0e030","9048e8","30d8a0"]
for i,c in enumerate(FUR): tex("FUR%d"%i,lit(C(c),.72+N3*.5+W*.08))
for i,c in enumerate(FUR):
    a=np.array(lit(C(c),.85+N3*.3)); 
    for ex in (17,46):
        r=np.hypot(xx-ex,(yy-22)*.85); a=np.where((r<14)[...,None],C("ffffff"),a); r=np.hypot(xx-ex-(3 if ex<32 else -3),(yy-24)*.85); a=np.where((r<7)[...,None],C("101018"),a); r=np.hypot(xx-ex,yy-19); a=np.where((r<2.6)[...,None],C("ffffff"),a)
    r=np.hypot((xx-31.5)*.6,yy-44); a=np.where((r<13)[...,None],C("ffe8b8"),a); a=np.where(((r<9)&(yy>45))[...,None],C("a02030"),a); a=np.where((np.hypot(xx-31.5,(yy-37)*1.3)<5)[...,None],C("302028"),a); tex("FACE%d"%i,a)
tex("BELLY",mix("f0c888","fff4d8",np.clip(1.2-rr/32,0,1))); tex("SHOE",bevel(lit(C("6c4028"),.8+W*.3),5)); tex("MARBLE",lit(C("d8d4e0"),.72+N2*.45)); tex("BANNER",np.where(((xx//16+yy//16)%2>0)[...,None],C("f4f4f4"),C("181818")))
NWHOLE=len(T)
def cut(name,im): a=np.asarray(im.resize((64,64),Image.LANCZOS)).astype(float); tex(name,a[...,:3],1,a[...,3]>127)
t=tree(); cut("TREE",t); b=np.asarray(t).copy(); b=Image.fromarray(np.dstack([np.where(b[...,1]>b[...,0],np.minimum(255,b[...,1]*1.05),b[...,0]).astype(np.uint8),np.where(b[...,1]>b[...,0],b[...,1]*.5,b[...,1]).astype(np.uint8),b[...,2],b[...,3]])); cut("TREE2",b)
im,d=canvas()
for k in range(6): w=25-k*3.4; y0=2+(5-k)*8.6; d.polygon(sc([(32,y0),(32+w,y0+17),(32-w,y0+17)]),fill=rgb(("0c4030","105038","146040","187048","208050","30a068")[k])); d.polygon(sc([(32,y0),(32-w*.3,y0+17),(32-w,y0+17)]),fill=rgb(("186048","207050","288058","309060","38a068","50c080")[k]))
d.rectangle((29*8,56*8,35*8,64*8),fill=rgb("604020")); cut("FIR",im); cut("GEM",crystal(0))
NCUT=len(T)
def soft(name,c0,c1,r0,pw,ragged=0):
    an=np.arctan2(yy-31.5,xx-31.5); r=rr/(r0*(1+ragged*(np.sin(an*7)*.5+np.sin(an*4+1)*.5))); tex(name,mix(c0,c1,np.clip(r,0,1)),2,r<1)
soft("GLOW","ffffff","ffa020",28,1); soft("BOLT","ffffff","30a0ff",24,1); soft("FIRE","fff8b0","e03808",28,1,.14); soft("SMOKE","705848","302c34",29,1,.1); soft("SHADE","101018","101018",30,1)
# ---- each texture: a row of 32 colours, the picture in 64, 32, 16 and 8 points across. Point 0 is a hole
DATA=0x150000
SH=bytearray(); H=["/* made by gen.py */",f"#define DATA 0x{DATA:x}"]
def put(n,b,al=4):
    while len(SH)%al: SH.append(0)
    H.append(f"#define {n} (DATA+0x{len(SH):x})"); SH.extend(b)
c15=lambda a:(lambda q:q[...,0]<<10|q[...,1]<<5|q[...,2])(np.clip(np.round(np.asarray(a)/255*31),0,31).astype(int))
w16=lambda l:np.array([int(x)&0xffff for x in np.ravel(l)],">u2").tobytes(); w32=lambda l:np.array([int(x)&0xffffffff for x in np.ravel(l)],">u4").tobytes()
def colours(px,n):
    q=Image.fromarray(np.clip(px,0,255).astype(np.uint8).reshape(1,-1,3)).quantize(n,Image.MEDIANCUT,kmeans=3); return np.array((q.getpalette()+[0]*96)[:n*3]).reshape(n,3).astype(float)
wt=np.array([.9,1.2,.7])
def nearest(a,p): return (((a[...,None,:]-p)*wt)**2).sum(-1).argmin(-1)
tx=[]
for n,a,k,m in T:
    lv=[]; w=m[...,None].astype(float)
    for s in (64,32,16,8):
        f=64//s; r=lambda z:z.reshape(s,f,s,f,-1).mean((1,3)); ww=r(w); lv.append((r(a*w)/np.maximum(ww,1e-6),ww[...,0]>=.45))
    first=0 if k==0 else 1; p=colours(np.concatenate([c[o] for c,o in lv]),32-first); v=c15(p); v[v==0]=0x400
    if first: v=np.r_[0,v]
    b=w16(v)
    for c,o in lv: b+=np.where(o,nearest(c,p)+first,0).astype(np.uint8).tobytes()
    assert len(b)==64+5440; tx.append(b)
put("TEX",b"".join(tx)); H.append("#define TEXBYTES 5504")
for i,(n,_,_,_) in enumerate(T): H.append(f"#define T_{n} {i}")
H.append(f"#define NWHOLE {NWHOLE}\n#define NCUT {NCUT}"); K={n:i for i,(n,*_) in enumerate(T)}
for n,c in [("WHITE","f8f8f8"),("GREY","98a0b0"),("GOLD","f8d040"),("CYAN","58c8f8"),("NIGHT","101828"),("GREEN","60e080"),("RED","f85050")]: H.append(f"#define C_{n} 0x{int(c15(C(c))):x}")
# ---- numbers
put("SINE",w32([min(16383,round(16384*math.sin(i*2*math.pi/256))) for i in range(320)])); put("INVERSE",w32([0]+[(256<<15)//z for z in range(1,2048)]+[(256<<15)//(z*8+4) for z in range(256,4096)]))
F=[list(map(int,x.split(","))) for x in re.findall(r"\{((?:\d+,){11}\d+)\}",subprocess.run([sys.executable,HERE+"/letters.py"],capture_output=True,text=True).stdout)]; assert len(F)==64; put("FONT",bytes(sum(F,[])))
# ---- models: boxes that may be narrower at one end
def box(x,y,z,w,h,d,t,top=1,front=1,skip=""):
    """middle, half sizes, textures: one or front back left right top bottom; top/front: how wide the upper/front end is"""
    t=[t]*6 if isinstance(t,str) else t; p=lambda a,b,c:(x+a*w*(top if b<0 else 1)*(front if c<0 else 1),y+b*h*(front if c<0 else 1),z+c*d*(top if b<0 else 1)); Fc=[[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1)],[(1,-1,1),(-1,-1,1),(-1,1,1),(1,1,1)],[(-1,-1,1),(-1,-1,-1),(-1,1,-1),(-1,1,1)],[(1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)],[(-1,-1,1),(1,-1,1),(1,-1,-1),(-1,-1,-1)],[(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)]]
    return [([p(*c) for c in f],t[i]) for i,f in enumerate(Fc) if "fblrtu"[i] not in skip]
def model(name,*parts):
    v=[]; q=[]; 
    for f,t in sum(parts,[]):
        ix=[]
        for c in f:
            c=tuple(round(k) for k in c)
            if c not in v: v.append(c)
            ix.append(v.index(c))
        a=np.array(f[1])-np.array(f[3]); b=np.array(f[2])-np.array(f[0]); n=-np.cross(a,b).astype(float); n=n/max(1e-6,np.linalg.norm(n)); mid=np.mean(f,0)
        tint=t.endswith("#"); q.append((ix,K[t[:-1]+"0"]|0x8000 if tint else K[t],n))
    rad=max(int(math.sqrt(sum(k*k for k in c)))+1 for c in v); b=w32([len(v),len(q),rad])+b"".join(w32(list(c)) for c in v)
    b+=b"".join(bytes(ix)+w32([t])+w32(np.round(n*63)) for ix,t,n in q); put("M_"+name,b); print(name,len(v),"corners",len(q),"faces"); assert len(v)<=100
model("SHIP",box(0,0,-60,40,26,150,["GLASS","JET","HULL","HULL","HULLR","HULL"],.7,.35),box(0,10,40,170,7,60,"HULLR",1,.45,"u"),box(-150,-22,70,6,40,40,"HULLR",.6),box(150,-22,70,6,40,40,"HULLR",.6),box(0,-34,-20,20,16,50,"GLASS",.5,.6,"u"))
model("SHIPL",box(0,0,0,44,26,140,["GLASS","JET","HULL","HULL","HULLR","HULL"],.7,.4),box(0,10,40,160,7,60,"HULLR",1,.45,"u"))
model("CAR",box(0,-34,0,80,24,170,["NOSE","TAIL","SIDE#","SIDE#","SIDE#","DARK"],.94,.94,"u"),box(0,-76,20,64,22,86,["WIND","WIND","WIND","WIND","SIDE#","DARK"],.76,1,"u"),*[box(x*76,-26,z*104,14,26,28,"TYRE",1,1,"tu") for x in (-1,1) for z in (-1,1)],box(0,-84,160,84,5,16,"SIDE#",1,1,"u"))
model("CARL",box(0,-36,0,80,26,170,["NOSE","TAIL","SIDE#","SIDE#","SIDE#","DARK"],.94,.94,"u"),box(0,-76,20,64,22,86,["WIND","WIND","WIND","WIND","SIDE#","DARK"],.76,1,"u"))
model("ARCH",box(-760,-300,0,40,300,40,"BRICK",1,1,"tu"),box(760,-300,0,40,300,40,"BRICK",1,1,"tu"),*[box(-600+i*400,-640,0,200,70,40,"BANNER",1,1,"lr") for i in range(4)])
model("HEAD",box(0,-34,0,44,40,40,["FACE#","FUR#","FUR#","FUR#","FUR#","FUR#"],.86),box(-34,-86,4,12,20,8,"FUR#",.2,1,"u"),box(34,-86,4,12,20,8,"FUR#",.2,1,"u"))
model("BODY",box(0,-44,0,38,46,30,["BELLY","FUR#","FUR#","FUR#","FUR#","FUR#"],.72)); model("LIMB",box(0,28,0,12,30,12,"FUR#",.8,1,"t"),box(0,62,-8,16,10,22,"SHOE",.8,1,"u")); model("CRITL",box(0,-74,0,42,74,36,["FACE#","FUR#","FUR#","FUR#","FUR#","FUR#"],.8,1,"u"))
model("PILLAR",box(0,-24,0,120,24,120,"MARBLE",1,1,"u"),box(0,-320,0,70,272,70,"MARBLE",.9,1,"tu"),box(0,-620,0,120,30,120,"MARBLE",1,1))
for n,h,t in (("HOUSE",700,"BLDG"),("HOUSE2",1100,"BLDG2")): model(n,*[box(0,-h/3*k-h/6,0,340,h/6,340,[t,t,t,t,"ROOF","ROOF"],1,1,"u" if k==2 else "tu") for k in range(3)])
model("RCHEST",box(0,-90,0,130,100,84,["CORE","VENT","STEEL","STEEL","DARK","DARK"],1.15),box(-190,-150,0,54,56,64,"STEEL",.8),box(190,-150,0,54,56,64,"STEEL",.8),box(0,40,0,90,34,64,"DARK",1,1,"t")); model("RHEAD",box(0,-46,0,56,48,54,["EYES","DARK","STEEL","STEEL","STEEL","DARK"],.8),box(-30,-116,0,5,26,5,"DARK",.4,1,"u"),box(30,-116,0,5,26,5,"DARK",.4,1,"u"))
model("RLIMB",box(0,90,0,44,96,46,"STEEL",.8,1,"t"),box(0,220,0,54,60,56,["VENT","VENT","DARK","DARK","DARK","DARK"],.8,1)); model("RLEG",box(0,80,0,50,84,54,"DARK",1,1,"t"),box(0,220,0,62,76,66,"STEEL",.8,1,"t"),box(0,312,-20,76,20,110,"DARK",.8,1,"u"))
model("RSMALL",box(0,-150,0,52,50,40,["CORE","VENT","STEEL","STEEL","DARK","DARK"],1.1),box(0,-222,0,28,22,28,["EYES","DARK","STEEL","STEEL","STEEL","DARK"],.8,1,"u"),box(-70,-150,-10,14,46,16,"DARK"),box(70,-150,-10,14,46,16,"DARK"),box(-26,-50,0,18,50,22,"STEEL"),box(26,-50,0,18,50,22,"STEEL"))
# ---- land for FLIGHT: 64 by 64 cells that go on around the edges; height and texture of each
hh=fbm(64,64,4,4,31,4); hh=(hh-hh.min())/(hh.max()-hh.min()); riv=np.abs(((np.arange(64)[None,:]-32-14*np.sin(np.arange(64)[:,None]*2*np.pi/64))+32)%64-32); hh=np.where(riv<2,0,hh*np.clip((riv-1)/9,0,1)); alt=(hh**1.6*2900).astype(int)
fld=noise(64,64,16,16,8); r=np.random.default_rng(12); tt=np.zeros((64,64),int)
for j in range(64):
    for i in range(64):
        c=[alt[j,i],alt[j,(i+1)&63],alt[(j+1)&63,i],alt[(j+1)&63,(i+1)&63]]; m=max(c); s=m-min(c); tt[j,i]=K["WATER"] if m<8 else K["SAND"] if min(c)<8 else K["SNOW"] if min(c)>1500 else K["ROCK"] if s>430 or min(c)>1150 else K["FIELD"] if fld[j,i]>.7 and m<500 else K["SOIL"] if fld[j,i]<.25 and m<500 else K["GRASS2"] if (i+j)&1 else K["GRASS"]
put("LANDH",w32(alt)); put("LANDT",tt.astype(np.uint8).tobytes())
flat=np.zeros((64,64),int); fl=np.where((np.add.outer(np.arange(64),np.arange(64))%4==0)&(np.arange(64)[:,None]%2==0),K["STAR"],K["TILE"]); put("FLATH",w32(flat)); put("PLAZAT",fl.astype(np.uint8).tobytes()); put("CITYT",np.full((64,64),K["ASPH"],np.uint8).tobytes())
# ---- track for RACE: 128 places on a closed curve
pt=[]
for i in range(128): a=i*2*math.pi/128; rr_=17500+3600*math.sin(2*a+1)+2300*math.sin(3*a)+1200*math.sin(5*a+2); pt.append((rr_*math.cos(a),-(500+420*math.sin(3*a+1)+260*math.sin(7*a)),rr_*math.sin(a)))
# places at equal distances
q=np.array(pt+[pt[0]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,[0,2]],axis=0),axis=1))]; s=np.linspace(0,d[-1],129)[:-1]; q=np.stack([np.interp(s,d,q[:,k]) for k in range(3)],1); print("track, places of",round(d[-1]/128))
tn=np.roll(q,-1,0)-np.roll(q,1,0); tn/=np.linalg.norm(tn[:,[0,2]],axis=1)[:,None]; put("TRACK",w32([v for i in range(128) for v in (*np.round(q[i]).astype(int),round(tn[i,0]*16383),round(tn[i,2]*16383),0)])); H.append(f"#define TRACKSTEP {round(d[-1]/128)}")
# ---- the pictures behind: 512 points round, 128 high, the horizon at 104; made of pieces of 128 x 64 with 32 colours each
def bnoise(w,h,cx,cy,seed):
    q=np.random.default_rng(seed).random((cy+1,cx)); q[cy]=q[0]; y,x=np.mgrid[0:h,0:w].astype(float); x=x*cx/w; y=y*cy/h; xi,yi=x.astype(int),y.astype(int); f=lambda t:t*t*(3-2*t); u,v=f(x-xi),f(y-yi); X=(xi+1)%cx
    return (q[yi,xi]*(1-u)+q[yi,X]*u)*(1-v)+(q[yi+1,xi]*(1-u)+q[yi+1,X]*u)*v
def fbm(w,h,cx,cy,seed,n=5): return sum(bnoise(w,h,cx<<i,cy<<i,seed+i)*.5**(i+1) for i in range(n))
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

def ground(im,c0,c1,hy=104):
    """the lower part: land in the haze"""
    a=np.asarray(im.convert("RGB")).astype(float).copy(); n=a.shape[0]-hy; t=np.linspace(0,1,n)[:,None,None]**.6; a[hy:]=np.array(c0)*(1-t)+np.array(c1)*t; return Image.fromarray(a.astype(np.uint8))
def behind(im,name,_):
    a=np.asarray(im.convert("RGB")).astype(float); assert a.shape==(128,512,3); by=np.tile((np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47),(16,32))[...,None]*9; b=b""
    for j in range(2):
        for i in range(4): c=a[j*64:j*64+64,i*128:i*128+128]; p=colours(c,32); v=c15(p); v[v==0]=0x400; b+=w16(v)+nearest(c+by,p).astype(np.uint8).tobytes()
    put(name,b); H.append(f"#define {name}_TOP 0x{int(c15(a[0].mean(0))):x}\n#define {name}_LOW 0x{int(c15(a[-1].mean(0))):x}")
s=sky().crop((0,10,512,202)); a=np.asarray(sky()).astype(float); k=np.linspace(0,1,128)[None,:,None]; w=a[:,:512].copy(); w[:,:128]=a[:,512:640]*(1-k)+a[:,:128]*k; s=Image.fromarray(w.astype(np.uint8)).resize((512,140),Image.LANCZOS); f=Image.new("RGB",(512,128)); f.paste(s.crop((0,0,512,104)),(0,0)); f.paste(s.crop((0,104,512,140)),(0,104))
behind(ground(f,(176,200,224),(180,190,186)),"BACK0",1); behind(ground(f.transpose(Image.FLIP_LEFT_RIGHT),(176,200,224),(172,188,176)),"BACK1",1)
b=np.asarray(picture(3).convert("RGB").resize((608,240),Image.LANCZOS).crop((0,13,608,141))).astype(float); k=np.arange(96)[None,:,None]/96; o=b[:,:512].copy(); o[:,:96]=b[:,:96]*k+b[:,512:]*(1-k); behind(Image.fromarray(o.astype(np.uint8)),"BACK2",0)
behind(city().resize((512,143),Image.LANCZOS).crop((0,15,512,143)),"BACK3",0)
# ---- the program for the sound chip: eight voices of a rising line and one of noise, each with a loudness left and right, then a filter that takes off the sharpness
def at(a,wb=0): return 0x8000|a|(0x800 if wb else 0)
def num(v): return 0xC000|(v&0x1FFF) if -4096<=v<4096 else 0xE000|((v>>3)&0x1FFF)
def alu(n,op,a,b,m2=0,bs=0): return (n&3)<<13|m2<<12|a<<10|b<<8|op<<4|bs
def move(to,frm): return [0x9800|to,frm]
P=[]; ML,MR,LL,LR=0x120,0x121,0x122,0x123; P+=move(ML,num(0))+move(MR,num(0))
for v in range(8):
    ph=0x100+v; P+=[alu(2,2,1,2),at(v*3),at(ph,1)]
    for s,M in ((1,ML),(2,MR)): P+=[alu(3,2,3,1,1,7),at(ph),at(v*3+s),at(M,1)]
P+=move(0x124,at(0xEA))
for s,M in ((24,ML),(25,MR)): P+=[alu(3,2,3,1,1,7),at(0x124),at(s),at(M,1)]
for M,L_ in ((ML,LL),(MR,LR)): P+=[alu(2,4,1,2),at(M),at(L_)]+[alu(2,2,3,1),num(9000),at(L_,1)]
P+=move(0x3FE,at(LL))+move(0x3FF,at(LR))+[0x8380]; put("DSP",w32(P)); H.append(f"#define DSP_n {len(P)}"); print("sound program",len(P))
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]; f=lambda v:round(261.6*2**(v/12)*65536/44100)
put("TUNE",w32([f(v) for v in TUNE])); put("BASS",w32([f(v) for v in BASS]))
while len(SH)&3: SH.append(0)
open(OUT+"/data.bin","wb").write(SH); print("data",len(SH))
open(OUT+"/gen.h","w").write("\n".join(H)+"\n")
