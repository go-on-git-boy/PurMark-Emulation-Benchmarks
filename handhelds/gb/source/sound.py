# sound.py : the recording as it is, played by two volumes of 0 to 15 together: 31 steps, 9198 (Game Boy) or 18396 (Color) times a second
import numpy as np,wave
from scipy import signal as S
GAIN={0:[4.3,4.1,3.9,4.1,2.3],1:[4.1,3.8,3.8,3.9,2.2]}
MUSIC='music.wav'
def times(col): # when the samples of one picture come, in points of the display (4194304 a second)
    if not col: return np.arange(154)*456.
    t=[]
    for y in range(144):
        pal=y&7==7 and y>>3<17; t+=[y*456+(114 if pal else 80 if y&7==1 and y>>3<17 else 25)*2,y*456+(156 if pal else 139)*2]
    return np.array(t+[143*456+278+228*(k+1) for k in range(20)],float)
LEV=np.array([2*n+w for n in range(16) for w in (0,3,7,15)]); COD=np.array([n<<4|c<<1 for n in range(16) for c in (0,3,2,1)]) # volume twice, and the wave channel: silent, a quarter, half, whole
NEAR=[int(np.argmin(abs(LEV-v)+.001*np.tile([0,1,2,3],16))) for v in range(46)]; MID=22
def quiet(col): return bytes([COD[NEAR[MID]]])*(308 if col else 154)
def make(col):
    w=wave.open(MUSIC); r=w.getframerate(); x=np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,2).mean(1)/32768; T=times(col); per=70224/4194304; out={}
    fs=4194304/456*(2 if col else 1); x=S.sosfiltfilt(S.butter(6,min(fs*.46,20000),'lp',fs=r,output='sos'),x)
    x=x+(.35 if not col else .2)*S.sosfilt(S.butter(1,[1500,4000 if not col else 7000],'bp',fs=r,output='sos'),x) # steps that hold swallow a little of the high part
    for p,start,n in ((4,0,208),(0,4,600),(1,14.5,600),(2,25,600),(3,35.5,600)):
        t=(np.arange(n)[:,None]*per+T[None]/4194304).reshape(-1); y=np.interp(start+t,np.arange(len(x))/r,x)*GAIN[col][p]; TOP=.97
        # what is too high is turned down softly, 3 ms ahead
        pk=np.maximum(1,abs(y)/TOP); w=int(.003*fs); from_=__import__('scipy.ndimage',fromlist=['x']); g=from_.maximum_filter1d(pk,2*w+1); g=from_.gaussian_filter1d(g,w*.6); y=np.clip(y/g,-1,1)*22
        L=len(t); e=np.ones(L); m=int(.12*fs); e[:m]=np.linspace(0,1,m); m2=int(.25*fs); e[-m2:]=np.linspace(1,0,m2); y=y*e+MID
        y[-40:]=MID; q=np.zeros(L,int); e1=e2=0. # what is lost by rounding is given to the next ones, so the noise goes up where it is hard to hear
        c1,c2=(1.2,-.45) if col else (.7,-.1); R=np.random.default_rng(3).random(L)*.5-.25
        for i in range(L):
            v=y[i]+c1*e1+c2*e2; k=NEAR[min(45,max(0,int(v+.5+R[i])))]; d=v-LEV[k]; e2=e1; e1=max(-2,min(2,d)); q[i]=k
        b=COD[q].astype(np.uint8).tobytes(); K=len(T); out[p]=[b[i*K:(i+1)*K] for i in range(n)]; print('sound',p,'turned down at most %.1f dB'%(20*np.log10(g.max())))
    return out
