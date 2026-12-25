# sound.py MUSIC.wav : turns the music of the benchmarks (shared-look/template.tgz, shared/music.wav: RIFFAGE by go-on-git-boy, with the jokes in CROWD) into music.bin, what the console can play.
# 131 samples a picture (one every two lines, 7850 a second), one byte each for the tone channels (psg.c), and behind them one byte a picture for the noise channel, which plays the hiss that the samples can't follow.
# Needs numpy, scipy, gcc. Only for making music.bin again; build.sh uses the finished file
import wave,sys,os,subprocess,tempfile,numpy as np
from scipy import signal as S
R=3579545/456; TICK=262*228/3579545; D=tempfile.mkdtemp(); N=240+630*4; SP=131; WR=2; here=os.path.dirname(os.path.abspath(__file__))
E=lambda n,d: float(os.environ.get(n,d)); GAIN,NOISE,CUT=E('GAIN',.95),E('NOISE',1.05),E('CUT',3500); LEV=[float(v) for v in os.environ.get('LEV','1,1,1,1.05,1').split(',')]
w=wave.open(sys.argv[1]); r=w.getframerate(); x=np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,2).mean(1)/32768
f=lambda s,o,b,k: S.sosfiltfilt(S.butter(o,b,k,fs=r,output='sos'),s)
y=np.zeros(int(N*TICK*r)+r)
for i,(a,t,n) in enumerate([(0,0,240)]+[(4+10.5*k,240+630*k,630) for k in range(4)]): # every scene starts with its own riff, in the console's own time
    s=x[int(a*r):int((a+n*TICK)*r)]*LEV[i]; j=int(t*TICK*r); y[j:j+len(s)]=s
z=f(y,2,75,'hp'); z=z+.9*f(z,1,[1200,3600],'bp'); hi=f(y,2,[4000,11000],'bp')
env=np.sqrt(np.maximum(S.sosfiltfilt(S.butter(1,8,fs=r,output='sos'),z*z),1e-9)); med=np.median(env[env>.02]); g=np.minimum(1.8,(med/env)**.55) # softer places louder, louder ones softer
env0=np.clip(env/(med*.25),0,1); g=g*env0**.3; k=GAIN*g/med
q=S.sosfiltfilt(S.butter(6,CUT,fs=r,output='sos'),np.tanh(z*k)*1.0); q=q[(np.arange(N*SP)*r/R).astype(int)]
q=np.clip(q*1.42,-1.45,1.45)+1.5
up=np.clip(np.arange(N*SP)/(SP*14),0,1); up=up*up*(3-2*up); q*=up; q[-SP*20:]*=np.linspace(1,0,SP*20)**2 # the chip can only be louder than silence: it goes to the middle slowly
P=4; c=len(q)//P; ps=[]
subprocess.run(['gcc','-O3','-march=native',here+'/psg.c','-o',D+'/d','-lm'],check=True); q.astype('<f4').tofile(D+'/w')
subprocess.run([D+'/d',D+'/w',D+'/o',str(E('SHAPE',0)),str(WR)],check=True); b=np.fromfile(D+'/o','u1'); v=np.array([10**(-i/10) for i in range(15)]+[0]); st=np.zeros(3); o=np.zeros(len(b)//WR)
for i,c in enumerate(b): st[c>>5&3]=v[c&15]; o[i//WR]=st.sum()
e=o-q; print('sound to error %.1f dB'%(20*np.log10(q[SP*30:-SP*30].std()/e[SP*30:-SP*30].std())))
hh=np.abs(hi)*0; no=[]
for t in range(N):
    i,j=int(t*TICK*r),int((t+1)*TICK*r); m=np.sqrt((hi[i:j]**2).mean())*k[i:j].mean()*NOISE; no.append(15 if m<.03 else int(np.clip(round(-10*np.log10(min(1,m))),0,15)))
no[0]=15; no[-20:]=[15]*20; print('noise loudness',np.histogram(no,16,(0,16))[0])
out=bytearray()
for t in range(N): out+=bytes(b[t*SP*WR:(t+1)*SP*WR])
open('music.bin','wb').write(out); open('noise.bin','wb').write(bytes(0xF0|v for v in no)); np.save('/tmp/q.npy',np.stack([q,o]))
