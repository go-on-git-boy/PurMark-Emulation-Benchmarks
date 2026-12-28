"""track.py music.adp track.bin : the Dreamcast's packed music (4 bits a sample, stereo, 32000 a second) with its sound program's echo, packed anew for the PlayStation 2's sound chip.
The left voice's bytes first, then the right one's, equally long."""
import sys,numpy as np
src=open(sys.argv[1],'rb').read(); end=len(src)&~127
GROW=[230,230,230,230,307,409,512,614]
ch=[[],[]]; value=[0,0]; width=[127,127]; room=[[0]*2048,[0]*2048]; q=0
for c in range(2):
    x,s,r,out,k_=value[c],width[c],room[c],ch[c],q
    for at in range(end):
        n=src[at]>>(c*4); k=n&7; e=(1+2*k)*s>>3
        if n&8: x=max(-32768,x-e)
        else: x=min(32767,x+e)
        s=min(24576,max(127,s*GROW[k]>>8))
        back=r[k_]; y=x+(back>>3); r[k_]=(x>>1)+(back>>2); k_=(k_+1)&2047
        out.append(min(32767,max(-32768,y)))
# the sound chip's own packing: 28 samples in 16 bytes, with one of five guesses and one of 13 steps, the best of all 65 taken
F=np.array([(0,0),(60,0),(115,-52),(98,-55),(122,-60)],np.int64)
C=np.repeat(F[:,0],13); D=np.repeat(F[:,1],13); SH=np.tile(np.arange(13),5); STEP=(4096>>SH).astype(np.int64)
def pack(x):
    x=np.asarray(x,np.int64); x=np.concatenate([x,np.zeros((-len(x))%28,np.int64)]); n=len(x)//28; out=np.zeros((n,16),np.uint8); a=b=0
    nib=np.zeros((65,28),np.int64)
    for k in range(n):
        p=np.full(65,a,np.int64); q=np.full(65,b,np.int64); err=np.zeros(65)
        for i,v in enumerate(x[k*28:k*28+28]):
            pr=(p*C+q*D+32)>>6; s=np.clip((v-pr+(STEP>>1))//STEP,-8,7); y=np.clip(pr+((s<<12)>>SH),-32768,32767); err+=(y-v).astype(float)**2; nib[:,i]=s&15; q=p; p=y
        m=int(np.argmin(err[:13] if k==0 else err)); a=int(p[m]); b=int(q[m])
        out[k,0]=(m//13)<<4|(m%13); out[k,1]=1 if k==n-1 else 0; out[k,2:]=nib[m,0::2]|nib[m,1::2]<<4
    return out.tobytes()
open(sys.argv[2],'wb').write(pack(ch[0])+pack(ch[1]))
