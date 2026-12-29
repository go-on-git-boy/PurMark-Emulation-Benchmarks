# sound.py : the recording as it is, played by two volumes of 0 to 15 together: 31 steps, 9198 (Game Boy) or 18396 (Color) times a second
import numpy as np,wave
from scipy import signal as S
GAIN={0:[4.3,4.1,3.9,4.1,2.3],1:[4.1,3.8,3.8,3.9,2.2]}
MUSIC='music.wav'; CUT=6000 # what is higher than that would come back as hiss
def times(col): # when the samples of one picture come, in points of the display (4194304 a second)
    if not col: return np.stack([np.arange(154)*456.+33*4,np.arange(154)*456.+90*4],1).ravel() # the middle of the time that each volume stays: 40 and 74 cycles
    e=[]
    for y in range(-1,153): n=y+1; e+=[228*y+123+4*(y&1),228*n+11+4*(n&1)+(32 if n%8==0 and 0<n<144 else 16 if n%8==2 and n<136 else 0)] # see frame_gbc
    e=np.array(e+[228*153+123+4.]); return (e[:-1]+e[1:])+48. # the middle of the time that each volume stays
LEV=np.array([2*n+w for n in range(16) for w in (0,3,7,15)]); COD=np.array([n<<4|c<<1 for n in range(16) for c in (0,3,2,1)]) # volume twice, and the wave channel: silent, a quarter, half, whole
NEAR=[int(np.argmin(abs(LEV-v)+.001*np.tile([0,1,2,3],16))) for v in range(46)]; MID=22
# Game Boy: channel 2 and channel 1 take turns, 18396 times a second; the wave channel changes with channel 1. So twice as many steps, and what is above hearing's best range takes the noise
def quiet(col): return bytes([COD[NEAR[MID]]])*308 if col else bytes([7<<4|8|5,8<<4|15])*154
def turns(y): # y: volume from 0 to 45, one value for each half line, channel 1 first
    WV=np.array([0,3,7,15.]); WC=[0,3,2,1]; nA=7; nB=8; w=2; e=0.;  o=bytearray(len(y)); lvl=np.arange(16.)[:,None]+WV[None]; R=np.random.default_rng(3).random(len(y))*.5-.25; Y=y.tolist(); lvl_=lvl.ravel(); WVT=np.tile(WV,16)
    for i,v in enumerate(Y):
        t=v+.35*e*(74/40 if not i&1 else 40/74); nx=Y[i+1] if i+1<len(Y) else v
        if not i&1: # channel 1 and wave
            c=(lvl_+nB-t-R[i]*.5)**2; r=nx-lvl_; k=int((c+.5*np.maximum(0,np.maximum(-r,r-15))**2+.15*(WVT-WV[w])**2).argmin()); nA,w=k>>2,k&3; o[i]=nA<<4|9|WC[w]<<1 # the lowest bit: a written volume must not go up one by itself before the restart
        else: # channel 2 alone
            nB=min(15,max(0,int(round(t-nA-WV[w]+R[i]*.5)))); o[i]=nB<<4|15
        d=t-(nA+nB+WV[w]); e=max(-2,min(2,d))
    return bytes(o)
def make(col):
    w=wave.open(MUSIC); r=w.getframerate(); x=np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,2).mean(1)/32768; T=times(col); per=70224/4194304; out={}
    fs=4194304/228; x=S.sosfiltfilt(S.butter(6,min(fs*.46,20000) if col else CUT,'lp',fs=r,output='sos'),x)
    if col: x=x+.2*S.sosfilt(S.butter(1,[1500,7000],'bp',fs=r,output='sos'),x) # steps that hold swallow a little of the high part
    for p,start,n in ((4,0,208),(0,4,600),(1,14.5,600),(2,25,600),(3,35.5,600)):
        t=(np.arange(n)[:,None]*per+T[None]/4194304).reshape(-1); y=np.interp(start+t,np.arange(len(x))/r,x)*GAIN[col][p]; TOP=.97
        # what is too high is turned down softly, 3 ms ahead
        pk=np.maximum(1,abs(y)/TOP); w=int(.003*fs); from_=__import__('scipy.ndimage',fromlist=['x']); g=from_.maximum_filter1d(pk,2*w+1); g=from_.gaussian_filter1d(g,w*.6); y=np.clip(y/g,-1,1)*22
        L=len(t); e=np.ones(L); m=int(.12*fs); e[:m]=np.linspace(0,1,m); m2=int(.25*fs); e[-m2:]=np.linspace(1,0,m2); y=y*e+MID
        y[-40:]=MID
        if not col: b=turns((y-MID)*22/22+22); K=len(T); out[p]=[b[i*K:(i+1)*K] for i in range(n)]; print('sound',p,'turned down at most %.1f dB'%(20*np.log10(g.max()))); continue
        q=np.zeros(L,int); e1=e2=0. # what is lost by rounding is given to the next ones, so the noise goes up where it is hard to hear
        c1,c2=(1.2,-.45) if col else (.7,-.1); R=np.random.default_rng(3).random(L)*.5-.25
        for i in range(L):
            v=y[i]+c1*e1+c2*e2; k=NEAR[min(45,max(0,int(v+.5+R[i])))]; d=v-LEV[k]; e2=e1; e1=max(-2,min(2,d)); q[i]=k
        b=COD[q].astype(np.uint8).tobytes(); K=len(T); out[p]=[b[i*K:(i+1)*K] for i in range(n)]; print('sound',p,'turned down at most %.1f dB'%(20*np.log10(g.max())))
    return out
