# pics.py DIR : the pictures of the Dreamcast version (DIR/*.rgba, from host/tex.c) in the DS's forms, 16 bytes aligned, and a list of where they are
import sys,os,re; sys.path.insert(0,os.environ.get("PYX",".")); import numpy as np
from PIL import Image
D=sys.argv[1]; from scipy.cluster.vq import kmeans2
def load(n): a=np.fromfile(f"{D}/{n}.rgba","u1"); k=int((len(a)//4)**.5); return a.reshape(k,k,4)
def small(a,w,h): return np.asarray(Image.fromarray(a[...,:3]).resize((w,h),Image.BOX))
def soft(n): # the DS takes the nearest point: thin dark lines far away would be noise
    a=small(load(n),128,128).astype(float)
    for ax in (0,1): a=(np.roll(a,1,ax)+2*a+np.roll(a,-1,ax))/4
    return a.round().astype("u1")
c15=lambda p:(np.clip(np.round(np.asarray(p,float)*31/255),0,31).astype(int)*[1,32,1024]).sum(-1).astype("<u2")
blob=b""; names=[]; pals=b""; pn=[]
def add(n,b): global blob; names.append((n,len(blob),len(b))); blob+=b
def pal(n,p,count=256): global pals; pn.append((n,len(pals))); pals+=c15(p).tobytes().ljust(count*2,b"\0")
def pic8(n,im):
    q=Image.fromarray(im).quantize(256,Image.MEDIANCUT,kmeans=2,dither=Image.FLOYDSTEINBERG); p=np.array((q.getpalette()+[0]*768)[:768]).reshape(256,3); add(n,np.asarray(q).tobytes()); pal(n,p)
s=np.concatenate([small(load(f"skin{i}"),128,128).reshape(-1,3) for i in range(8)],1).astype(np.float32); np.random.seed(5); c,l=kmeans2(s,256,iter=20,minit="++",seed=3); add("SKINS",l.astype("u1").tobytes())
for i in range(8): pal(f"SKIN{i}",c[:,i*3:i*3+3])
for n in ("tongue","floor","amp"): pic8(n.upper(),soft(n) if n=="floor" else small(load(n),128,128))
sw=[tuple(map(int,x)) for x in re.findall(r"\{(\d+),(\d+),(\d+)\}",open(D+"/models_ds.h").read().split("swatches")[1])]; m=np.zeros((64,64,3),"u1")
for i,x in enumerate(sw): m[i//8*8:i//8*8+8,i%8*8:i%8*8+8]=x
pic8("MAP",m)
for i in (0,1,3): pic8(f"SKY{i}",small(load(f"sky{i}"),256,128))
def a5(n,src,w,h,grey=1): a=np.asarray(Image.fromarray(load(src)[...,3]).resize((w,h),Image.BOX)).astype(int); add(n,((a*31//255)<<3|7).astype("u1").tobytes())
a5("GLOW","glow",64,64); a5("SMOKE","smoke",64,64); pal("WHITES",[[255]*3]*8,8)
pal("FIRES",[[90,10,0],[170,30,0],[230,70,0],[255,120,0],[255,160,20],[255,200,60],[255,230,120],[255,255,200]],8)
def pic4(n,src,w,h):
    a=load(src); al=np.asarray(Image.fromarray(a[...,3]).resize((w,h),Image.BOX))>110; q=Image.fromarray(small(a,w,h)).quantize(15,Image.MEDIANCUT,kmeans=2); i=np.where(al,np.asarray(q)+1,0); add(n,(i[:,::2]|i[:,1::2]<<4).astype("u1").tobytes()); pal(n,np.vstack([[0,0,0],np.array((q.getpalette()+[0]*48)[:45]).reshape(15,3)]),16)
pic4("LID","lid",64,64); pic4("LITTLE","little",32,32)
# the name of the title page, from the picture of the Dreamcast version
g=Image.open("logo.png").convert("RGB"); g=g.resize((128,32),Image.LANCZOS); a=np.asarray(g).astype(int); al=a.max(2)>70; q=g.quantize(15,Image.MEDIANCUT,kmeans=2); i=np.where(al,np.asarray(q)+1,0); add("LOGO",(i[:,::2]|i[:,1::2]<<4).astype("u1").tobytes()); pal("LOGO",np.vstack([[0,0,0],np.array((q.getpalette()+[0]*48)[:45]).reshape(15,3)]),16)
# what is painted anew for every picture is made from these
for n in ("sky0","tongue","wall"): add("RAW_"+n.upper(),(c15(soft(n) if n=="wall" else small(load(n),128,128))|0x8000).astype("<u2").tobytes())
open(D+"/pics.bin","wb").write(blob); open(D+"/pals.bin","wb").write(pals)
open(D+"/pics.h","w").write("".join(f"#define PIC_{n} {a}\n#define LEN_{n} {b}\n" for n,a,b in names)+"".join(f"#define PAL_{n} {a}\n" for n,a in pn)+f"#define PALS {len(pals)}\n")
print(len(blob),len(pals))
