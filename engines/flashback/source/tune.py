"""tune.py: the tunes and sounds of the engine benchmarks, all made here by formula"""
import numpy as np, struct
R=np.random.RandomState
# a tune is a list of (start in 16ths, length, voice, note, loud). voices: 0 lead 1 chords 2 bass 3 drums(36 kick 38 snare 42 hat 46 open hat)
PROG={0:[57,53,48,55],1:[50,58,53,48],2:[52,48,55,50],3:[45,45,53,52]}
def tune(kind=0,bars=16):
    o=[]; r=R(11+kind); sc=[0,3,5,7,10,12,15,17]; root=PROG[kind]; last=4
    for b in range(bars):
        q=root[(b//(2 if kind==1 else 1))%4]; minor=(q%12) in (9,2,4); T=b*16; third=3 if minor else 4
        for i in range(16):
            if i%2==0: o.append((T+i,2 if i%4 else 3,2,q-24+(12 if i in(6,14) else 7 if i==10 and b&1 else 0),105 if i%4==0 else 84))
            a=[0,third,7,12,7,third][(i+b)%6]; o.append((T+i,1,1,q+a+(12 if (i//4+b)%3==2 else 0),58))
        hits=[0,3,6,8,11,14] if b%4!=3 else [0,2,4,6,8,10,12,14]
        for i in hits:
            if r.rand()<.22 and b%4!=3: continue
            last=int(np.clip(last+r.randint(-2,3),0,7)); n=57+sc[last]; 
            if (n-q)%12 in(1,6,11): n-=1 if (n-q)%12!=11 else -1
            o.append((T+i,2+int(r.rand()*2),0,n+12,96))
        for i in range(16):
            if i in(0,8) or (i==10 and b&1): o.append((T+i,1,3,36,112))
            if i in(4,12) or (b%4==3 and i>12): o.append((T+i,1,3,38,104))
            if i%2==0: o.append((T+i,1,3,46 if i==14 else 42,66 if i%4 else 80))
    return sorted(o)
def midi(notes,bpm=132,prog=(81,4,38),loops=1):
    ev=[]; L=(max(n[0] for n in notes)//16+1)*16
    for k in range(loops):
        for t,l,v,n,g in notes:
            c=9 if v==3 else v; ev+=[((t+k*L)*24,1,bytes((0x90|c,n,g))),((t+k*L+l)*24-2,0,bytes((0x80|c,n,0)))]
    ev.sort(key=lambda e:(e[0],e[1])); d=b'\0\xff\x51\x03'+struct.pack('>I',60000000//bpm)[1:]; p=0
    for c,g in enumerate(prog): d+=b'\0'+bytes((0xC0|c,g))+b'\0'+bytes((0xB0|c,7,(100,72,104)[c]))+b'\0'+bytes((0xB0|c,10,(64,40,64)[c]))
    def var(n):
        b=[n&127]; n>>=7
        while n: b.insert(0,n&127|128); n>>=7
        return bytes(b)
    for t,_,b in ev: d+=var(t-p)+b; p=t
    d+=var(max(0,L*loops*24-p))+b'\xff\x2f\0'; return b'MThd'+struct.pack('>IHHH',6,0,1,96)+b'MTrk'+struct.pack('>I',len(d))+d
def wave(notes,rate,bpm=132):
    s=rate*60/bpm/4; L=(max(n[0] for n in notes)//16+1)*16; N=int(L*s); o=np.zeros(N+rate); r=R(5)
    for t,l,v,n,g in notes:
        a=int(t*s); g=g/127
        if v==3:
            if n==36: k=int(rate*.16); x=np.arange(k)/rate; w=np.sin(2*np.pi*(46*x+3.4*(1-np.exp(-x*34))))*np.exp(-x*17)*1.1
            elif n==38: k=int(rate*.15); x=np.arange(k)/rate; w=(r.rand(k)*2-1)*np.exp(-x*24)*.6+np.sin(2*np.pi*185*x)*np.exp(-x*28)*.5
            else: k=int(rate*(.05 if n==42 else .13)); x=np.arange(k)/rate; w=np.diff(np.append(r.rand(k)*2-1,0))*np.exp(-x*(70 if n==42 else 26))*.3
        else:
            f=440*2**((n-69)/12); k=int(l*s*.97); x=np.arange(k)/rate; p=(f*x)%1; e=np.minimum(1,x*220)*np.minimum(1,(k/rate-x)*120)
            w=[lambda:(np.where(p<.5,1,-1)*.5+(2*((f*1.005*x)%1)-1)*.5)*np.exp(-x*2.2)*.34,lambda:(1-4*abs(p-.5))*np.exp(-x*7)*.42,lambda:np.tanh(2.2*np.sin(2*np.pi*p)+.8*(2*p-1))*np.exp(-x*3)*.5][v]()*e
        o[a:a+k]+=w*g
    o[:rate]+=o[N:N+rate]; o=o[:N]; return o/abs(o).max()*.92
def sound(name,rate=11025):
    r=R(sum(map(ord,name))); X=lambda t:np.arange(int(rate*t))/rate; nz=lambda x:r.rand(len(x))*2-1
    def low(w,k):
        c=np.cumsum(np.insert(w,0,0)); q=(c[k:]-c[:-k])/k; return np.append(q,np.zeros(k-1))
    if name=='shot': x=X(.28); w=np.sin(2*np.pi*(900*x-1300*x*x))*np.exp(-x*12)+nz(x)*np.exp(-x*40)*.8
    elif name=='zap': x=X(.24); w=np.sign(np.sin(2*np.pi*(1500*x-2600*x*x)))*np.exp(-x*13)*.6
    elif name=='boom': x=X(.75); w=low(nz(x),7)*3.2*np.exp(-x*5.5)+np.sin(2*np.pi*(80*x-34*x*x))*np.exp(-x*5)
    elif name=='hit': x=X(.13); w=nz(x)*np.exp(-x*46)+np.sin(2*np.pi*220*x)*np.exp(-x*32)
    elif name=='cry': x=X(.42); f=260+90*np.sin(2*np.pi*5*x)-240*x; w=np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/rate))*np.sin(np.pi*x/.42)*.7
    elif name=='fall': x=X(.6); f=330*np.exp(-x*3)+60; w=np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/rate))*np.exp(-x*3.4)*.8
    elif name=='get': x=X(.3); w=np.where(x<.1,np.sin(2*np.pi*880*x),np.sin(2*np.pi*1320*x))*np.exp(-x*7)*.7
    elif name=='engine': x=X(.5); w=np.tanh(2*np.sin(2*np.pi*70*x)+np.sin(2*np.pi*141*x))*.5*np.minimum(1,np.minimum(x,.5-x)*30)
    elif name=='gate': x=X(.6); w=np.sin(2*np.pi*(300*x+700*x*x))*np.sin(np.pi*x/.6)*(.6+.4*np.sin(2*np.pi*22*x))
    elif name=='step': x=X(.08); w=low(nz(x),4)*2*np.exp(-x*50)
    else: x=X(.05); w=np.sin(2*np.pi*660*x)*np.exp(-x*60)
    return np.clip(w/max(1e-6,abs(w).max())*.9,-1,1)
