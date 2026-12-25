# mus.py FOLDER : four tunes of our own and two noises, made by formula, as m1..m4.ogg, boom.ogg, hit.ogg for Glulx, m1..m4.aif for the Z-machine (needs numpy and ffmpeg)
import numpy as np,subprocess,sys
SR=32000; S=2667; BAR=16*S; N=8*BAR; R=np.random.default_rng(5)
CH=[[57,53,48,55,57,53,55,52],[52,52,57,55,52,50,55,59],[60,57,53,55,60,52,53,55],[50,50,53,48,50,46,48,45]]
LE=["0.2.4...7.4.2.0.","7...4.2.4.7...9.","4.4.7...9.7.4.2.","0...3...2...7..."]
SC=[[0,2,3,5,7,8,10],[0,2,3,5,7,8,10],[0,2,4,5,7,9,11],[0,1,3,5,7,8,10]]
f=lambda n:440*2**((n-69)/12)
def tone(n,l,h,d):
    t=np.arange(l)/SR; w=sum(a*np.sin(2*np.pi*f(n)*k*t) for k,a in h if f(n)*k<SR/2.2); return w*np.exp(-t*d)*np.minimum(1,t*300)*np.minimum(1,(l-np.arange(l))/160)
sq=[(k,1/k) for k in (1,3,5,7,9)]; bs=[(1,1),(2,.5),(3,.35),(4,.15)]; st=[(k,1/k) for k in range(1,9)]; be=[(1,1),(3,.4),(5,.25)]
t=np.arange(9000)/SR; kick=np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*13); sn=(R.uniform(-1,1,6000)*.7+np.sin(2*np.pi*190*t[:6000])*.5)*np.exp(-t[:6000]*22); ha=np.diff(R.uniform(-1,1,1801))*np.exp(-t[:1800]*80)*.6
def out(n,x):
    if n[0]=='m': # AIFF, 22050 values a second, one byte each is too noisy, so two
        import struct; q=np.interp(np.arange(0,len(x),SR/22050),np.arange(len(x)),x); d=(np.clip(q,-1,1)*32000).astype('>i2').tobytes(); r=struct.pack('>HQ',0x400D,22050<<49)
        c=b'COMM'+struct.pack('>IHIH',18,1,len(q),16)+r+b'SSND'+struct.pack('>III',len(d)+8,0,0)+d; open(f"{sys.argv[1]}/{n}.aif",'wb').write(b'FORM'+struct.pack('>I',len(c)+4)+b'AIFF'+c)
    x=(np.clip(x,-1,1)*32000).astype('<i2').tobytes(); subprocess.run(["ffmpeg","-y","-loglevel","error","-f","s16le","-ar",str(SR),"-ac","1","-i","-","-map_metadata","-1","-fflags","+bitexact","-flags:a","+bitexact","-c:a","libvorbis","-serial_offset","1","-q:a","3",f"{sys.argv[1]}/{n}.ogg"],input=x,check=True)
for k in range(4):
    x=np.zeros(N+SR)
    def add(p,w,v): x[p:p+len(w)]+=w*v
    for b in range(8):
        r=CH[k][b]; third=3 if (r-CH[k][0])%12 in ((0,5,7) if k!=2 else (2,4,9)) else 4
        for s in range(16):
            p=b*BAR+s*S
            if s%4==0 or (k==1 and s%4==2): add(p,kick,.5)
            if s%8==4 or (k==3 and s==14): add(p,sn,.32)
            if s%2==0 or k in(1,3): add(p,ha,.16)
            if s%2==0: add(p,tone(r-24+(12 if s%8==6 else 0),S*2-200,bs,5),.3)
            add(p,tone(r+(0,third,7,12)[(s*3+b)%4 if k&1 else s%4],S-100,be if k==2 else st,14),.12)
        for s,c in enumerate(LE[k] if b%4!=3 else LE[k][8:]+LE[k][:8]):
            if c!='.': d=int(c)+b%2*(k!=3); add(b*BAR+s*S,tone(CH[k][0]+12+SC[k][d%7]+12*(d//7),S*3,sq,4),.15)
    x[:SR]+=x[N:]; x=x[:N]; out(f"m{k+1}",x*.8/np.abs(x).max())
n=np.convolve(R.uniform(-1,1,26000),np.ones(24)/24,'same'); n=np.convolve(n,np.ones(12)/12,'same')*np.exp(-np.arange(26000)/SR*5); out("boom",n*.8/np.abs(n).max())
out("hit",np.sin(2*np.pi*(2000*(1-np.exp(-t*12))/12))*np.exp(-t*18)*.5)
