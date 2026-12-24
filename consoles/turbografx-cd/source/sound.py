# sound.py PROGRAM : bang.bin, an explosion for the CD unit's sound chip (4 bits a value, 16 kHz), and music.raw, the tune for the disc. PROGRAM is made from music.c
import subprocess,sys,random,math
import numpy as np
R=random.Random(5); n=5600; low=0; X=[]
for i in range(n): low+=(R.uniform(-1,1)-low)*(.55*math.exp(-i/1500)+.08); X.append(low*2.6*math.exp(-i/1700)*min(1,i/20)+.45*math.sin(2*math.pi*(95-i/140)*i/16000)*math.exp(-i/1900))
step=[int(16*1.1**k) for k in range(49)]; adj=[-1,-1,-1,-1,2,4,6,8]; s=0; k=0; out=[]
for x in X:
    d=round(max(-1,min(1,x))*900)-s; q=min(7,abs(d)*4//step[k]); c=q|(8 if d<0 else 0); v=step[k]*(2*q+1)//8; s=max(-2048,min(2047,s-v if d<0 else s+v)); k=max(0,min(48,k+adj[q])); out.append(c)
open("bang.bin","wb").write(bytes(out[i]<<4|out[i+1] for i in range(0,n,2)))
subprocess.run([sys.argv[1],"sound","music48.raw"],check=True); a=np.fromfile("music48.raw","<i2").reshape(-1,2).astype(np.int64)
m=len(a)*147//160; j=np.arange(m)*160; i=j//147; f=j%147; i2=np.minimum(i+1,len(a)-1); b=(a[i]*(147-f)[:,None]+a[i2]*f[:,None])//147 # 48000 to 44100 a second
b=b[:4200*588]; b=np.concatenate([b,np.zeros((4200*588-len(b),2),np.int64)]); e=44100*2; b[-e:]=b[-e:]*np.arange(e,0,-1)[:,None]//e
b.astype("<i2").tofile("music.raw"); print("music",len(b)/44100,"seconds, loudest",abs(b).max())
