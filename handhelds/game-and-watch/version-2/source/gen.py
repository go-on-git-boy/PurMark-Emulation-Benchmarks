# gen.py OUT.mgw [CHECK] [ONLY] : draws all pictures, makes the tune and packs them with main.lua the way the gw-libretro emulator wants it
import sys,os,struct,bz2,math,random
import numpy as np
from PIL import Image,ImageDraw
import art
OUT=sys.argv[1]; CHECK=sys.argv[2] if len(sys.argv)>2 else "7DD9A47B"; ONLY=sys.argv[3] if len(sys.argv)>3 else "9"
W,H=480,360; BW=800; files={}
def pic(name,im,soft=None):
    """one picture in the emulator's own form: runs of points that are see-through, partly see-through or solid"""
    a=np.array(im.convert("RGBA")).astype(int); h,w=a.shape[:2]
    c=(a[...,0]*31//255)<<11|(a[...,1]*63//255)<<5|a[...,2]*31//255; k=np.where(a[...,3]<32,0,np.where(a[...,3]<96,1,np.where(a[...,3]<160,2,np.where(a[...,3]<224,3,4))))
    if soft: k=np.where(k>=2,soft,0)
    rows=[]; used=0
    for y in range(h):
        r=[1,0]; x=0
        while x<w:
            e=x
            while e<w and k[y,e]==k[y,x]: e+=1
            r.append(int(k[y,x])<<13|(e-x)); r[1]+=1
            if k[y,x]: r+=c[y,x:e].tolist(); used+=e-x
            x=e
        rows.append(np.array(r,">u2").tobytes())
    o=0; idx=b""
    for r in rows: idx+=struct.pack(">I",o); o+=len(r)
    files[name]=struct.pack(">HHI",w,h,used)+idx+b"".join(rows)
def img(a): return Image.fromarray(np.clip(a,0,255).astype("uint8"),"RGB")
rng=np.random.default_rng(7)
# ---- land and road: 40 strips of 5 lines, near ones with larger fields
HZ=150; N=42; K=2100.0
def noise(n): # smooth and without a seam
    v=np.zeros((n,n))
    for f in(2,4,8,16,32):
        g=rng.random((f,f)); i=np.arange(n)*f/n; a=i.astype(int); t=(i-a); t=t*t*(3-2*t); g=np.pad(g,((0,1),(0,1)),"wrap")
        u=g[a][:,a]*(1-t)[None]+g[a][:,a+1]*t[None]; d=g[a+1][:,a]*(1-t)[None]+g[a+1][:,a+1]*t[None]; v+=(u*(1-t)[:,None]+d*t[:,None]-.5)/f**.5
    return v
NZ=noise(256)
SW=640 # as wide as a strip is; it may stand up to 160 points to the right
for d in range(N):
    z=K/(d*5+9); per=max(4,round(80*(d*5+9)/(N*5+4)*1.9)); per=min(per,150)
    x=np.arange(SW)
    for v in(0,1):
        a=np.zeros((5,SW,3)); 
        for y in range(5):
            zz=K/(d*5+y+9); u=((x%per)/per*256).astype(int); n=NZ[int(zz*6)%256][u]
            f=(u//128)^v; base=np.where(f[:,None]==1,(74,150,62),(110,186,78)); fade=min(1,(d*5+y)/70); a[y]=base+n[:,None]*(70,60,40); a[y]=a[y]*fade+np.array((150,200,190))*(1-fade)*.8+a[y]*(1-fade)*.2
            if (rng.random()<.5) and per>30:
                for q in range(0,SW,per): a[y,min(SW-1,q+per//3)]=(250,240,120) if v else (250,150,180)
        pic(f"land{d*2+v}",img(a))
        b=a.copy(); w=10+(d*5)*1.12; xx=x-SW/2+.5
        for y in range(5):
            ww=10+(d*5+y)*1.12; road=np.abs(xx)<ww; kerb=(np.abs(xx)<ww*1.13)&~road; line=(np.abs(xx)<ww*.035+.4)&(v==0); tone=(100 if v else 112)+NZ[int(K/(d*5+y+9)*8)%256][((xx/ww*90).astype(int))%256]*46
            b[y][road]=np.stack([tone,tone,tone+8],1)[road]; b[y][kerb]=(225,50,50) if v else (240,240,240); b[y][line]=(250,250,230)
        pic(f"road{d*2+v}",img(b))
# ---- sky and hills
sky=np.zeros((HZ,W,3)); 
for y in range(HZ): sky[y]=np.array((60,120,215))*(1-y/HZ)+np.array((200,228,240))*(y/HZ)
pic("sky",img(sky))
hill=np.zeros((56,SW,4)); x=np.arange(SW)
for k,(c,hh) in enumerate((((120,150,185),38),((92,136,120),24))):
    t=56-hh*(.62+.24*np.sin(x*2*math.pi/160*(1+k)+k)+.14*np.sin(x*2*math.pi/160*(3+k)))
    for y in range(56): m=y>=t; hill[y][m]=(*[q+min(24,0) for q in c],255); s=(y>=t)&(y<t+3); hill[y][s]=(*[min(255,q+45) for q in c],255)
pic("hills",Image.fromarray(hill.astype("uint8"),"RGBA"))
cl=Image.new("RGBA",(128*4,48*4)); d=ImageDraw.Draw(cl)
for a,b,r in((30,30,16),(50,22,20),(74,20,18),(96,30,15),(64,34,14)): d.ellipse(((a-r)*4,(b-r)*4,(a+r)*4,(b+r)*4),fill=(255,255,255,255))
d.rectangle((0,40*4,512,192),fill=(0,0,0,0)); pic("cloud",cl.resize((128,48),Image.BOX),3); pic("cloud2",cl.resize((80,30),Image.BOX),2)
# ---- floor of the crowd: 24 lines each, drawn 80 points wider than needed
for r in range(4):
    a=np.zeros((24,560,3)); x=np.arange(560)
    for y in range(24):
        yy=r*24+y; t=((x//40+yy//48)&1); a[y]=np.where(t[:,None],(196,186,168),(150,160,176))+NZ[(yy*3)%256][(x*2)%160][:,None]*40; e=((x%40)<2)|(yy%48<2); a[y][e]*=.72
    pic(f"floor{r}",img(a))
# ---- the maze: what is behind, and the walls, 4 points wide, 45 heights, two sides, two tones
a=np.zeros((H,W,3))
for y in range(H): a[y]=(np.array((44,48,78))*(1-y/180)+np.array((16,16,26))*(y/180)) if y<180 else np.array((26,22,20))*(1-(y-180)/180)+np.array((116,94,74))*((y-180)/180); a[y]+=(NZ[(y*5)%256][np.arange(W)%256]*18)[:,None]
pic("hall",img(a))
for h in range(45):
    n=(h+1)*8; f=min(1,.28+n/230)
    for s in(0,1):
        for t in(0,1):
            a=np.zeros((n,4,3)); 
            for y in range(n):
                q=y/n*8; r=int(q); c=np.array((186,96,70) if s else (128,72,92))*(1+NZ[(r*31+y*2*8//max(8,n//8))%256][(np.arange(4)*8+t*32)%256]*.7)[:,None]
                c=c*(1.12 if (r+t)&1 else .88); a[y]=(c*.45+30 if q%1<.12 else c)*f
            pic(f"wall{h*4+s*2+t}",img(a))
# ---- things, each with its shadow in the picture
def thing(name,im,n,shade=True):
    o=Image.new("RGBA",(n+n//4,n+max(2,n//8))); s=im.resize((n,n),Image.LANCZOS if n>=48 else Image.BOX)
    if shade: e=Image.new("RGBA",o.size); ImageDraw.Draw(e).ellipse((n//8,o.size[1]-max(3,n//5),n+n//8,o.size[1]-1),fill=(20,30,20,128)); o=e
    k=np.array(s); k[...,3]=np.where(k[...,3]>127,255,0); s=Image.fromarray(k); o.paste(s,(n//8,0),s); pic(name,o)
SZ=(8,12,16,22,30,42,58,80,108)
for i,n in enumerate(SZ): thing(f"tree{i}",art.tree(),n); thing(f"car{i}",art.car(),max(8,n*3//4)); thing(f"robot{i}",art.robot(),n); thing(f"ufo{i}",art.ufo() if i&1 else art.foe(),max(8,n*3//4),False)
for i,b in enumerate((24,12,0,-12,-24)): thing(f"ship{i}",art.ship(b),72,False)
thing("me",art.car(),88)
for k in range(4): thing(f"crit{k}",art.critter(k),48); thing(f"crys{k}",art.crystal(k),24)
thing("flake0",art.flake(),10,False); thing("flake1",art.flake(),16,False); pic("glow",art.spark().resize((40,40),Image.BOX),2); thing("spark",art.spark(),16,False); thing("boom",art.spark(),56,False)
# ---- letters of our own, twice as large, with a dark edge
for c in range(64):
    b=np.array(art.glyph(chr(c+32))).reshape(8,8) if c else np.zeros((8,8),int)
    im=np.zeros((20,18,4),"uint8"); big=b.repeat(2,0).repeat(2,1)
    for dy in(0,2,1):
        for dx in(0,2,1): m=np.zeros((20,18),bool); m[dy:dy+16,dx:dx+16]=big>0; im[m]=(16,20,40,255)
    m=np.zeros((20,18),bool); m[1:17,1:17]=big>0; im[m]=(255,255,255,255); pic(f"l{c}",Image.fromarray(im,"RGBA"))
pic("bar0",Image.new("RGBA",(12,10),(30,40,70,255))); pic("bar1",Image.new("RGBA",(12,10),(255,210,70,255))); pic("back",Image.new("RGB",(BW,H),(24,40,84)))
# ---- the tune, eight bars as one sound that repeats, and two noises
R=44100; B=R*60//150//2; note=lambda k: 440*2**((k-9)/12); mel=[0,4,7,12,11,7,4,7, 2,5,9,14,12,9,5,9, 4,7,11,16,14,11,7,11, 5,9,12,17,16,12,9,5]; bass=[-24,-24,-22,-22,-20,-20,-19,-17]
s=np.zeros(B*32)
def tone(f,n,vol,h): t=np.arange(n)/R; return sum(np.sin(2*math.pi*f*k*t)/k for k in h)*vol*np.minimum(1,t*200)*np.exp(-t*5)*np.minimum(1,(n-np.arange(n))/300)
for i,k in enumerate(mel): s[i*B:(i+1)*B]+=tone(note(k),B,2600,(1,2,3,5))
for i in range(16): s[i*2*B:(i*2+2)*B]+=tone(note(bass[i//2]),2*B,4200,(1,2,3))
def sound(name,a): files[name]=np.clip(a,-32000,32000).astype(">i2").tobytes()
sound("tune.pcm",s); t=np.arange(R//4)/R; sound("zap.pcm",3500*np.sign(np.sin(2*math.pi*(900*t-1500*t*t)))*np.exp(-t*12)); sound("boom.pcm",6000*np.repeat(rng.standard_normal(R//4//6+1),6)[:R//4]*np.exp(-t*14))
# ---- the program: the emulator reads it bit by bit; all of ours is plain text (sign 111), then the end sign
src=open("main.lua").read().replace("@CHECK@",CHECK.upper()).replace("@ONLY@",ONLY)
T=[[round(v*4096) for v in(math.sin(i*math.pi/128),)][0] for i in range(256)]; src=src.replace("@SIN@",",".join(map(str,T)))
r=random.Random(5); m=[[1]*16 for _ in range(16)]
def dig(x,y):
    m[y][x]=0; d=[(2,0),(-2,0),(0,2),(0,-2)]; r.shuffle(d)
    for a,b in d:
        if 0<x+a<15 and 0<y+b<15 and m[y+b][x+a]: m[y+b//2][x+a//2]=0; dig(x+a,y+b)
dig(1,1)
for y in range(1,14):
    for x in range(1,14):
        if (x%4 in(1,2) and y%4 in(1,2)) or r.random()<.3: m[y][x]=0
src=src.replace("@MAZE@",",".join(str(v) for q in m for v in q))
bits=[]
data=src.encode(); assert 0 not in data
for i in range(0,len(data),500):
    bits+=[1,1,1]
    if len(bits)%8==0: bits.append(0)
    for v in data[i:i+500]+b"\0": bits+=[v>>k&1 for k in range(7,-1,-1)]
bits+=[int(c) for c in "11011111111111001001011"]; bits+=[0]*(-len(bits)%8+16); files["main.bs"]=np.packbits(np.array(bits,"uint8")).tobytes()
# ---- everything in one archive (tar, old form), then made smaller
tar=b""
for n,d in files.items():
    h=bytearray(512); h[:len(n)]=n.encode(); h[100:107]=b"0000644"; h[108:115]=b"0000000"; h[116:123]=b"0000000"; h[124:135]=b"%011o"%len(d); h[136:147]=b"00000000000"; h[148:156]=b" "*8; h[156]=48; h[148:155]=b"%06o\0"%sum(h); tar+=bytes(h)+d+bytes(-len(d)%512)
tar+=bytes(1024); open(OUT,"wb").write(bz2.compress(tar,9)); print("pictures",sum(n[-4:] not in(".pcm","n.bs") for n in files),"unpacked",len(tar),"packed",os.path.getsize(OUT))
