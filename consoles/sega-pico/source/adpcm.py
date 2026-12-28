# adpcm.py MUSIC.wav [GAIN] : the recording as the Pico's speech chip reads it (uPD7759: 4-bit steps, 16,000 a second). speech.bin, songs.h
# One stream for the title page and one for each scene; the program starts the chip anew at each.
import sys,wave,numpy as np
RATE=16000; f=wave.open(sys.argv[1]); R=f.getframerate(); x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).mean(1)/32768
PARTS=[(0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46)]
def down(x):
    n=int(len(x)*RATE/R); k=RATE/R*.92; h=np.arange(-160,161); h=np.sinc(h*k)*k*np.kaiser(321,7); y=np.convolve(x,h,'same'); return np.interp(np.arange(n)*R/RATE,np.arange(len(y)),y)
GAIN=[float(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else [3.0,4.95,4.5,3.95,4.95]
def soft(q): a=np.abs(q); return np.sign(q)*np.where(a<.7,a,.7+.3*np.tanh((a-.7)/.3))
# how the chip adds up its steps: the numbers are built into it
up=[[0,0,1,2,3,5,7,10],[0,1,2,3,4,6,8,13],[0,1,2,4,5,7,10,15],[0,1,3,4,6,9,13,19],[0,2,3,5,8,11,15,23],[0,2,4,7,10,14,19,29],[0,3,5,8,12,16,22,33],[1,4,7,10,15,20,29,43],[1,4,8,13,18,25,35,53],[1,6,10,16,22,31,43,64],[2,7,12,19,27,37,51,76],[2,9,16,24,34,46,64,96],[3,11,19,29,41,57,79,117],[4,13,24,36,50,69,96,143],[4,16,29,44,62,85,118,175],[6,20,36,54,76,104,144,214]]
D=np.array([r+[-v for v in r] for r in up]); NS=np.clip(np.arange(16)[:,None]+np.array([-1,-1,0,0,1,2,2,3]*2),0,15)
def encode(wave_):
    n=len(wave_); e=np.full(16,1e18); e[0]=0; val=np.zeros(16,np.int64); back=np.zeros((n,16),np.uint8); BIG=1e18
    for i,v in enumerate(wave_):
        c=val[:,None]+D; cost=(e[:,None]+(c-v)**2).ravel(); c=c.ravel(); cost[(c<-256)|(c>255)]=BIG*2
        order=np.argsort(cost,kind='stable')[::-1]; pick=np.full(16,-1); pick[NS.ravel()[order]]=order
        ok=pick>=0; e=np.where(ok,cost[pick],BIG); val=np.where(ok,c[pick],0); back[i]=np.where(ok,pick,0)
    s=int(np.argmin(e)); err=(e[s]/n)**.5; q=np.zeros(n,np.uint8)
    for i in range(n-1,-1,-1): k=back[i,s]; q[i]=k&15; s=k>>4
    return q,err
y=down(x); out=bytearray(); at=[]
for k,(a,b) in enumerate(PARTS):
    at.append(len(out)); w=np.round(soft(y[int(a*RATE):int(b*RATE)]*GAIN[k])*253); w=np.concatenate([w,np.zeros(-len(w)%256)])
    q,err=encode(w); b_=bytearray([255]) # the first byte only wakes the chip
    for i in range(0,len(q),256): b_.append(0x40|320000//RATE-1); b_+=bytes((q[i:i+256:2]<<4|q[i+1:i+256:2]).astype(np.uint8))
    b_+=bytes(1+((len(b_)+1)&1)); out+=b_; print('part',k,len(b_),'bytes, typical error',round(err,1),'of 255')
at.append(len(out)); open('speech.bin','wb').write(out)
open('songs.h','w').write("static const u16 SONG[6]={0,1,2,3,4,99};\nstatic const u32 AT[6]={"+",".join(map(str,at))+"};\n"); print(len(out),'bytes')
