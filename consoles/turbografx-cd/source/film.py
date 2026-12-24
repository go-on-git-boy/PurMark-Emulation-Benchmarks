# film.py PROGRAM : makes film.bin, the film on the disc, from our PlayStation 4 benchmark. PROGRAM is source/pc.c of that game (gcc -O2 -w -DCONSOLE='"ps4.h"' pc.c -lEGL -lGL -lm).
# 160 pictures of 128 by 64 points in four parts, each part with 15 colours of its own. Needs a computer with OpenGL, so the finished file comes with the sources
import subprocess,sys,tempfile,os
import numpy as np
from PIL import Image
from systems import planes22
PARTS=((0,120),(1,60),(2,200),(3,120)); N=40; T=tempfile.mkdtemp(); B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
A=[f"{p}:{s+i*4}" for p,s in PARTS for i in range(N)]
subprocess.run([sys.argv[1],T+"/f"]+A,check=True,stdout=subprocess.DEVNULL,env=dict(os.environ,EGL_PLATFORM="surfaceless"))
out=bytearray(); pals=bytearray()
for p,s in PARTS:
    F=[]
    for i in range(N):
        im=Image.open(f"{T}/f-{p}-{s+i*4:03d}.ppm").convert("RGB"); w,h=im.size; k=round(w/2); F.append(np.asarray(im.crop((0,round(h*.0),w,k)).resize((128,64),Image.BOX),float))
    F=np.stack(F); lo,hi=np.percentile(F,1),np.percentile(F,99.3); F=np.clip((F-lo)*255/(hi-lo),0,255)
    q=Image.fromarray(F[::4].reshape(-1,128,3).astype("uint8")).quantize(24,Image.MEDIANCUT,kmeans=4).getpalette()[:72]
    P=[]
    for c in zip(q[::3],q[1::3],q[2::3]):
        c=tuple(round(v/255*7) for v in c)
        if c not in P and c!=(0,0,0): P.append(c)
    X=F[::4].reshape(-1,3)[::7]
    while len(P)>15: # leave out the colour that is missed least
        D=np.stack([((X-np.array(c)*255/7)**2).sum(1) for c in P]); o=np.sort(D,0); b=D.argmin(0); loss=[(o[1]-o[0])[b==k].sum() for k in range(len(P))]; P.pop(int(np.argmin(loss)))
    P=[(0,0,0)]+P; C=np.array(P)*255/7; d=np.tile(B,(16,32))[None,:,:,None]*34
    G=np.clip(F+d,0,255); I=np.stack([((G-c)**2).sum(3) for c in C]).argmin(0)
    pals+=b"".join((c[1]<<6|c[0]<<3|c[2]).to_bytes(2,"little") for c in (P+[(0,0,0)]*16)[:16])
    for f in I:
        for y in range(0,64,8):
            for x in range(0,128,8): out+=planes22([int(v) for v in f[y:y+8,x:x+8].reshape(-1)])
    if len(sys.argv)>2: Image.fromarray(np.concatenate([C[I[k]].astype("uint8") for k in (0,13,26,39)],1)).resize((1536,192),0).save(f"{sys.argv[2]}-{p}.png")
open("film.bin","wb").write(pals+out); print("film",len(out)//4096,"pictures")
