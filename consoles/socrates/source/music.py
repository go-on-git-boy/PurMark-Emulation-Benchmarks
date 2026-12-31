"""music.py: the riff, the drums and the microphone's own voice for the console's two tones, 60 steps a second: tone 1, tone 2, loudness 1, loudness 2"""
import numpy as np,os
A=np.load((os.environ.get('RENDER') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sg1000/source'))+'/intv/arr2.npz'); f,a,no,vf,va=(A[n] for n in ('f','a','noise','vf','va')); V=float(os.environ.get('VOL','1'))
LUT=np.array([0,61,100,132,158,183,201,218,233,242,253])/253.
def reg(h): return int(np.clip(round(13982.6/h-1),1,255))
def loud(x): return int(np.abs(LUT-min(1,x)).argmin())
R=bytearray(); aa=a[0]/a[0].max(); nn=no/no.max()
for t in range(2760):
    h=[f[k,min(599,t//5)] for k in range(3)]; w=min(1,aa[t]**.3)*V; v1=loud(w) if aa[t]>.02 else 0; r1=reg(h[0]); r2=reg(h[2]); v2=loud(w) if aa[t]>.02 else 0
    if nn[t]>.35: r2=(255,200,240,170)[t&3]; v2=loud(V*nn[t]**.5) # the drum: a low rattle
    if 1500<=t<2130 and va[t]>.05*va.max(): r2=reg(max(60,vf[t]))+(t&1)*6; v2=loud(.33*V*(va[t]/va.max())**.5)
    R+=bytes([r1,min(255,r2),16+v1 if v1 else 0,16+v2 if v2 else 0])
R[-4:]=bytes(4); RECS=bytes(R)
