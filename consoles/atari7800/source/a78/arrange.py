"""arrange.py OUT.npz : the recorded track for sound chips. For every 1/12 second the three tones whose sound is nearest to the recording, their loudness 60 times a second,
the noise (drums, pick) and, on a voice of its own, what the microphone says. Needs numpy, scipy"""
import sys,numpy as np,wave
from scipy.signal import stft,resample_poly
from scipy.optimize import nnls
R=48000; w=wave.open('nov/benchmark-cut-48000.wav'); x=np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,2).mean(1)/32768; x=resample_poly(x,1,2); R=24000
HOP=R//60; N=50*60; SL=5; NS=N//SL
def spec(n): f,t,S=stft(x,R,nperseg=n,noverlap=n-HOP,padded=True,boundary='zeros'); return f,abs(S)[:,:N+1]
f8,S8=spec(4096); f2,S2=spec(1024)
# bands: 24 an octave from 40 to 5000
B=40*2**(np.arange(0,24*7)/24.); B=B[B<5200]
def bands(f,S): 
    o=np.zeros((len(B),S.shape[1])); df=f[1]-f[0]
    for i,b in enumerate(B):
        wd=max(b*2**(1/24)-b,df*.9); k=np.maximum(0,1-abs(f-b)/wd); o[i]=np.sqrt((k[:,None]*S**2).sum(0))
    return o
T8=bands(f8,S8)
cand=36*2**(np.arange(0,48*4+1)/48.) # eighth tones, 36 to 580
def square(F0,f,n): # what a square wave looks like in the same bands
    S=np.zeros((len(f),1)); df=f[1]-f[0]; win=lambda d: np.where(abs(d)<2*df,np.cos(np.pi*d/(4*df))**2,0)
    for k in range(1,60,2):
        if F0*k>9000: break
        S[:,0]+=win(f-F0*k)/k
    return bands(f,S)[:,0]
D=np.stack([square(c,f8,4096) for c in cand],1); D/=np.linalg.norm(D,axis=0)
W=(B/200)**.35; W=np.minimum(W,1.6)[:,None]; DW=D*W; DW/=np.linalg.norm(DW,axis=0)
slot=np.stack([T8[:,i*SL:(i+1)*SL].mean(1) for i in range(NS)],1)**.75*W; P=slot/np.maximum(np.linalg.norm(slot,axis=0),1e-6); loud=np.linalg.norm(slot,axis=0)
D75=np.maximum(DW,0)**.75; D75/=np.linalg.norm(D75,axis=0)
def path(score,jump): # best way through: a new tone costs something
    n,m=score.shape; best=np.zeros((n,m)); fr=np.zeros((n,m),int); best[:,0]=score[:,0]
    for t in range(1,m):
        k=int(best[:,t-1].argmax()); st=best[:,t-1]; go=best[k,t-1]-jump; fr[:,t]=np.where(st>=go,np.arange(n),k); best[:,t]=np.maximum(st,go)+score[:,t]
    p=[int(best[:,-1].argmax())]
    for t in range(m-1,0,-1): p.append(int(fr[p[-1],t]))
    return np.array(p[::-1])
G=D75.T@D75; c0=D75.T@P; low=cand<175
s1=np.where(low[:,None],c0,-1); v1=path(s1,.035)
STEPS=[k*4 for k in (3,4,5,6,7,8,9,12,15,16,17,19,24)]; STEPS=[k+d for k in STEPS for d in (0,)] # only intervals a guitar chord has, above the low tone; 0: none
def add(chosen,taken):
    o=np.zeros((len(STEPS),NS))
    for t in range(NS):
        A=D75[:,[p[t] for p in chosen]]; a,_=nnls(A,P[:,t]); e0=np.linalg.norm(P[:,t]-A@a)
        for j,k in enumerate(STEPS):
            i=chosen[0][t]+k
            if i>=len(cand) or taken is not None and taken[t]==k: o[j,t]=-1; continue
            C=np.column_stack([A,D75[:,i]]); a,e=nnls(C,P[:,t]); o[j,t]=e0-e
    return o
k2=np.array(STEPS)[path(add([v1],None),.02)]; v2=v1+k2; k3=np.array(STEPS)[path(add([v1,v2],k2),.02)]; v3=v1+k3
v2=np.minimum(v2,len(cand)-1); v3=np.minimum(v3,len(cand)-1)
V=np.stack([v1,v2,v3]); F=cand[V] # 3 x slots
# loudness of every tone, 60 times a second: the split from the slot, the course from a short window
T2=np.sqrt((S2[(f2>50)&(f2<3000)]**2).sum(0))[:N]; am=np.zeros((3,N)); res=np.zeros(NS)
for t in range(NS):
    A=D75[:,V[:,t]]; a,rr=nnls(A,P[:,t]); res[t]=rr; a=a/max(a.sum(),1e-6); am[:,t*SL:(t+1)*SL]=a[:,None]*T2[None,t*SL:(t+1)*SL]
hi=np.sqrt((S2[(f2>3500)]**2).sum(0))[:N]; med=np.array([np.median(hi[max(0,i-12):i+13]) for i in range(N)]); noise=np.maximum(0,hi-.8*med)
# the microphone
v=np.fromfile('nov/voice.f32','<f4'); v=resample_poly(v,1,2); vf=np.zeros(N); va=np.zeros(N)
for i in range(630):
    s=v[max(0,i*HOP-600):i*HOP+1000]; 
    if len(s)<1600 or np.abs(s).max()<.01: continue
    s=s-s.mean(); a=np.correlate(s,s,'full')[len(s)-1:]; lo,hi_=R//400,R//55; k=lo+int(a[lo:hi_].argmax()); vf[1500+i]=R/k; va[1500+i]=np.sqrt((v[i*HOP:i*HOP+HOP]**2).mean())
np.savez(sys.argv[1],f=F,note=V,a=am,noise=noise,vf=vf,va=va,loud=T2,res=res)
print('left over %.2f'%res[50:].mean(),'changes',[(np.diff(q)!=0).sum() for q in V]); 
for n,a,b in (('FLIGHT',4,14.5),('RACE',14.5,25),('CROWD',25,35.5),('BATTLE',35.5,46)): q=slice(int(a*12)+12,int(a*12)+44); print(n,*(['/'.join('%d'%round(z) for z in F[:,i]) for i in range(q.start,q.stop)]))
