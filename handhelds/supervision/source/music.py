# music.py CUTFOLDER : RIFFAGE for the Supervision's sound hardware, four bits a sample, 3906.25 a second, made from the
# 50 seconds that every PurMark benchmark plays. CUTFOLDER holds benchmark-cut-48000.wav and, to treat the farts exactly
# like the music and to measure them, benchmark-cut-48000-without-farts.wav. Writes music.bin (and bare.bin, without the
# farts) beside itself. Run only when the recording changes. Needs numpy and ffmpeg.
# Four bits are coarse and quiet, so the peaks are pressed down (the same gain at every moment for both) and each part
# of the show is turned up to the same loudness.
import sys,os,wave,subprocess,numpy as np
RATE=3906.25; SECS=46; TARGET=-10.5
H=os.path.dirname(os.path.abspath(__file__))
def read(n):
    w=wave.open(sys.argv[1]+'/'+n); R=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768
    k=RATE/R*.92; h=np.arange(-240,241); h=np.sinc(h*k)*k*np.kaiser(481,7); y=np.convolve(x,h,'same')
    n=int(SECS*RATE); return np.interp(np.arange(n)*R/RATE,np.arange(len(y)),y)
full=read('benchmark-cut-48000.wav'); bare=read('benchmark-cut-48000-without-farts.wav'); n=len(full)
# how loud the loudest was lately: at once up, slowly down, looking a little ahead
a=np.abs(full); a=np.max([np.roll(a,-k) for k in range(12)],0); env=np.zeros(n); e=0
for i in range(n): e=max(a[i],e*.996); env[i]=e
def lufs(y):
    o=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar','3906','-ac','1','-i','-','-af','aresample=48000,pan=stereo|c0=c0|c1=c0,ebur128','-f','null','-'],input=y.astype('<f4').tobytes(),capture_output=True).stderr.decode().split('Summary')[-1]
    return float(o.split('I:')[1].split()[0])
soft=lambda y:np.sign(y)*np.where(np.abs(y)<.7,np.abs(y),.7+.3*np.tanh((np.abs(y)-.7)/.3))
gain=np.ones(n)
for a0,b0 in ((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46)):
    s=slice(int(a0*RATE),int(b0*RATE)); w=slice(int((a0+.7)*RATE),int((b0-1.4)*RATE)); G=6.
    for turn in range(5):
        g=G/np.maximum(1,env*G/.35)**.72
        G*=10**((TARGET-lufs(soft(full*g)[w]))/20)
    gain[s]=(G/np.maximum(1,env*G/.35)**.72)[s]
for name,x in (('music.bin',full),('bare.bin',bare)):
    y=soft(x*gain); r=np.random.RandomState(1); dith=(r.rand(n)-r.rand(n))*.35
    out=np.zeros(n+2,np.uint8); err=0.
    for i in range(n):
        v=7.5+y[i]*7.5-err*.5; q=int(min(15,max(0,np.floor(v+dith[i]+.5)))); err=max(-1,min(1,q-v)); out[i]=q
    out[n:]=8; out=out[:(n+2)//2*2]; open(H+'/'+name,'wb').write((out[0::2]<<4|out[1::2]).astype(np.uint8).tobytes())
    z=(np.stack([out>>0],0)[0].astype(float)-7.5)/7.5
    print(name,'loudness of the parts, 0 = full scale:',[lufs(z[int((a0+.7)*RATE):int((b0-1.4)*RATE)]) for a0,b0 in ((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46))])
if True:
    f=soft(full*gain); b=soft(bare*gain); d=f-b; i=np.abs(d)>.01; j=slice(int(25*RATE),int(35.5*RATE))
    m=i[j]; rms=lambda q:np.sqrt(np.mean(q**2))
    print('farts: %.1f dB under the music that plays at the same time (before the four bits)'%(20*np.log10(rms(b[j][m])/rms(d[j][m]))))
