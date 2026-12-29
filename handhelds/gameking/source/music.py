# music.py CUTFOLDER : RIFFAGE (with the farts of CROWD) for the GameKing's DAC, eight bits, 7500 a second, made from the
# 50 seconds that every PurMark benchmark plays (benchmark-cut-48000.wav). Also writes bare.bin, without the farts, for
# measuring, if benchmark-cut-48000-without-farts.wav is there. Run only when the recording changes. Needs numpy and ffmpeg.
import sys,os,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
for n,out in (("benchmark-cut-48000.wav","music.bin"),("benchmark-cut-48000-without-farts.wav","bare.bin")):
    p=sys.argv[1]+"/"+n
    if not os.path.exists(p): continue
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","7500","-f","f32le","-"],stdout=-1,check=True).stdout
    x=np.frombuffer(raw,"<f4")[:46*7500].astype(float)
    r=np.random.RandomState(1); d=r.rand(len(x))-r.rand(len(x))
    q=np.clip(np.floor(x*127*.88+d*.5+.5),-128,127); q[x==0]=0       # .88: about -20 LUFS from the console
    open(H+"/"+out,"wb").write(q.astype(np.int8).tobytes())
