# sound.py > samples.h : every sound is made here by formula and packed for the sound chip (16 bytes hold 28 values)
import math,random
R=random.Random(7); SR=48000
F=[(0,0),(60,0),(115,-52),(98,-55),(122,-60)]
def pack(x,loop):
    while len(x)%28: x.append(0)
    out=[]; a=b=0; n=len(x)//28
    for k in range(n):
        blk=[max(-30000,min(30000,int(v*26000))) for v in x[k*28:k*28+28]]; best=None
        for f,(c,d) in enumerate(F):
            if k==0 and f: break
            for sh in range(13):
                p,q=a,b; err=0; nib=[]
                for v in blk:
                    pr=(p*c+q*d+32)>>6; st=(1<<12)>>sh; e=v-pr; s=max(-8,min(7,int(round(e/st)) if st else 0)); y=pr+((s<<12)>>sh); y=max(-32768,min(32767,y)); err+=(y-v)**2; nib.append(s&15); q=p; p=y
                    if best and err>=best[0]: break
                else:
                    if best is None or err<best[0]: best=(err,f,sh,nib,p,q)
        _,f,sh,nib,a,b=best; flag=(3 if loop else 1) if k==n-1 else (6 if loop and k==0 else 2 if loop else 0)
        out+=[f<<4|sh,flag]+[nib[i]|nib[i+1]<<4 for i in range(0,28,2)]
    return out
def cyc(f,n,h): return [sum(a*math.sin(2*math.pi*k*i/n*f+p) for k,a,p in h) for i in range(n)]
# loops are 448 values long: 4 waves of 112, that is 428.6 a second
def wave(h): return cyc(4,448,h)
def norm(x): m=max(abs(v) for v in x); return [v/m for v in x]
S={}
S['STR']=(norm(wave([(k,1/k,k*k*.7) for k in range(1,13)])),1)
S['BASS']=(norm(wave([(1,1,0),(2,.5,.4),(3,.35,1),(4,.15,2),(5,.1,.5)])),1)
S['LEAD']=(norm(wave([(k,1/k,0) for k in range(1,16,2)])),1)
S['BELL']=(norm(wave([(1,1,0),(3,.4,0),(5,.25,1),(8,.2,0)])),1)
def env(n,f): return [f(i/SR) for i in range(n)]
def kick(t): return math.sin(2*math.pi*(48*t+9*(1-math.exp(-t*28))))*math.exp(-t*13)
S['KICK']=(env(13000,kick),0)
S['SNARE']=(norm([(R.uniform(-1,1)*.8*math.exp(-i/SR*20)+math.sin(2*math.pi*190*i/SR)*.6*math.exp(-i/SR*28)) for i in range(9800)]),0)
p=[R.uniform(-1,1) for _ in range(4000)]; S['HAT']=(norm([(p[i]-p[i-1])*math.exp(-i/SR*75) for i in range(1,3500)]),0)
def low(x,a):
    o=[];y=0
    for v in x: y+=(v-y)*a; o.append(y)
    return o
S['BOOM']=(norm([v*math.exp(-i/SR*3.2) for i,v in enumerate(low(low([R.uniform(-1,1) for _ in range(44800)],.06),.12))]),0)
n=low([R.uniform(-1,1) for _ in range(28*400)],.12); m=len(n); S['WIND']=(norm([n[i]*min(1,i/1500)+n[i-1500 if i>=1500 else 0]*0 if i>=1500 else n[i]*(i/1500)+n[m-1500+i]*(1-i/1500) for i in range(m-1500-(m-1500)%28)]),1)
S['ENG']=(norm(wave([(1,1,0),(2,.8,1),(3,.5,2),(4,.6,.3),(6,.4,1),(8,.2,2)])),1)
S['ZAP']=(norm([math.sin(2*math.pi*(2400*(1-math.exp(-i/SR*9))/9))*math.exp(-i/SR*7) for i in range(16800)]),0)
print('/* made by sound.py */'); pos=0x2800*2; off=[]; data=[]
for k,(x,l) in S.items():
    d=pack(x,l); off.append((k,pos+len(data))); data+=d
print('enum {'+','.join(k for k,_ in off)+'};\nstatic const unsigned where[]={'+','.join(hex(o) for _,o in off)+'};')
data+=[0]*(-len(data)%64); print('#define SOUNDBYTES %d\nstatic const unsigned short smp[]={'%len(data)+','.join(str(data[i]|data[i+1]<<8) for i in range(0,len(data),2))+'};')
