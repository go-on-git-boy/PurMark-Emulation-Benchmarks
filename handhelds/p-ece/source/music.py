# music.py BENCHMARK-CUT.wav OUT.adpcm [K] : made music.adpcm once, from the 50 seconds that every PurMark benchmark plays
# (RIFFAGE with the farts of CROWD, shared-look/music/cut.py). Mono, 32000/K a second, 4 bits a sample (IMA). The first 46 seconds.
import sys,wave,subprocess,numpy as np
K=int(sys.argv[3]) if len(sys.argv)>3 else 3
def load(n):
    w=wave.open(n); R=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).mean(1); w.close(); return a,R
a,R=load(sys.argv[1]); ref=load(sys.argv[4])[0] if len(sys.argv)>4 else a.copy()
# one channel changes how loud each scene is: bring every scene to -18 LUFS again (measured on REF, so that a build without farts gets the same)
def lufs(q):
    r=subprocess.run(['ffmpeg','-hide_banner','-f','s16le','-ar',str(R),'-ac','1','-i','-','-af','pan=stereo|c0=c0|c1=c0,ebur128','-f','null','-'],input=np.clip(q,-32768,32767).astype('<i2').tobytes(),capture_output=True).stderr.decode().split('Summary')[-1]
    return float(r.split('I:')[1].split()[0])
for s0,s1,want in ((4,14.5,-18),(14.5,25,-18),(25,35.5,-19.4),(35.5,46,-18)):
    g=10**((want-lufs(ref[int((s0+.5)*R):int((s0+9.5)*R)]))/20); print('gain %.3f'%g); a[int(s0*R):int(s1*R)]*=g
a=np.clip(a,-32000,32000)
rate=32000/K; n=int(46*rate)&~15
# a low pass at .46 of the new rate, then the places in between
h=np.arange(-96,97)*2*.46*rate/R; h=np.sinc(h)*np.hamming(193); h/=h.sum(); b=np.convolve(a,h,'same')
x=np.clip(np.rint(np.interp(np.arange(n)*R/rate,np.arange(len(b)),b)),-32768,32767).astype(int)
STEP=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
IDX=[-1,-1,-1,-1,2,4,6,8]*2
p=0; i=0; out=bytearray(n//2)
for t,v in enumerate(x.tolist()):
    s=STEP[i]; d=v-p; c=0
    if d<0: c=8; d=-d
    if d>=s: c|=4; d-=s
    if d>=s>>1: c|=2; d-=s>>1
    if d>=s>>2: c|=1
    q=(s>>3)+(s if c&4 else 0)+(s>>1 if c&2 else 0)+(s>>2 if c&1 else 0)
    p=max(-32768,min(32767,p-q if c&8 else p+q)); i=max(0,min(88,i+IDX[c]))
    out[t//2]|=c<<(4*(t&1))
open(sys.argv[2],'wb').write(bytes(out)); print(len(out),'bytes')
