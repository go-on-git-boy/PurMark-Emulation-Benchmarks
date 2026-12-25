# sound.py MUSIC.wav : turns the music of the benchmarks (shared-look/template.tgz, shared/music.wav: RIFFAGE by go-on-git-boy, with the jokes in CROWD)
# into sound.bin: one number from 0 to 15 for every second line, 131 for each picture, 7850 a second, 8 is silence. Needs numpy, scipy
import wave,sys,numpy as np
from scipy import signal as S
R=3579545/3/76/2; N=3000; T=131
w=wave.open(sys.argv[1]); r=w.getframerate(); x=np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,2).mean(1)/32768
f=lambda b,o,k,y: S.sosfilt(S.butter(o,b,k,fs=r,output='sos'),y)
x=f(90,2,'hp',x); x=x+.9*f([900,3200],1,'bp',x); x=f(3500,4,'lp',x)
# how loud each part gets, set by measuring the finished game with level.sh. The result page is silent

G=[float(v) for v in (sys.argv[2].split(',') if len(sys.argv)>2 else '.55,.5,.5,.6,.5'.split(','))]
o=np.full(N*T,8,np.uint8)
for g,(a,t,n) in zip(G,[(0,0,240)]+[(4+10.5*k,240+630*k,630) for k in range(4)]): # every part starts with its own riff, in the console's own time
    c=n*T; at=np.arange(c)/R+a; s=np.interp(at*r,np.arange(len(x)),x,right=0)
    e=np.sqrt(np.maximum(S.sosfiltfilt(S.butter(1,4,fs=R,output='sos'),s*s),1e-10)); m=np.median(e[e>.003]); s=s*np.where(e>m,(m/e)**.7,(m/np.maximum(e,m*.05))**.35)/m
    q=np.tanh(s*g*.5)*7.5; k=0.; d=np.empty(c)
    F=np.minimum(1,np.minimum(np.arange(c),np.arange(c)[::-1])/(R*.02)); q*=F
    for i in range(c): # what rounding takes away is given back to the next number: the hiss moves up where it is heard less
        v=q[i]+k*.5; u=round(v); u=max(-7,min(7,u)); k=max(-1,min(1,v-u)); d[i]=u
    d[np.abs(q)<.25*(np.abs(np.convolve(q,np.ones(9)/9,'same'))<.12)]=0
    o[t*T:t*T+c]=8+d
o.tofile('sound.bin'); print(np.bincount(o,minlength=16))
