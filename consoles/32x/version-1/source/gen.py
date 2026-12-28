# gen.py OUTDIR : draws everything for the game: textures (64 x 64, 256 colours, 12 lights), models, land, track, the pictures behind (for the Mega Drive's own picture chip), tables, notes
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
# ---- one palette for all: 236 colours; 12 rows of light: 0..5 from dark to bright, 6..11 farther and farther into the haze
HAZE=np.array([176,200,224.]); L=[.36,.52,.68,.84,1.0,1.18]
def shaded(a,l): 
    if l<6: return np.clip(a*L[l],0,255)
    k=(l-5)/6.4; return a*(1-k)*.98+HAZE*k
def shades(a,kind): return np.stack([shaded(a,4) if kind==2 else shaded(a,l) for l in range(12)])
al=[shades(a,k) for _,a,k,_ in T]; pool=np.concatenate([x[[0,2,4,5,7,9],::4,::4].reshape(-1,3) for x in al]).astype(np.uint8)
qi=Image.fromarray(pool[None]).quantize(236,Image.MEDIANCUT,kmeans=3); P=np.array(qi.getpalette()[:236*3]).reshape(-1,3).astype(float)
FIX=[("WHITE","f8f8f8"),("GREY","98a0b0"),("GOLD","f8d040"),("CYAN","58c8f8"),("NIGHT","101828"),("GREEN","60e080"),("RED","f85050"),("HAZE_","b0c8e0")]
P=np.vstack([P]+[C(c)[None] for _,c in FIX]); q5=np.round(P/255*31).astype(int); P=q5*255/31
lut=np.zeros((32,32,32),np.uint8); cc=np.stack(np.meshgrid(*[np.arange(32)*255/31]*3,indexing="ij"),-1).reshape(-1,3); wt=np.array([.9,1.2,.7]); lut=np.concatenate([(((c[:,None]-P[None])*wt)**2).sum(2).argmin(1)+1 for c in np.array_split(cc,64)]).astype(np.uint8).reshape(32,32,32)
by=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47); D=np.tile(by,(16,16))[...,None]*7
def near(a): v=np.clip(np.round((a)/255*31),0,31).astype(int); return lut[v[...,0],v[...,1],v[...,2]]
SH=bytearray(); 
def put(n,b,al=4):
    while len(SH)%al: SH.append(0)
    H.append(f"#define {n} (DATA+0x{len(SH):x})"); SH.extend(b)
H=["/* made by gen.py */"]
tx=np.concatenate([np.where(m[None],near(x+D[None]),0).astype(np.uint8) for x,(_,_,_,m) in zip(al,T)]); put("TEX",tx.tobytes(),4096)
for i,(n,_,_,_) in enumerate(T): H.append(f"#define T_{n} {i}")
H.append(f"#define NWHOLE {NWHOLE}\n#define NCUT {NCUT}"); K={n:i for i,(n,*_) in enumerate(T)}
for i,(n,_) in enumerate(FIX): H.append(f"#define C_{n} {237+i}")
pal=np.zeros(256,int); v=q5[:,0]|q5[:,1]<<5|q5[:,2]<<10; pal[1:1+len(P)]=v; w16=lambda l:np.array([int(x)&0xffff for x in np.ravel(l)],">u2").tobytes()
put("PALETTE",w16(pal))
bl=np.zeros((256,256),np.uint8); Q=np.vstack([[0,0,0],P,np.zeros((255-len(P),3))])
for s in range(256): bl[s]=near(np.clip(Q[s]*.62+Q*.5,0,255)); bl[s,0]=s
sm=near(np.clip(Q*.45,0,255)); bl[0]=sm # row 0: darker, for shadows
put("BLEND",bl.tobytes(),256)
# ---- numbers
put("SINE",w16([min(16383,round(16384*math.sin(i*2*math.pi/256))) for i in range(320)])); put("REC",np.array([0,2**31-1]+[2**31//i for i in range(2,1024)],">u4").tobytes())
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
    rad=max(int(math.sqrt(sum(k*k for k in c)))+1 for c in v); b=w16([len(v),len(q),rad,0])+b"".join(w16(list(c)) for c in v)
    b+=b"".join(bytes(ix)+w16([t])+np.round(n*63).astype(np.int8).tobytes()+b"\0" for ix,t,n in q); put("M_"+name,b); print(name,len(v),"corners",len(q),"faces"); assert len(v)<=100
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
put("LANDH",w16(alt)); put("LANDT",tt.astype(np.uint8).tobytes())
flat=np.zeros((64,64),int); fl=np.where((np.add.outer(np.arange(64),np.arange(64))%4==0)&(np.arange(64)[:,None]%2==0),K["STAR"],K["TILE"]); put("FLATH",w16(flat)); put("PLAZAT",fl.astype(np.uint8).tobytes()); put("CITYT",np.full((64,64),K["ASPH"],np.uint8).tobytes())
# ---- track for RACE: 128 places on a closed curve
pt=[]
for i in range(128): a=i*2*math.pi/128; rr_=17500+3600*math.sin(2*a+1)+2300*math.sin(3*a)+1200*math.sin(5*a+2); pt.append((rr_*math.cos(a),-(500+420*math.sin(3*a+1)+260*math.sin(7*a)),rr_*math.sin(a)))
# places at equal distances
q=np.array(pt+[pt[0]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,[0,2]],axis=0),axis=1))]; s=np.linspace(0,d[-1],129)[:-1]; q=np.stack([np.interp(s,d,q[:,k]) for k in range(3)],1); print("track, places of",round(d[-1]/128))
tn=np.roll(q,-1,0)-np.roll(q,1,0); tn/=np.linalg.norm(tn[:,[0,2]],axis=1)[:,None]; put("TRACK",w16([v for i in range(128) for v in (*np.round(q[i]).astype(int),round(tn[i,0]*16383),round(tn[i,2]*16383),0)])); H.append(f"#define TRACKSTEP {round(d[-1]/128)}")
# ---- sound of the 32X's own two channels: a loop of 4 bars, 22 kHz, as pulse widths
RATE=22050; n16=RATE*60//75; NN=int(RATE*(8*16/60)); t_=np.arange(NN)/RATE; loop=np.zeros(NN); beat=8*4/60
for b in range(4):
    for k in (0,7,12,16): 
        f=55*2**(([0,-4,3,-2][b]+k+12)/12); s0=int(b*beat*RATE); e=min(NN,int((b+1)*beat*RATE)); u=np.arange(e-s0)/RATE; loop[s0:e]+=(np.sin(2*np.pi*f*u+1.5*np.sin(2*np.pi*f*1.003*u))+.5*np.sin(2*np.pi*f*2.01*u))*np.minimum(1,u*12)*np.minimum(1,(u[-1]-u)*20)*.12
rn=np.random.default_rng(2).random(NN)*2-1
for k in range(16): s0=int(k*beat/4*RATE); e=min(NN,s0+int(.09*RATE)); u=np.arange(e-s0)/RATE; loop[s0:e]+=(rn[s0:e]-rn[s0-1:e-1] if s0 else rn[s0:e]*0)*np.exp(-u*55)*(.35 if k%4==2 else .16)
CYC=1044; pw=np.clip(CYC/2+loop/np.abs(loop).max()*CYC*.40,4,CYC-4).astype(int); put("PWMLOOP",w16(np.repeat(pw,2)),4); H.append(f"#define PWMLOOP_n {len(pw)}\n#define PWMCYC {CYC}")
while len(SH)&3: SH.append(0)
open(OUT+"/sh.bin","wb").write(SH); print("data for the 32X",len(SH))
open(OUT+"/gen.h","w").write("\n".join(H)+"\n")
