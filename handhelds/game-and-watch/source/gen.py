# gen.py OUT.mgw [CHECK] : draws every picture with the Dreamcast game's own drawing code, cuts the song and packs both with main.lua the way the emulator gw-libretro wants it
import sys,os,struct,subprocess,tempfile,shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import re
H=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.abspath(sys.argv[1]); CHECK=(sys.argv[2] if len(sys.argv)>2 else "22DCF01F").upper()
W,HH=320,240; GROUP=8; STRIP=150; files={}
T=tempfile.mkdtemp(prefix="gw-"); subprocess.run(["bash",H+"/render/build.sh",T+"/draw"],check=True)
# ---- the pictures of the Dreamcast version, 320 by 240: the screen is 640 by 480 there, so every point is four of its points
def draw(part,first,last,every):
    r=subprocess.run([T+"/draw",str(part),str(first),str(last),str(every)],env={**os.environ,"W":str(W),"H":str(HH),"OVER":"4",**({"NOWORDS":"1"} if part==4 else {})},capture_output=True,check=True).stdout
    return np.frombuffer(r,"u1").reshape(-1,HH,W,4)[...,:3].copy()
with ThreadPoolExecutor(os.cpu_count() or 2) as X:
    jobs=[X.submit(draw,k,0,598,2) for k in range(4)]+[X.submit(draw,4,0,238,2),X.submit(draw,5,0,180,2)]; film=[j.result() for j in jobs]
shutil.rmtree(T)
# ---- letters: the Dreamcast game's own (font.h: 96 signs, 12 rows, lowest bit on the left)
FONT=[[int(v) for v in m.split(",")] for m in re.findall(r"\{([\d,]+)\}",open(H+"/dreamcast/font.h").read()) if m.count(",")==11][:96]
assert len(FONT)==96
def rgb(h): return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.uint8)
GREY,BONE,GOLD,ROSE,DARK=map(rgb,("b8a8b0","f0e4c8","ffd040","e0708c","1a0a12"))
def mask(s,k=1): # the dots of a line of text, 7 points from sign to sign
    m=np.zeros((12,len(s)*7+1),bool)
    for i,ch in enumerate(s):
        for y,v in enumerate(FONT[ord(ch)-32]):
            for x in range(8):
                if v>>x&1: m[y,i*7+x]=True
    return m.repeat(k,0).repeat(k,1)
def write(a,x,y,s,c,k=1,shadow=False):
    m=mask(s,k); h,w=m.shape
    if shadow: a[...,y+1:y+1+h,x+1:x+1+w,:][...,m,:]=(a[...,y+1:y+1+h,x+1:x+1+w,:][...,m,:]*.37).astype(np.uint8)
    a[...,y:y+h,x:x+w,:][...,m,:]=c
def middle(a,y,s,c,k=1): write(a,(W-len(s)*7*k)//2+1,y,s,c,k,True)
# the thin bar at the top right of a scene (500,26,116,10 of 640 by 480)
for k in range(4):
    for i,f in enumerate(film[k]):
        f[13:18,250:308]=(f[13:18,250:308]*.25+rgb("140810")*.75).astype(np.uint8); f[14:17,251:251+round(56*i*2/600)]=GOLD
# the title: the big name and the cat are the Dreamcast's; the small words are written here, sharp, and the two lines under the cat stand a clear gap below its chin
for f in film[4]:
    middle(f,37,"EMULATION BENCHMARKS",BONE); middle(f,212,"GAME & WATCH",BONE); middle(f,224,"YOU ARE BEING MEASURED",ROSE); write(f,8,228,"VERSION 3",GREY)
# the result page: the panel and every word that is always the same stand in the picture; the numbers are written by the game
res=film[5]
res[:,31:229,18:302]=ROSE; res[:,33:227,18:302]=DARK
middle(res,38,"YOU HAVE BEEN MEASURED",GOLD)
for x,s in ((28,"SCENE"),(84,"REAL FPS"),(148,"LOWEST"),(198,"SPEED"),(240,"GAME FPS")): write(res,x,57,s,GREY)
for i,n in enumerate(("FLIGHT","RACE","CROWD","BATTLE")): write(res,28,70+i*12,n,BONE)
write(res,68,152,"LAST TIME",GREY); write(res,68,164,"BEST SCORE",GREY); write(res,68,178,"SAME RUN CHECK",GREY)
middle(res,203,"PurMark Emulation Benchmarks",GREY); middle(res,214,"GAME & WATCH, VERSION 3",GREY)
# ---- the emulator's own form of a picture: in every row, runs of points that are there or see-through
def pic(name,c,there=None):
    """c: h by w numbers of 565 colours; there: which points are drawn (all, if not said)"""
    h,w=c.shape; assert h<65536; rows=[]; used=0; big=c.astype(">u2")
    for y in range(h):
        if there is None: rows.append(struct.pack(">HHH",1,1,4<<13|w)+big[y].tobytes()); used+=w; continue
        t=there[y]; edge=np.flatnonzero(t[1:]!=t[:-1])+1; at=[0,*edge.tolist(),w]; r=[]; n=0
        for a,b in zip(at,at[1:]):
            n+=1
            if t[a]: r.append(struct.pack(">H",4<<13|(b-a))+big[y,a:b].tobytes()); used+=b-a
            else: r.append(struct.pack(">H",b-a))
        rows.append(struct.pack(">HH",1,n)+b"".join(r))
    off=np.cumsum([0]+[len(r) for r in rows[:-1]]).astype(">u4").tobytes()
    files[name]=struct.pack(">HHI",w,h,used)+off+b"".join(rows)
def c565(a): a=a.astype(np.uint32); return ((a[...,0]*31+127)//255<<11|(a[...,1]*63+127)//255<<5|(a[...,2]*31+127)//255).astype(np.uint16)
def channels(c): c=c.astype(np.int32); return c>>11,c>>5&63,c&31
def closed(m,gap=2): # a gap of one or two points costs more than the points themselves
    for g in range(1,gap+1):
        inside=m[:,:-g-1]&m[:,g+1:]
        for j in range(1,g+1): m[:,j:j+inside.shape[1]]|=inside
    return m
# a film: one whole picture for every group of 8 (the one in its middle), and for each picture only the points that differ from it by more than one step of colour
info={}
for n,a in zip(("flight","race","crowd","battle","title","results"),film):
    c=c565(a); keys=[]; deltas=[]; there=[]
    for g in range(0,len(c),GROUP):
        key=c[min(g+GROUP//2,len(c)-1)]; keys.append(key); k3=channels(key)
        for f in c[g:g+GROUP]:
            r,gg,b=channels(f); m=closed((np.abs(r-k3[0])>1)|(np.abs(gg-k3[1])>2)|(np.abs(b-k3[2])>1)); deltas.append(np.where(m,f,0)); there.append(m)
    pic(n+"_k",np.concatenate(keys))
    for i in range(0,len(c),STRIP): pic(f"{n}_d{i//STRIP}",np.concatenate(deltas[i:i+STRIP]),np.concatenate(there[i:i+STRIP]))
    info[n]=len(c)
    print(n,len(c),"pictures,",sum(len(v) for x,v in files.items() if x.startswith(n+"_"))//1024,"KB unpacked",flush=True)
pic("back",np.zeros((HH,W),np.uint16))
# ---- the pictures of words the game writes: every line twice as dots with a soft dark edge below
def words(name,s,c,k=1):
    m=mask(s,k); h,w=m.shape; there=np.zeros((h+1,w+1),bool); there[1:,1:]=m; col=np.where(there,c565(DARK),0); col[:h,:w][m]=c565(c); there[:h,:w]|=m
    pic(name,col,there)
for cn,c in (("g",GOLD),("b",BONE),("y",GREY),("r",ROSE)):
    for ch in "0123456789ABCDEF.%-":
        words(f"{cn}{ord(ch)}",ch,c)
for ch in "0123456789": words(f"G{ord(ch)}",ch,GOLD,2)
words("of","OF 1000",GOLD,2); words("nobody","NOBODY IS LEFT TO FORGIVE YOU.",ROSE); words("other","THE OTHER",ROSE); words("forgive","FORGIVE YOU.",ROSE)
words("right","AS IT SHOULD BE",GREY); words("wrong","NOT AS IT SHOULD BE",ROSE); words("last","LAST",GREY); words("best","BEST",GREY)
# ---- the song, one piece for the title, each scene and the result page, so that each begins with its picture
R=44100
pcm=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",os.environ.get("MUSIC",H+"/music.wav"),"-ac","1","-ar",str(R),"-f","s16le","-"],capture_output=True,check=True).stdout,"<i2")
pcm=np.pad(pcm,(0,max(0,50*R-len(pcm))))[:50*R]
for i,(a,b) in enumerate(((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46),(46,50))): files[f"song{i}.pcm"]=pcm[int(a*R):int(b*R)].astype(">i2").tobytes()
# ---- the program: the emulator reads it bit by bit; all of ours is plain text (sign 111), then the end sign
src=open(H+"/main.lua").read().replace("@CHECK@",CHECK)
for n,v in info.items(): src=src.replace(f"@{n.upper()}@",str(v))
data=src.encode(); assert 0 not in data; bits=[]
for i in range(0,len(data),500):
    bits+=[1,1,1]
    if len(bits)%8==0: bits.append(0)
    for v in data[i:i+500]+b"\0": bits+=[v>>k&1 for k in range(7,-1,-1)]
bits+=[int(c) for c in "11011111111111001001011"]; bits+=[0]*(-len(bits)%8+16); files["main.bs"]=np.packbits(np.array(bits,"uint8")).tobytes()
# ---- everything in one archive (tar, old form). It is not made smaller: the emulator takes bzip2, but then unpacks it twice at every start, and a handheld shows black for long
tar=[]
for n,d in files.items():
    h=bytearray(512); h[:len(n)]=n.encode(); h[100:107]=b"0000644"; h[108:115]=b"0000000"; h[116:123]=b"0000000"; h[124:135]=b"%011o"%len(d); h[136:147]=b"00000000000"; h[148:156]=b" "*8; h[156]=48; h[148:155]=b"%06o\0"%sum(h); tar+=[bytes(h),d,bytes(-len(d)%512)]
tar=b"".join(tar)+bytes(1024); open(OUT,"wb").write(tar); print("files",len(files),"bytes",len(tar))
