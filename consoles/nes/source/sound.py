# sound.py MUSIC.wav : turns the music of the benchmarks (shared-look/template.tgz, shared/music.wav: RIFFAGE by go-on-git-boy, with the jokes in CROWD) into riffs.bin, what the NES can play.
# The recording goes through the sample channel, one bit for each step, 33144 steps a second. What that channel can't follow (the hiss of drums and strings) is played by the noise channel, one byte for each picture: loudness*16+pitch.
# riffs.bin: 2 bytes length of the samples / 16, the samples, 2760 bytes for the noise. Needs numpy, scipy, gcc. Only for making riffs.bin again; build.sh uses the finished file
import wave,sys,os,subprocess,tempfile,numpy as np
from scipy import signal as S
R=1789773/54; TICK=29780.5/1789773; D=tempfile.mkdtemp(); N=240+630*4
GAIN,NOISE=float(os.environ.get('GAIN','1.25')),float(os.environ.get('NOISE','.85'))
w=wave.open(sys.argv[1]); r=w.getframerate(); x=np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,2).mean(1)/32768
y=np.zeros(int(N*TICK*R)+16)
for a,t,n in [(0,0,240)]+[(4+10.5*k,240+630*k,630) for k in range(4)]: # every scene starts with its own riff, in the console's own time
    s=S.resample_poly(x[int(a*r):int((a+n*TICK)*r)+400],int(round(R)),r); i=int(t*TICK*R); m=min(len(s),int((t+n)*TICK*R)-i,len(y)-i); y[i:i+m]=s[:m]
f=lambda b,o,k: S.sosfilt(S.butter(o,b,k,fs=R,output='sos'),y)
z=S.sosfilt(S.butter(2,130,'hp',fs=R,output='sos'),y); z=z+1.2*S.sosfilt(S.butter(1,[500,2600],'bp',fs=R,output='sos'),z); z=S.sosfilt(S.butter(2,4500,'lp',fs=R,output='sos'),z)
env=np.sqrt(np.maximum(S.sosfiltfilt(S.butter(1,3,fs=R,output='sos'),z*z),1e-12)); med=np.median(env[env>.01]); g=np.where(env>med,(med/env)**.6,1); k=GAIN*31/med; q=np.tanh(z*g*k/50)*50
(np.clip(64+q,2,124)).astype('<f4').tofile(D+'/w'); here=os.path.dirname(os.path.abspath(__file__)); subprocess.run(['gcc','-O3',here+'/dpcm.c','-o',D+'/d'],check=True); subprocess.run([D+'/d',D+'/w',D+'/o','.35'],check=True); b=open(D+'/o','rb').read(); b=b[:len(b)//16*16]
hi=f([2500,10000],2,'bp')*g*k; lo5=f([2500,5000],2,'bp'); hi5=f([5000,10000],2,'bp'); o=[]
for t in range(N):
    i,j=int(t*TICK*R),int((t+1)*TICK*R); v=np.sqrt((hi[i:j]**2).mean())*NOISE; e=np.sqrt((hi5[i:j]**2).mean())/(np.sqrt((lo5[i:j]**2).mean())+1e-9); o.append(int(min(15,round(v)))<<4|(4 if e>.9 else 5 if e>.5 else 6))
open('riffs.bin','wb').write((len(b)//16).to_bytes(2,'little')+b+bytes(o)); print('samples',len(b),'noise loudness',np.histogram([v>>4 for v in o],16,(0,16))[0])
