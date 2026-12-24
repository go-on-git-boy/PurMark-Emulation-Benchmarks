# gen.py > data.h : tables, pictures, sounds and the little film, all made by the lines below. Needs numpy
import math,re,numpy as np
R=np.random.RandomState(7); o=[]
def arr(n,t,v): o.append(f"static const {t} {n}[]={{"+",".join(str(int(x)) for x in v)+"};")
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
# ---- 256 by 256 with 16 colours each: 16 pictures of 64 by 64
A=np.zeros((256,256),int); pal=[]
def c15(c,stp=0): r,g,b=[min(31,max(0,int(v*31.99))) for v in c]; v=r|g<<5|b<<10|stp<<15; return v or (0x8000 if stp==0 else 0x8000)
def ramp(a,b,stp=0,first0=False): return [0 if first0 and i==0 else c15([a[k]+(b[k]-a[k])*i/15 for k in range(3)],stp) for i in range(16)]
def cell(n,v,p): x,y=n%4*64,n//4*64; A[y:y+64,x:x+64]=np.clip(v,0,15).astype(int); pal.append(p)
def cells(S,cell): # a picture is S by S, drawn with the measures of 64 by 64
 Y,X=np.mgrid[0:S,0:S]*64/S; X=X if S>64 else X.astype(int); Y=Y if S>64 else Y.astype(int); m=int(S>64); n1=fr(S,S,4,20,3+m); n2=fr(S,S,16,30,2+m)
 cell(0,(n1*.4+n2*.6)*15,ramp((.08,.2,.05),(.5,.75,.25)))
 cell(1,(n1*.7+n2*.3)*15,ramp((.2,.16,.13),(.8,.72,.65)))
 cell(2,np.where((X>=30)&(X<34)&(Y<36),15,3+n2*6),ramp((.12,.12,.14),(.62,.62,.66))[:15]+[c15((1,1,.9))])
 b=((Y%16<2)|((X+((Y//16).astype(int)%2)*16)%32<2)); cell(3,np.where(b,1,6+n2*9),ramp((.15,.1,.08),(.85,.5,.35)))
 q=((X%32<1)|(Y%32<1)); riv=((X%32-4)**2+(Y%32-4)**2<3); cell(4,np.where(q,2,np.where(riv,15,8+n1*5)),ramp((.1,.1,.12),(1,1,1)))
 cell(5,np.where((Y>8)&(Y<24)&(X>6)&(X<58),1+(X+Y).astype(int)%13//5*2,np.where((Y>52),2,11+n2*3)),ramp((.05,.05,.1),(1,1,1)))
 d=np.abs(X-31.5)+n2*9; w=np.where(Y<52,(Y%18)*1.0+Y*.3+4,4); cell(6,np.where(d<w,np.where(Y<52,2+n2*12,1),0),[0,c15((.4,.26,.14))]+[c15((.05+i*.02,.2+i*.045,.06+i*.012)) for i in range(14)])
 g=np.clip(1-np.hypot(X-31.5,Y-31.5)/31.5,0,1); cell(7,g*g*15.9,ramp((0,0,0),(1,1,1),1,True))
 q=((X//32+Y//32).astype(int)&1); cell(8,np.where((X%32<1)|(Y%32<1),3,6+q*4+n2*5),ramp((.1,.1,.12),(.95,.92,.85)))
 f=np.full((S,S),12.); f[(np.hypot(X-20,Y-26)<5)|(np.hypot(X-44,Y-26)<5)]=1; f[(Y>42)&(Y<46)&(X>20)&(X<44)]=3; f[Y<12]=4; cell(9,f+n2*2-1,ramp((.12,.08,.05),(1,.95,.9)))
 cell(10,(n1*.6+n2*.5)*15,ramp((.05,.15,.4),(.6,.85,1)))
 s=fr(S,S,4,50,3+m)*g*2.6; cell(11,np.clip(s,0,1)*15.9,ramp((.1,.1,.1),(1,1,1),1,True))
cells(64,cell); B=np.zeros((256,768),int) # and the same 12 pictures at 128 by 128 for the higher levels
def cell2(n,v,p): x,y=n%2*128+n//4*256,n//2%2*128; B[y:y+128,x:x+128]=np.clip(v,0,15).astype(int)
cells(128,cell2); arr("large","u16",[sum(int(B[y,x+k])<<(4*k) for k in range(4)) for y in range(256) for x in range(0,768,4)])
src=open("letters.py").read(); L={m.group(1) or m.group(2):m.group(3) for m in re.finditer(r"(?:'(.)'|\"(.)\"):\"([0-9A-F ]+)\"",src)}
F=np.zeros((64,256),int)
for c in range(32,96):
    v=[int(x,16) for x in L[chr(c)].split()] if chr(c) in L else [0]*7
    k=c-32; x0=k%32*8; y0=k//32*10
    for sh in (1,0):
        for y,r in enumerate(v):
            for x in range(5):
                if r>>(4-x)&1:
                    F[y0+y+1+sh,x0+x+1+sh]=1 if sh else 15
                    if not sh: F[y0+y+1,x0+x+2]=15
A[192:256]=F; pal.append([0,c15((0,0,0))]+[c15((1,1,1))]*14)
arr("atlas","u16",[sum(int(A[y,x+k])<<(4*k) for k in range(4)) for y in range(256) for x in range(0,256,4)]); arr("atlas_pal","u16",sum(pal,[]))
# ---- 256 by 256 with 256 colours: two skies of 256 by 128
def sky(seed,top,low,sun,hill,mist): 
    Y,X=np.mgrid[0:128,0:256]; c=np.clip(fr(256,128,4,seed,5)*2.4-1.05,0,1)*(1-Y/170); s=np.exp(-np.hypot((X-90)/40,(Y-80)/30)); im=np.zeros((128,256,3))
    for k in range(3): im[...,k]=top[k]+(low[k]-top[k])*(Y/127)**1.3+c*.55*(1.0,.95,.9)[k]+s*sun[k]
    h=100-18*fr(256,1,8,seed+9,3)[0]*2+10; m=Y>h[None,:]
    for k in range(3): f=np.clip((Y-h[None,:])/(126-h[None,:]),0,1)**1.3; im[...,k]=np.where(m,hill[k]*(.8+.4*fr(256,128,16,seed+5,2))*(1-f)+mist[k]*f,im[...,k])
    return np.clip(im,0,1)
S=np.vstack([sky(60,(.15,.35,.75),(.75,.85,.95),(.4,.35,.2),(.35,.45,.55),(.784,.843,.922)),sky(80,(.2,.12,.35),(1,.6,.35),(.6,.4,.1),(.25,.16,.25),(.22,.25,.19))])
q=lambda v,n:np.round(v*(n-1)).astype(int); bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; D=np.tile(bay,(64,64)); I=np.clip(S+D[...,None]/6,0,1); i=q(I[...,0],6)*36+q(I[...,1],6)*6+q(I[...,2],6)
arr("sky","u16",[int(i[y,x])|int(i[y,x+1])<<8 for y in range(256) for x in range(0,256,2)]); arr("sky_pal","u16",[c15((k//36/5,k//6%6/5,k%6/5)) if k<216 else 0x8000 for k in range(256)])
# ---- the course: 128 places on a closed bend, seven points across
P=[]
for i in range(128):
    a=i*2*math.pi/128; r=9000+2600*math.sin(2*a+1)+1500*math.sin(3*a)+700*math.sin(5*a+2); P.append((r*math.sin(a),-500*math.sin(2*a)-300*math.sin(5*a),r*math.cos(a)))
T=[]; hd=[]
for i in range(128):
    p,n=P[i-1],P[(i+1)%128]; dx,dz=n[0]-p[0],n[2]-p[2]; l=math.hypot(dx,dz); nx,nz=dz/l,-dx/l; hd.append(round(math.atan2(dx,dz)*512/math.pi)&1023)
    for w,up in ((-2600,-260),(-900,10),(-330,0),(0,0),(330,0),(900,10),(2600,-200)): T+=[P[i][0]+nx*w,P[i][1]+up,P[i][2]+nz*w]
arr("track","s16",T); arr("heading","s16",hd)
# ---- sounds: 16 numbers in 28 steps a block, 4 bit
def adpcm(v,loop):
    out=[]; p1=p2=0.; v=np.concatenate([v,np.zeros(-len(v)%28)]); n=len(v)//28
    for b in range(n):
        best=None
        for f,(k0,k1) in enumerate(((0,0),(60/64,0),(115/64,-52/64))):
            if b==0 and f: continue
            for sh in range(0,13):
                a,c=p1,p2; e=0; N=[]
                for s in v[b*28:b*28+28]:
                    pr=int(a*k0+c*k1); q=max(-8,min(7,round((s-pr)/(1<<(12-sh))))); r=max(-32768,min(32767,pr+q*(1<<(12-sh)))); e+=(r-s)**2; N.append(q&15); c,a=a,r
                if best is None or e<best[0]: best=(e,f,sh,N,a,c)
        _,f,sh,N,p1,p2=best; fl=(1 if b==n-1 else 0)|(2 if loop else 0)|(4 if b==0 else 0) if loop else (1 if b==n-1 else 0)
        out+=[f<<4|sh,fl]+[N[i]|N[i+1]<<4 for i in range(0,28,2)]
    return out
t=np.arange(112*4); w=2*math.pi/112
snd=[sum(np.sin(t*w*k)/k for k in range(1,14))*9000, (np.sin(t*w)+.5*np.sin(2*t*w)+.3*np.sin(3*t*w+1))*14000, np.where(t%112<40,14000,-14000)*1.]
u=np.arange(4200)/22050; snd+=[np.sin(2*math.pi*(50*u+ 60*(1-np.exp(-u*30))/30))*28000*np.exp(-u*18), R.uniform(-1,1,4200)*22000*np.exp(-u*22), R.uniform(-1,1,11200)*24000*np.exp(-np.arange(11200)/3000)]
ad=[]; at=[]
for k,v in enumerate(snd): at.append(len(ad)); ad+=adpcm(v,k<3)
ad+=[0]*(-len(ad)%64); arr("spu","u8",ad); arr("spu_at","u16",at)
# ---- the film: 16 pictures of 160 by 112 for the video unit, in blocks of 8 by 8 (cosines, own table for the steps)
zz=sorted(range(64),key=lambda i:(i//8+i%8,(i%8 if (i//8+i%8)%2==0 else i//8))); Q=[2]+[round(10+2.2*(z//8+z%8)) for z in zz[1:]]; arr("film_q","u8",Q)
C=np.array([[math.cos((2*x+1)*u*math.pi/16)*(math.sqrt(.125) if u==0 else .5) for x in range(8)] for u in range(8)]); arr("film_cos","s16",[min(32767,round(32768*math.cos((2*x+1)*u*math.pi/16)*(math.sqrt(.5) if u==0 else 1))) for u in range(8) for x in range(8)])
def block(b):
    c=(C@b@C.T).ravel(); r=[2<<10|(max(-511,min(511,round(c[0]/2)))&1023)]; run=0
    for k in range(1,64):
        l=max(-511,min(511,round(c[zz[k]]*8/(Q[k]*2))))
        if l==0: run+=1
        else: r.append(run<<10|(l&1023)); run=0
    return r+[0xFE00]
film=[]; fat=[]; NX=[fr(160,112,4,90+k,4) for k in range(2)]
for f in range(16):
    Y,X=np.mgrid[0:112,0:160]; a=f*2*math.pi/16; v=np.roll(NX[0],f*10,1)*.6+np.roll(NX[1],-f*7,0)*.5; d=np.hypot(X-80-30*math.sin(a),Y-56-16*math.cos(a)); im=np.stack([v*150+110*np.exp(-d/18),v*90+40*np.sin(d/6-a*2)+60*np.exp(-d/18),200-v*120+30*np.sin(X/9+a)],-1); im=np.clip(im,0,255); r,g,b=im[...,0],im[...,1],im[...,2]
    l=.299*r+.587*g+.114*b; cb=(b-l)*.564; cr=(r-l)*.713; w=[]
    for x in range(0,160,16):
        for y in range(0,112,16):
            m=lambda p:p[y:y+16,x:x+16].reshape(8,2,8,2).mean((1,3))
            w+=block(m(cr))+block(m(cb))
            for j,i in ((0,0),(0,8),(8,0),(8,8)): w+=block(l[y+j:y+j+8,x+i:x+i+8]-128)
    w+=[0xFE00]*(-len(w)%64); fat.append(len(film)); film+=w
fat.append(len(film)); arr("film_at","u32",fat); o.append("static const u16 film[] __attribute__((aligned(4)))={"+",".join(map(str,film))+"};")
print("/* made by gen.py */\n"+"\n".join(o).replace("static const u16 atlas[]","static const u16 atlas[] __attribute__((aligned(4)))").replace("static const u16 large[]","static const u16 large[] __attribute__((aligned(4)))").replace("static const u16 sky[]","static const u16 sky[] __attribute__((aligned(4)))").replace("static const u8 spu[]","static const u8 spu[] __attribute__((aligned(4)))").replace("u8 film_q[]","u8 film_q[] __attribute__((aligned(4)))").replace("s16 film_cos[]","s16 film_cos[] __attribute__((aligned(4)))"))
import sys
print("film",len(film)*2,"spu",len(ad),file=sys.stderr)
if len(sys.argv)>1:
    from PIL import Image
    Image.fromarray((S*255).astype('uint8')).save(sys.argv[1]+"/sky.png"); Image.fromarray((A*17).astype('uint8')).save(sys.argv[1]+"/atlas.png")
