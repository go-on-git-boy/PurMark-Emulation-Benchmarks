# pack.py sms|gg : the banks and data.h
import pickle,sys
sys.argv=sys.argv[:2]
import build as b
from build import *
import __main__
A=pickle.load(open(f'{OUT}/all.pkl','rb')); bank=2+45; o=b''; h_=[]; T=[]
for k in range(6):
    S=A[k]; b.SMALL=small()+(eyes(S['B'].two) if k==2 else [np.zeros((8,8),np.uint8)]*4); S['small']=k<4
    if k==1: S['phases']=PH=pickle.load(open(f'{OUT}/road.pkl','rb')) if 0 else S['B'].lowpals
    pb=bank; o+=plate(S); bank+=1; n=600 if k<4 else len(S['B'].up); fl,per=film(S,n); fb=bank; o+=fl; bank+=len(fl)//16384; r=dict(plate=pb,film=fb,per=per,steps=n)
    if k<4:
        ns=len(S['strips']); sz=1+3*ns; sp=16384//sz; q=b''
        for f in range(0,600,sp):
            x=b''.join(bytes([S['cam'][t]])+b''.join(bytes(s[t]) for s in S['strips']) for t in range(f,min(600,f+sp))); q+=x+bytes(16384-len(x))
        r.update(figs=bank,fper=sp,ns=ns,split=S['split']+OY*8,far=int(S['far']*256)); o+=q; bank+=len(q)//16384; h_.append(f"static const u8 INFO{k}[]={{{','.join(f'{a},{u}' for a,u in S['info']) or '0'}}};")
    T.append(r)
P=A[5]['B'].plan; at=A[5]['B'].at
for n,signs,t in P['dy']: h_.append(f"static const u16 D_{n}[]={{{','.join(str(x+at|0x800) for a,c in t for x in (a,c))}}}; /* {signs} */")
h_.append(f"#define RX {P['x0']}\n#define RY {P['y0']}\n"+"".join(f"#define {n}_X {P[k][0]}\n#define {n}_Y {P[k][1]}\n" for n,k in (('FPS','fps'),('LOW','low'),('CHK','chk'),('TOT','tot')) if P[k]))
h_.append("static const Scene SC[6]={"+",\n".join("{%s}"%",".join(str(r.get(k,0)) for k in ('plate','film','per','steps','figs','fper','ns','split','far')) for r in T)+"};\nstatic const u8* const INFO[4]={INFO0,INFO1,INFO2,INFO3};")
h_.append(f"#define BANKS {bank}\n#define FRAME {RATE*34}"); open(f'{OUT}/data.h','w').write("\n".join(h_)+"\n"); open(f'{OUT}/pics.bin','wb').write(o); print('banks',bank)
