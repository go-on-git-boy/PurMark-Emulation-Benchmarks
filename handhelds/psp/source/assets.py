# assets.py DIR music.wav : pictures (DIR/*.rgba, painted by the Dreamcast version's own code, host/tex.c), models (host/models.h) and music in the PSP's forms
import sys,re,struct,subprocess,numpy as np
from PIL import Image
D=sys.argv[1]; blob=bytearray(); names=[]
def add(n,b,al=64):
    while len(blob)%al: blob.append(0)
    names.append((n,len(blob),len(b))); blob.extend(b)
def load(n): a=np.fromfile(f"{D}/{n}.rgba","u1"); k=int((len(a)//4)**.5); return a.reshape(k,k,4)
def swz(a): h,w=a.shape; return a.reshape(h//8,8,w//16,16).swapaxes(1,2).tobytes() # blocks of 16 by 8, as the graphics unit likes it
def half(a): h,w,c=a.shape; return (a.reshape(h//2,2,w//2,2,c).astype(float).mean((1,3))+.5).astype("u1")
# one byte a point and 256 colors, with smaller copies for far away
def pic8(n,a,levels):
    L=[a[...,:3]]
    for _ in range(levels-1): L.append(half(L[-1]))
    q=Image.fromarray(L[0]).quantize(256,Image.MEDIANCUT,kmeans=2,dither=Image.NONE); p=np.array((q.getpalette()+[0]*768)[:768],"u1").reshape(256,3); b=b""
    for l in L: b+=swz(np.asarray(Image.fromarray(l).quantize(palette=q,dither=Image.FLOYDSTEINBERG if l is L[0] else Image.NONE)).astype("u1"))
    add("T_"+n,b); add("P_"+n,np.hstack([p,np.full((256,1),255,"u1")]).tobytes())
for i in range(8): pic8(f"SKIN{i}",load(f"skin{i}"),4)
for n in ("tongue","floor","amp"): pic8(n.upper(),load(n),5)
pic8("MAP",load("map"),1); pic8("SKY1",load("sky1"),1); pic8("SKY3",load("sky3"),1)
for n in ("glow","smoke"): add("T_"+n.upper(),swz(load(n)[...,3]))
def cover(n): # few colors with cover
    a=load(n); u,i=np.unique(a.reshape(-1,4),axis=0,return_inverse=True); assert len(u)<=256; add("T_"+n.upper(),swz(i.reshape(a.shape[:2]).astype("u1"))); add("P_"+n.upper(),u.astype("u1").tobytes().ljust(1024,b"\0"))
def few(n):
    a=load(n); al=a[...,3]//17; q=Image.fromarray(a[...,:3]).quantize(15,Image.MEDIANCUT,kmeans=2); p=np.array((q.getpalette()+[0]*45)[:45],"u1").reshape(15,3); i=np.asarray(q); p2=np.array([[*p[c%15],v*17] for v in range(16) for c in range(16)],"u1"); add("T_"+n.upper(),swz((al*16+i).astype("u1"))); add("P_"+n.upper(),p2.tobytes())
few("lid"); few("little")
# what is painted anew while it plays is made from these
for n in ("sky0","tongue","wall"): a=load(n).astype(int); add("RAW_"+n.upper(),(a[...,0]>>3|(a[...,1]>>2)<<5|(a[...,2]>>3)<<11).astype("<u2").tobytes())
# models: strips joined to one list of numbers each. A corner: place in the picture, direction, place
src=open("host/models.h").read(); V={}; S={}; out=[]
hf=lambda h: struct.unpack("<e",struct.pack("<H",h))[0]
fl=lambda h: struct.unpack("<f",struct.pack("<I",h<<16))[0]
for m in re.finditer(r"static const MV (\w+)_v\[\]=\{(.*?)\};",src,re.S):
    r=[]
    for q in re.findall(r"\{([^{}]*)\}",m[2]): x=q.split(","); u=int(x[3],16); r.append([*(float(e.rstrip("f")) for e in x[:3]),fl(u>>16),fl(u&65535),float(x[4].rstrip("f")),float(x[5].rstrip("f")),float(x[6].rstrip("f"))])
    V[m[1]]=np.array(r)
for m in re.finditer(r"static const u8 (\w+)_s\[\]=\{(.*?)\};",src,re.S): S[m[1]]=list(map(int,m[2].split(",")))
total=0
for m in re.finditer(r"static const Part (\w+)\[\]=\{(.*?)\};",src,re.S):
    ps=[]
    for a,b,c,d in re.findall(r"\{\w+_v\+(\d+),\w+_s\+(\d+),(\d+),\{([^}]*)\}\}",m[2]):
        a,b,c=int(a),int(b),int(c); st=S[m[1]][b:b+c]; v=V[m[1]][a:a+sum(st)]; s=0
        while np.abs(v[:,:3]).max()/2**s>=.999: s+=1
        key={}; ix=[]; f=0; rows=[]
        for q in st:
            one=[]
            for r in v[f:f+q]:
                t=struct.pack("<2h4b3h",*[int(np.clip(round(x*1024),-32768,32767)) for x in r[3:5]],*[int(round(np.clip(x,-1,1)*127)) for x in r[5:8]],0,*[int(np.clip(round(x/2**s*32768),-32768,32767)) for x in r[:3]])
                if t not in key: key[t]=len(rows); rows.append(t)
                one.append(key[t])
            if ix: ix+=[ix[-1],one[0]]
            ix+=one; f+=q
        add("M",b"".join(rows),16); vo=names.pop()[1]; add("M",np.array(ix,"<u2").tobytes(),16); io=names.pop()[1]; total+=len(ix); ps.append("{%d,%d,%d,%d,{%s}}"%(vo,io,len(ix),s,d))
    out.append(f"static const Part {m[1]}[]={{{','.join(ps)}}};")
open(D+"/models_psp.h","w").write("\n".join(out)+"\n")
# music: the console's own packed form, 28 numbers in 16 bytes, left and right of every piece
RATE=32000; m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[2],"-ar",str(RATE),"-ac","2","-f","s16le","-"],stdout=subprocess.PIPE,check=True).stdout,"<i2").reshape(-1,2)
open(D+"/vag.c","w").write(r'''#include <stdio.h>
#include <stdlib.h>
static const int F[5][2]={{0,0},{60,0},{115,-52},{98,-55},{122,-60}};
int main(int c,char**v){ int n=atoi(v[1]); short*x=calloc(n+28,2); fread(x,2,n,stdin); int a=0,b=0; for(int k=0;k<n;k+=28){ double be=1e30; unsigned char bo[16]={0}; int ba=0,bb=0; for(int f=0;f<5;f++) for(int s=0;s<13;s++){ int p=a,q=b; double e=0; unsigned char o[16]={0}; o[0]=f<<4|s; o[1]=0; for(int i=0;i<28&&e<be;i++){ int w=(p*F[f][0]+q*F[f][1])>>6; int d=x[k+i]-w,u=(d+(s<12?(1<<(11-s)):0))>>(12-s); u=u>7?7:u<-8?-8:u; int r=w+((u<<12)>>s); r=r>32767?32767:r<-32768?-32768:r; e+=(double)(x[k+i]-r)*(x[k+i]-r); q=p; p=r; o[2+i/2]|=(u&15)<<(i&1?4:0); } if(e<be){ be=e; for(int i=0;i<16;i++) bo[i]=o[i]; ba=p; bb=q; } } a=ba; b=bb; if(k+28>=n) bo[1]=1; fwrite(bo,16,1,stdout); } }''')
subprocess.run(["gcc","-O2","-w",D+"/vag.c","-o",D+"/vag"],check=True)
for k,(a,b) in enumerate(((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46))):
    for s in (0,1):
        x=m[int(a*RATE):int(b*RATE),s]; x=x[:len(x)//28*28]*(1.45 if k==0 else 1.7); # the game's own output in PPSSPP is about 6 dB lower than this file
        add(f"MUSIC{k}{'LR'[s]}",subprocess.run([D+"/vag",str(len(x))],input=x.astype("<i2").tobytes(),stdout=subprocess.PIPE,check=True).stdout)
open(D+"/data.bin","wb").write(blob); open(D+"/data.h","w").write("".join(f"#define {n} {a}\n#define {n}_LEN {b}\n" for n,a,b in names)); print(len(blob),"bytes, corners in models",total)
