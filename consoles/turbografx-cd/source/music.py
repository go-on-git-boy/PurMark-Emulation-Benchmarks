# music.py OUT.bin OUT.h : the song in blocks of 32 samples (13983 a second), three samples in two bytes, a volume for every block
import wave,numpy as np,sys,struct
w=wave.open('sound/song-quiet.wav'); x=np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,2).mean(1)/32768; r=w.getframerate(); R=3579545.4545/256
def resamp(x,cut=.46):
    n=int(len(x)*R/r); t=np.arange(n)*r/R; k=np.floor(t).astype(int); o=np.zeros(n); f=R/r*cut*2
    for d in range(-48,49):
        i=k+d; u=t-i; o+=np.where((i>=0)&(i<len(x)),x[np.clip(i,0,len(x)-1)],0)*np.sinc(u*f)*f*np.where(abs(u)<48.5,.5+.5*np.cos(np.pi*u/48.5),0)
    return o
import os
LOUD=float(os.environ.get('LOUD','3.28'))
y=resamp(x)*LOUD; a=np.abs(y); y=np.where(a>.6,np.sign(y)*(.6+.4*np.tanh((a-.6)/.4)),y)
out=bytearray(); starts=[]; lens=[]; F=59.826
segs=[(0,240/F+.05)]+[(4+10.5*i,630/F+.02) for i in range(4)]+[(46,.05)]; nb=0
for s,l in segs:
    n=int(l*R/32); q=y[int(s*R):int(s*R)+n*32]; q=np.pad(q,(0,n*32-len(q))).reshape(n,32); starts.append(nb); lens.append(n)
    for b in q:
        pk=np.abs(b).max(); v=int(np.clip(np.floor(-4*np.log2(max(pk,1e-6))),0,30)); g=2**(-v/4); c=np.clip(np.round(b/g*15.5+15.5),0,31).astype(int); c=np.concatenate([c[31:],c[:31],[31-v]])
        if (len(out)&8191)+22>8192: out+=bytes(8192-(len(out)&8191))
        for i in range(0,33,3): s2=int(c[i+2]); out+=bytes((int(c[i])|(s2&7)<<5,int(c[i+1])|(s2>>3)<<5))
        nb+=1
open(sys.argv[1],'wb').write(out); open(sys.argv[2],'w').write('/* made by music.py */\nstatic const u16 mu_at[6]={%s},mu_n[6]={%s};\n'%(','.join(map(str,starts)),','.join(map(str,lens)))); print(nb,'blocks',len(out)>>10,'KB')
