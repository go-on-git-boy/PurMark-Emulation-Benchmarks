# gen.py > data.h : tables, pictures, sounds, the tune and the little film, all made by the lines below. Needs numpy
import math,re,numpy as np
R=np.random.RandomState(7); o=[]
def arr(n,t,v,al=0): o.append(f"static const {t} {n}[]"+(" __attribute__((aligned(4)))" if al else "")+"={"+",".join(str(int(x)) for x in v)+"};")
arr("sint","s16",[round(4096*math.sin(i*2*math.pi/1024)) for i in range(1280)])
def noise(w,h,px,py,seed): # goes on at the edges
    r=np.random.RandomState(seed).rand(py,px); y,x=np.mgrid[0:h,0:w]; a=x*px/w; b=y*py/h; i=a.astype(int); j=b.astype(int); a=a-i; b=b-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    g=lambda p,q:r[q%py,p%px]; return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b
def fr(w,h,p,s,n=3):
    v=0; k=0
    for i in range(n): v=v+noise(w,h,p<<i,p<<i,s+i)*.55**i; k+=.55**i
    return v/k
# ---- heights of the hills, 64 by 64
H=fr(64,64,4,11,4); H=(H-H.min())/(H.max()-H.min()); H=np.clip((H-.14)*1.3,0,1)**1.1; arr("hills","u8",(H*255).astype(int).ravel())
# ---- 12 pictures of 64 by 64 with 16 colours each, and the two halves of the road; each also at 32, 16 and 8
def c15(c): r,g,b=[min(31,max(0,int(v*31.99))) for v in c]; return 0x8000|r|g<<5|b<<10
def ramp(a,b): return [c15([a[k]+(b[k]-a[k])*i/15 for k in range(3)]) for i in range(16)]
C={}
def cell(n,v,p): C[n]=(np.clip(v,0,15).astype(int),p)
S=64; Y,X=np.mgrid[0:S,0:S]; n1=fr(S,S,4,20); n2=fr(S,S,16,30,2)
cell(0,(n1*.4+n2*.6)*15,ramp((.08,.2,.05),(.5,.75,.25)))
cell(1,(n1*.7+n2*.3)*15,ramp((.2,.16,.13),(.8,.72,.65)))
road=np.where((X>=30)&(X<34)&(Y<36),15,3+n2*6); rp=ramp((.12,.12,.14),(.62,.62,.66))[:15]+[c15((1,1,.9))]; cell(2,road,rp)
b=((Y%16<2)|((X+((Y//16)%2)*16)%32<2)); cell(3,np.where(b,1,6+n2*9),ramp((.15,.1,.08),(.85,.5,.35)))
q=((X%32<1)|(Y%32<1)); riv=((X%32-4)**2+(Y%32-4)**2<3); cell(4,np.where(q,2,np.where(riv,15,8+n1*5)),ramp((.1,.1,.12),(1,1,1)))
cell(5,np.where((Y>8)&(Y<24)&(X>6)&(X<58),1+(X+Y)%13//5*2,np.where((Y>52),2,11+n2*3)),ramp((.05,.05,.1),(1,1,1)))
d=np.abs(X-31.5)+n2*9; w=np.where(Y<52,(Y%18)*1.0+Y*.3+4,4); cell(6,np.where(d<w,np.where(Y<52,2+n2*12,1),0),[0,c15((.4,.26,.14))]+[c15((.05+i*.02,.2+i*.045,.06+i*.012)) for i in range(14)])
g=np.clip(1-np.hypot(X-31.5,Y-31.5)/31.5,0,1); cell(7,np.where(g>.24,1+(g-.24)*19.5,0),[0]+ramp((.38,.38,.38),(1,1,1))[1:])
q=((X//32+Y//32)&1); cell(8,np.where((X%32<1)|(Y%32<1),3,6+q*4+n2*5),ramp((.1,.1,.12),(.95,.92,.85)))
f=np.full((S,S),12.); f[(np.hypot(X-20,Y-26)<5)|(np.hypot(X-44,Y-26)<5)]=1; f[(Y>42)&(Y<46)&(X>20)&(X<44)]=3; f[Y<12]=4; cell(9,f+n2*2-1,ramp((.12,.08,.05),(1,.95,.9)))
cell(10,(n1*.6+n2*.5)*15,ramp((.05,.15,.4),(.6,.85,1)))
s=fr(S,S,4,50)*g*2.6; cell(11,np.where(s>.42,(s-.42)*22+1,0),[0]+ramp((.6,.64,.72),(1,1,1))[1:])
C[12]=(C[2][0][:,:32],rp); C[13]=(C[2][0][:,32:],rp)
tex=[]; at=[]
def put(v):
    at.append(len(tex)); h,w=v.shape; v=v.ravel()
    for i in range(0,h*w,2): tex.append(int(v[i])<<4|int(v[i+1]))
for n in range(14):
    v,_=C[n]
    for k in range(4):
        f=1<<k
        if v.shape[1]//f<8: at.append(at[-1]); continue
        a=v[::f,::f] if n in(6,7,11) else np.round(v.reshape(64//f,f,v.shape[1]//f,f).mean((1,3))).astype(int)
        put(a)
arr("tex","u8",tex,1); arr("tex_at","u16",at); arr("tex_pal","u16",sum((C[n][1] for n in range(12)),[]))
src=open("letters.py").read(); L={m.group(1) or m.group(2):m.group(3) for m in re.finditer(r"(?:'(.)'|\"(.)\"):\"([0-9A-F ]+)\"",src)}
F=[]
for c in range(32,96):
    v=[int(x,16) for x in L[chr(c)].split()] if chr(c) in L else [0]*7; T=np.zeros((10,8),int)
    for sh in (1,0):
        for y,r in enumerate(v):
            for x in range(5):
                if r>>(4-x)&1:
                    T[y+1+sh,x+1+sh]=1 if sh else 15
                    if not sh: T[y+1,x+2]=15
    F+=[int(T[y,x])<<4|int(T[y,x+1]) for y in range(10) for x in range(0,8,2)]
arr("letters","u8",F,1)
# ---- two skies of 256 by 128 and three grounds of 256 by 256 with 256 colours, for the background chip
def sky(seed,top,low,sun,hill,mist):
    Y,X=np.mgrid[-96:128,0:256]; Y0=np.clip(Y,0,127); c=np.clip(fr(256,224,4,seed,5)*2.4-1.05,0,1)*(1-Y/170); s=np.exp(-np.hypot((X-90)/40,(Y-80)/30)); im=np.zeros((224,256,3))
    for k in range(3): im[...,k]=top[k]+(low[k]-top[k])*(Y0/127)**1.3+c*.55*(1.0,.95,.9)[k]+s*sun[k]
    h=100-18*fr(256,1,8,seed+9,3)[0]*2+10; m=Y>h[None,:]
    for k in range(3): f=np.clip((Y-h[None,:])/(126-h[None,:]),0,1)**1.3; im[...,k]=np.where(m,hill[k]*(.8+.4*fr(256,224,16,seed+5,2))*(1-f)+mist[k]*f,im[...,k])
    return np.clip(im,0,1)
S=np.vstack([sky(60,(.15,.35,.75),(.75,.85,.95),(.4,.35,.2),(.35,.45,.55),(.784,.843,.922)),sky(80,(.2,.12,.35),(1,.6,.35),(.6,.4,.1),(.25,.16,.25),(.22,.25,.19))])
qq=lambda v,n:np.round(v*(n-1)).astype(int); bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def dith(I): D=np.tile(bay,(I.shape[0]//4,64)); I=np.clip(I+D[...,None]/6,0,1); return 32+qq(I[...,0],6)*36+qq(I[...,1],6)*6+qq(I[...,2],6)
arr("sky","u8",dith(S).ravel(),1); arr("sky_pal","u16",[0]*32+[c15((k//36/5,k//6%6/5,k%6/5)) for k in range(216)]+[0]*8)
def ground(k):
    a=fr(256,256,4,200+k,5); b=fr(256,256,32,210+k,2); Y,X=np.mgrid[0:256,0:256]
    if k==0: w=np.abs(np.sin((a*9+b*2)*math.pi)); v=.25+.5*w**.5; v=1-v; return 1+np.clip(v*31,0,31),[(.02+.45*t*t,.14+.6*t,.32+.62*t) for t in np.linspace(0,1,32)]
    if k==1: q=((X//64+Y//64)&1); v=.38+q*.22+(b-.5)*.35+(a-.5)*.2; v=np.where((X%64<2)|(Y%64<2),.08,v); return 1+np.clip(v*31,0,31),[(.08+.85*t,.08+.78*t,.1+.68*t) for t in np.linspace(0,1,32)]
    v=.42+(a-.5)*.4+(b-.5)*.2; v=np.where((X%64<2)|(Y%64<2),.1,v); r=((X%64-6)**2+(Y%64-6)**2<7); v=np.where(r,.95,v); z=((X//64)%4==1)&((Y//64)%4==2); st=((X+Y)//11%2==0); v=np.where(z&~r,np.where(st,.85,.12),v); return 1+np.clip(v*31,0,31),[(.1+.62*t,.1+.68*t,.14+.8*t) for t in np.linspace(0,1,32)]
def ceiling(): v=fr(256,256,4,230,5); return 1+np.clip((v-.2)*1.7*31,0,31),[(.42+.5*t,.26+.38*t,.34+.22*t) for t in np.linspace(0,1,32)]
G=[ground(k) for k in range(3)]+[ceiling()]; arr("grounds","u8",np.concatenate([g[0].astype(int).ravel() for g in G]),1); arr("ground_pal","u16",sum(([0]+[c15(c) for c in g[1]]+[0]*31 for g in G),[]))
# ---- the course: 128 places on a closed bend, seven points across
P=[]
for i in range(128):
    a=i*2*math.pi/128; r=9000+2600*math.sin(2*a+1)+1500*math.sin(3*a)+700*math.sin(5*a+2); P.append((r*math.sin(a),-500*math.sin(2*a)-300*math.sin(5*a),r*math.cos(a)))
T=[]; hd=[]
for i in range(128):
    p,n=P[i-1],P[(i+1)%128]; dx,dz=n[0]-p[0],n[2]-p[2]; l=math.hypot(dx,dz); nx,nz=dz/l,-dx/l; hd.append(round(math.atan2(dx,dz)*512/math.pi)&1023)
    for w,up in ((-2600,-260),(-900,10),(-330,0),(0,0),(330,0),(900,10),(2600,-200)): T+=[P[i][0]+nx*w,P[i][1]+up,P[i][2]+nz*w]
arr("track","s16",T); arr("heading","s16",hd)
# ---- the film: 16 pictures of 160 by 112, cut into squares of 4 by 4 that are looked up in a book of 512
im=[]; NX=[fr(160,112,4,90+k,4) for k in range(2)]
for f in range(16):
    Y,X=np.mgrid[0:112,0:160]; a=f*2*math.pi/16; v=np.roll(NX[0],f*10,1)*.6+np.roll(NX[1],-f*7,0)*.5; d=np.hypot(X-80-30*math.sin(a),Y-56-16*math.cos(a)); im.append(np.clip(np.stack([v*150+110*np.exp(-d/18),v*90+40*np.sin(d/6-a*2)+60*np.exp(-d/18),200-v*120+30*np.sin(X/9+a)],-1),0,255))
B=np.round(np.array(im)).astype(np.int64).reshape(16,28,4,40,4,3).transpose(0,1,3,2,4,5).reshape(-1,48); K=B[np.random.RandomState(3).permutation(len(B))[:512]].copy() # whole numbers only: the same on every computer
def near(B,K): return ((K*K).sum(1)[None]-2*(B.astype(float)@K.T.astype(float)).astype(np.int64)).argmin(1)
for it in range(8):
    n=near(B,K)
    for k in range(512):
        if (n==k).any(): K[k]=B[n==k].sum(0)//(n==k).sum()
n=near(B,K); arr("film_book","u16",[c15(K[k,p*3:p*3+3]/255) for k in range(512) for p in range(16)],1); arr("film","u16",n,1)
print("/* made by gen.py */\n"+"\n".join(o))
# ---- sounds for the 68000's program: numbers of 8 bits. Three that go on (112 points a turn), then drum, hiss, bang
t=np.arange(112); w=2*math.pi/112
snd=[sum(np.sin(t*w*k)/k for k in range(1,14))*62, (np.sin(t*w)+.5*np.sin(2*t*w)+.3*np.sin(3*t*w+1))*72, np.where(t%112<40,100,-100)*1.]
u=np.arange(4200)/22050; snd+=[np.sin(2*math.pi*(50*u+ 60*(1-np.exp(-u*30))/30))*125*np.exp(-u*18), R.uniform(-1,1,4200)*115*np.exp(-u*22), R.uniform(-1,1,11200)*120*np.exp(-np.arange(11200)/3000)]
open("wave.bin","wb").write(b"".join(np.clip(np.round(s),-127,127).astype(np.int8).tobytes() for s in snd)); print("tex",len(tex),"wave",sum(map(len,snd)),file=__import__("sys").stderr)
