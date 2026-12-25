# gen.py > data.h : tables, pictures, sounds, models and the little film. Our own ones are made by the lines below, the public domain ones (CC0) lie in cc0/. Needs numpy and Pillow
import math,re,sys,numpy as np
from PIL import Image
import models
R=np.random.RandomState(7); o=[]
def arr(n,t,v): o.append(f"static const {t} {n}[] __attribute__((aligned(4)))={{"+",".join(str(int(x)) for x in v)+"};")
arr("sint","s16",[round(4096*math.sin(i*2*math.pi/1024)) for i in range(1280)])
def noise(w,h,px,py,seed): # goes on at the edges
    r=np.random.RandomState(seed).rand(py,px); y,x=np.mgrid[0:h,0:w]; a=x*px/w; b=y*py/h; i=a.astype(int); j=b.astype(int); a=a-i; b=b-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    g=lambda p,q:r[q%py,p%px]; return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b
def fr(w,h,p,s,n=3):
    v=0; k=0
    for i in range(n): v=v+noise(w,h,p<<i,p<<i,s+i)*.55**i; k+=.55**i
    return v/k
H=fr(64,64,4,11,4); H=(H-H.min())/(H.max()-H.min()); arr("hills","u8",(20+H*200).astype(int).ravel())
def c15(c,stp=0): r,g,b=[min(31,max(0,int(v*31.99))) for v in c]; return (r|g<<5|b<<10|stp<<15) or 0x8000
def ramp(a,b,stp=0,hole=False): return [0 if hole and i==0 else c15([a[k]+(b[k]-a[k])*i/15 for k in range(3)],stp) for i in range(16)]
# ---- 24 pictures of 128 by 128 with 16 colours each: 12 at the top right of the picture memory, 12 below the font and the skies
B=np.zeros((256,1536),int); PAL=[[0]*16 for _ in range(24)]
def cell(n,v,p): x,y=n%2*128+n//4*256,n//2%2*128; B[y:y+128,x:x+128]=np.clip(v,0,15).astype(int); PAL[n]=p
Y,X=np.mgrid[0:128,0:128]; n1=fr(128,128,4,20,4); n2=fr(128,128,16,30,3)
def photo(f): # a public domain photo as steps of light
    a=np.asarray(Image.open('cc0/'+f+'.png').convert('RGB')).astype(float).mean(2); lo,hi=np.percentile(a,3),np.percentile(a,97); return np.clip((a-lo)/(hi-lo),0,1)
cell(0,photo('leather_red_03')*15.9,ramp((.42,.16,.2),(1,.62,.6)))                                                    # skin, the land
g=np.abs(X-63.5)/64; bump=np.sin(X*.9+np.sin(Y*.5)*1.5)*np.sin(Y*.85+np.sin(X*.4)*1.3); cell(1,8+bump*3+n1*4-6*np.exp(-(g*14)**2)-g**6*5,ramp((.4,.08,.16),(1,.62,.68)))   # tongue
st=np.sin(Y*.2+np.sin(X*.1)*2+n1*5); cell(2,9+n2*8-4*(st>.45)-np.where((X*7+Y*3)%11<2,2,0),ramp((.18,.13,.14),(1,1,1)))    # fur with stripes
d=lambda x,y:np.hypot(X-x,Y-y); v=np.full((128,128),3.)+n2*1.5; v[(X<5)|(X>122)|(Y<4)|(Y>123)]=6
for (x,y,r) in ((64,82,40),(64,24,16)):
    q=d(x,y); v=np.where(q<r,12,v); v=np.where(q<r*.88,5+7*q/r,v); v=np.where(q<r*.8,2+8*np.abs(np.sin(q*.35))*.4+3*(q/r),v); v=np.where(q<r*.32,13-7*q/(r*.32),v)
cell(3,v,ramp((.05,.03,.06),(1,.95,.98)))                                                                         # a speaker
cell(4,photo('large_red_bricks')*15.9,ramp((.13,.06,.09),(.82,.44,.38))); cell(5,np.clip(photo('velour_velvet')*8+7+6*np.sin(X*math.pi/16),0,15),ramp((.16,.0,.05),(.95,.12,.24))); cell(6,photo('wood_floor_deck')*15.9,ramp((.14,.06,.07),(.86,.52,.4)))
g=np.clip(1-d(63.5,63.5)/63,0,1); cell(7,g*g*15.9,ramp((0,0,0),(1,1,1),1,True))                                      # a glow
q=np.hypot((X-63.5)/62,(Y-63.5)/60); v=np.where(q<1,2,0)+0*X; v=np.where((q<.96)&(Y>84),3+3*n1,v)                       # an open mouth: throat, tongue, person's teeth
v=np.where((np.hypot((X-63.5)/36,(Y-104)/24)<1)&(q<.97),9+n2*3-3*np.exp(-((X-63.5)/3)**2),v); v=np.where((np.hypot((X-63.5)/7,(Y-44)/16)<1),6,v)
w=(np.abs((X-63.5))%13<1.3)|(q>.985); up=(Y<63-34*np.sqrt(np.clip(1-((X-63.5)/60)**2,0,1))); lo=(Y>76+34*np.sqrt(np.clip(1-((X-63.5)/60)**2,0,1))); v=np.where((q<1)&(up|lo),np.where(w,13,14+(n2>.5)),v)
cell(8,v,[0,0x8000]+[c15((.1+.06*i,.01+.012*i,.05+.022*i)) for i in range(2,9)]+[c15((.62+.07*i,.22+.05*i,.32+.05*i)) for i in range(4)]+[c15((.62,.5,.42)),c15((.95,.9,.76)),c15((1,.96,.86))])
def eye(cx,cy): # a person's eye, stoned: red veins from the edge, a wide pupil, a wet light
    q=np.hypot((X-63.5)/63,(Y-63.5)/63); a=np.arctan2(Y-63.5,X-63.5); v=np.where(q<1,13+(n2>.45)*1.-(q>.86),0); v=np.where((q>.5+.12*np.sin(a*5))&(q<1)&(np.abs(np.sin(a*8+q*4+n1*5))<.2*q),11,v); i=np.hypot(X-cx,Y-cy); v=np.where(i<37,7,v); v=np.where(i<34,8+3*np.abs(np.sin(np.arctan2(Y-cy,X-cx)*11+n1*3)),v); v=np.where(i<21,1,v); return np.where(np.hypot(X-cx-12,Y-cy-6)<6,15,v)
cell(9,eye(63,63),[0,c15((.02,.0,.03))]+[c15((.1,.1,.1))]*5+[c15((.05,.2,.18)),c15((.2,.5,.42)),c15((.3,.66,.52)),c15((.42,.78,.6)),c15((.86,.28,.32)),c15((.93,.56,.56)),c15((.96,.72,.70)),c15((1,.82,.79)),c15((1,1,1))])
cell(10,np.where((X%16<3)|(Y%16<3),3+n2*2,10+n2*4),ramp((.08,.08,.12),(1,1,1)))                                        # the grid of a microphone
cell(11,np.clip(fr(128,128,4,50,4)*g*2.6,0,1)*15.9,ramp((.1,.08,.1),(1,.95,1),1,True))                                  # a cloud
src=open("letters.py").read(); L={m.group(1) or m.group(2):m.group(3) for m in re.finditer(r"(?:'(.)'|\"(.)\"):\"([0-9A-F ]+)\"",src)}
v=np.where(((X//8+Y//8)&1)==1,1,14); v[8:56,18:112]=2
def write(v,t,x,y,sx,sy,c):
    for ch in t:
        for j,h in enumerate(L[ch].split()):
            for i in range(5):
                if int(h,16)>>(4-i)&1: v[y+j*sy:y+j*sy+sy,x+i*sx:x+i*sx+sx]=c
        x+=6*sx
write(v,"SORRY",21,14,3,5,9); v[64:]=14; cell(12,v,[0x8000,c15((.1,.04,.07)),c15((.13,.05,.09))]+[c15((.5,.4,.2))]*6+[c15((1,.8,.25))]*5+[c15((.95,.9,.78))]*2)
q=np.minimum(np.minimum(X%128,127-X%128),np.minimum(Y,127-Y)); dd=np.minimum(np.abs(X-Y),np.abs(X+Y-127)); cell(13,np.where((Y<13)|(Y>114),9+5*np.sin((Y%115)*.24),np.where((np.abs((X+Y)%64-32)<5)|(np.abs((X-Y)%64-32)<5),8,0)),[0]+ramp((.08,.05,.1),(.85,.8,.9))[1:]) # a truss with holes
v=3+n2*3; v[(Y%32)<3]=12; v=np.where((np.abs(Y%32-17)<4)&(np.abs(X-63)<6)&(Y//32%2==1),14,v)
for i in range(7): v[:,10+i*17:12+i*17+(i<3)]=15 if i else 13
p=ramp((.05,.02,.03),(.9,.85,.9)); p[13]=c15((1,.8,.25)); cell(14,v,p)                                              # the neck of the guitar, seven strings
v=np.full((128,128),12.); 
for i in range(0,128,4): v[0:(16 if i%32==0 else 11 if i%16==0 else 7),i:i+1+(i%32==0)]=1
for i,t in enumerate("1237"): write(v,t,i*32+8,16,2,2,1)
v[32:]=12; cell(15,v,ramp((.1,.04,.07),(1,.85,.3)))                                                                  # a measuring tape
f=np.clip(1-np.hypot((X-63.5)/(10+46*(Y/127)**1.2+1),np.maximum(0,(Y-84)/44)),0,1)*np.clip(1.5*fr(128,128,8,70,3)+.2,0,1); cell(16,f**.8*17,[0]+[c15((min(1,.12+i*.09),max(0,i-4)*.085,max(0,i-10)*.12),1) for i in range(1,16)]) # a flame
rl=(Y%32-15.5)/16; ph=((X+np.sqrt(np.clip(1-rl**2,0,1))*5+Y%32*.35)%8)/8; cell(17,(3+9*np.sqrt(np.clip(1-(rl+.25)**2*.8,0,1)))*(.42+.75*np.sin(ph*math.pi)**.8)+1,ramp((.07,.05,.08),(1,1,1))) # a wound string
import logo; lg=np.asarray(logo.picture(64)).astype(int); q=np.zeros((64,256),int); hue=lg[:,:,0]*2+lg[:,:,1]*4+lg[:,:,2]; on=lg[:,:,3]>110; pink=(lg[:,:,2]>lg[:,:,1])&(lg[:,:,0]>150)
q=np.where(on,np.where(lg[:,:,0]<90,1,np.where(pink,13,2+np.clip((lg[:,:,1]-90)*10//150,0,10))),0); cell(18,np.vstack([q[:,:128],q[:,128:]]),[0,c15((.1,.04,.07))]+[c15((min(1,.9+i*.03),.36+i*.058,.10+i*.02 if i<9 else .62)) for i in range(11)]+[c15((.88,.44,.55))]*3)   # the name
def cells(n): return (n%2*128,n//2%2*128,(480+(n>>4))<<6|(20+(n&15)),(13+(n>>2)) if n<12 else 16+10+((n-12)>>2))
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
pack=lambda A:[sum(int(A[y,x+k])<<(4*k) for k in range(4)) for y in range(A.shape[0]) for x in range(0,A.shape[1],4)]
arr("letters","u16",pack(F)); arr("large","u16",pack(B[:,:768])); arr("large2","u16",pack(B[:,768:])); arr("large_pal","u16",sum(PAL,[])); arr("font_pal","u16",[0,c15((.04,.01,.03))]+[c15((1,1,1))]*14)
# ---- two skies of 256 by 128, 128 steps of colour each
bay=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47,(32,64)); YY,XX=np.mgrid[0:128,0:256]
def sky(a,b,c,t): P=[tuple(a[k]+(b[k]-a[k])*i/64 if i<64 else b[k]+(c[k]-b[k])*(i-64)/63 for k in range(3)) for i in range(128)]; return np.clip(t*127+bay*3,0,127).astype(int),[c15(p) for p in P]
cl=fr(256,128,4,60,5); s1,p1=sky((.13,.04,.17),(.62,.22,.31),(.92,.6,.4),(YY/127)**1.25*.95+(cl-.5)*.35*(YY/127)); wv=np.sin((YY+10*np.sin(XX*2*math.pi/128))*.33*(1-YY/300))*(1-YY/127)
s2,p2=sky((.1,.03,.1),(.4,.12,.27),(.93,.42,.37),(YY/127)**1.6*.95+.1+wv*.07+(cl-.5)*.12); I=np.vstack([s1,s2+128]); arr("sky_pic","u16",[int(I[y,x])|int(I[y,x+1])<<8 for y in range(256) for x in range(0,256,2)]); arr("sky_pal","u16",p1+p2)
# ---- the course: 128 places on a closed bend, seven points across
P=[]
for i in range(128):
    a=i*2*math.pi/128; r=9000+2600*math.sin(2*a+1)+1500*math.sin(3*a)+700*math.sin(5*a+2); P.append((r*math.sin(a),-500*math.sin(2*a)-300*math.sin(5*a)-90*math.sin(i*1.5708),r*math.cos(a)))
T=[]; hd=[]
for i in range(128):
    p,n=P[i-1],P[(i+1)%128]; dx,dz=n[0]-p[0],n[2]-p[2]; l=math.hypot(dx,dz); nx,nz=dz/l,-dx/l; hd.append(round(math.atan2(dx,dz)*512/math.pi)&1023)
    for w,up in ((-2600,900),(-900,60),(-430,-20),(0,35),(430,-20),(900,60),(2600,900)): T+=[P[i][0]+nx*w,P[i][1]+up,P[i][2]+nz*w]
arr("track","s16",T); arr("heading","s16",hd)
# ---- sounds: 16 numbers in 28 steps a block, 4 bit
def adpcm(v,loop):
    v=np.concatenate([v,np.zeros(-len(v)%28)]); n=len(v)//28; k0=np.repeat([0,60/64,115/64],13); k1=np.repeat([0,0,-52/64],13); st=np.tile(2.**(12-np.arange(13)),3); p1=p2=0.; out=[]
    for b in range(n):
        a=np.full(39,p1); c=np.full(39,p2); e=np.zeros(39); N=np.zeros((28,39),int)
        for i,s in enumerate(v[b*28:b*28+28]): pr=np.trunc(a*k0+c*k1); q=np.clip(np.rint((s-pr)/st),-8,7); r=np.clip(pr+q*st,-32768,32767); e+=(r-s)**2; N[i]=q; c,a=a,r
        if b==0: e[13:]=1e30
        m=int(np.argmin(e)); p1,p2=a[m],c[m]; N=N[:,m]&15; fl=((1 if b==n-1 else 0)|2|(4 if b==0 else 0)) if loop else (1 if b==n-1 else 0); out+=[m//13<<4|m%13,fl]+[int(N[i]|N[i+1]<<4) for i in range(0,28,2)]
    return out
SR=16000
def pluck(f,t,mute,seed): # a string: a short noise that runs round and gets softer
    sr=48000; n=int(sr/f); r=np.random.RandomState(seed); b=list(np.convolve(r.uniform(-1,1,n),np.ones(3)/3,'same')); y=np.zeros(int(sr*t)); g=mute
    for i in range(len(y)): k=i%n; v=b[k]; y[i]=v; b[k]=g*(.5*v+.5*b[(k+1)%n])
    return y
def biq(x,b,a):
    y=np.zeros(len(x)); x1=x2=y1=y2=0.
    for i,v in enumerate(x): w=b[0]*v+b[1]*x1+b[2]*x2-a[0]*y1-a[1]*y2; x2=x1; x1=v; y2=y1; y1=w; y[i]=w
    return y
def filt(x,kind,f,q=.707,gain=0,sr=48000):
    w=2*math.pi*f/sr; al=math.sin(w)/(2*q); c=math.cos(w); A=10**(gain/40)
    if kind=='lo': b=[(1-c)/2,1-c,(1-c)/2]; a=[1+al,-2*c,1-al]
    elif kind=='hi': b=[(1+c)/2,-1-c,(1+c)/2]; a=[1+al,-2*c,1-al]
    else: b=[1+al*A,-2*c,1-al*A]; a=[1+al/A,-2*c,1-al/A]
    return biq(x,[v/a[0] for v in b],[a[1]/a[0],a[2]/a[0]])
def amp(x,drive,fade): # distortion and the box with the loudspeakers
    x=filt(x,'hi',110); x=filt(x,'peak',800,.8,7); x=np.tanh(x*drive); x=np.tanh(x*2.5+.15); x=filt(x,'hi',75); x=filt(x,'peak',110,1.,5); x=filt(x,'peak',420,.9,-7); x=filt(x,'peak',2600,1.1,6); x=filt(x,'lo',4800); x=filt(x,'lo',5600); n=len(x); f=int(48000*fade); x[n-f:]*=np.linspace(1,0,f)**1.5; x=x[::3]; return x/np.abs(x).max()*30000
A1=55.
chug=amp(pluck(A1,.24,.93,1)+.8*pluck(A1*1.5,.24,.9,2),14,.1); chord=amp(sum(pluck(A1*k,1.5,.9985,3+i) for i,k in enumerate((1,1.5,2))),10,.5); tri=amp(sum(pluck(A1*k,1.5,.9985,8+i) for i,k in enumerate((1,1.414,2.))),10,.5); pick=amp(pluck(A1*4,.16,.985,14)+.7*pluck(A1*4*1.189,.16,.985,15),12,.05)
t=np.arange(int(SR*.24))/SR; kick=np.sin(2*math.pi*(48*t+(150/42)*(1-np.exp(-t*42))))*np.exp(-t*16)*29000; kick[:60]+=R.uniform(-1,1,60)*16000*np.linspace(1,0,60)
t=np.arange(int(SR*.2))/SR; snare=(R.uniform(-1,1,len(t))*np.exp(-t*20)*.8+np.sin(2*math.pi*196*t)*np.exp(-t*30)*.8)*24000; hat=np.diff(R.uniform(-1,1,1401))*np.exp(-np.arange(1400)/260)*13000
t=np.arange(int(SR*1.1))/SR; crash=np.diff(np.append(R.uniform(-1,1,len(t)),0))*np.exp(-t*3.6)*15000; t=np.arange(112*4); w=2*math.pi/112; bass=np.tanh(sum(np.sin(t*w*k)/k for k in range(1,9))*1.5)*22000; tone=(np.sin(t*w)+.4*np.sin(2*t*w)+.2*np.sin(3*t*w+1))*15000
raw=lambda f,g=1:np.clip(np.fromfile('cc0/'+f+'.raw',dtype=np.int8).astype(float)*256*g,-32000,32000)
boom=R.uniform(-1,1,9000)*22000*np.exp(-np.arange(9000)/2300)
snd=[chug,chord,tri,pick,kick,snare,hat,crash,bass,tone,raw('growl',1.4),raw('meow'),raw('mew2'),raw('giggle'),raw('applause'),boom]+[raw(f'joke{k}') for k in range(6)]; LOOP=(8,9)
ad=[]; at=[]
for k,v in enumerate(snd): at.append(len(ad)//8); ad+=adpcm(v,k in LOOP)
ad+=[0]*(-len(ad)%64); arr("spu","u8",ad); arr("spu_at","u16",at)
if len(sys.argv)>1:
    import wave
    for k,v in enumerate(snd): w=wave.open(f"{sys.argv[1]}/s{k}.wav",'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(v,-32767,32767).astype('<i2').tobytes()); w.close()
# ---- the film: 16 pictures of 160 by 112 for the video unit, in blocks of 8 by 8. An eye that looks for you
zz=sorted(range(64),key=lambda i:(i//8+i%8,(i%8 if (i//8+i%8)%2==0 else i//8))); Q=[2]+[round(10+2.2*(z//8+z%8)) for z in zz[1:]]; arr("film_q","u8",Q)
C=np.array([[math.cos((2*x+1)*u*math.pi/16)*(math.sqrt(.125) if u==0 else .5) for x in range(8)] for u in range(8)]); arr("film_cos","s16",[min(32767,round(32768*math.cos((2*x+1)*u*math.pi/16)*(math.sqrt(.5) if u==0 else 1))) for u in range(8) for x in range(8)])
def block(b):
    c=(C@b@C.T).ravel(); r=[2<<10|(max(-511,min(511,round(c[0]/2)))&1023)]; run=0
    for k in range(1,64):
        l=max(-511,min(511,round(c[zz[k]]*8/(Q[k]*2))))
        if l==0: run+=1
        else: r.append(run<<10|(l&1023)); run=0
    return r+[0xFE00]
def mix(a,b,t): return a*(1-t[...,None])+np.array(b,float)*t[...,None]
film=[]; fat=[]; sk=fr(160,112,8,90,4); IM=[]
LOOK=[0,0,0,-22,-24,-24,-24,-10,14,26,26,26,12,0,0,0]; LID=[1,1,1,1,1,1,1,.5,1,1,1,1,1,.75,.12,.6]
for f in range(16):
    Y,X=np.mgrid[0:112,0:160]; ex,ey=80+LOOK[f],57; w=np.clip(1-((X-80)/66)**2,0,1); top=57-33*w**.8*LID[f]; low=57+23*w**.9*(.4+.6*LID[f]); im=np.ones((112,160,3))*np.array((196,112,118.))*(.62+.55*sk[...,None]); im=mix(im,(110,44,66),np.clip(np.exp(-np.abs(Y-top+7)/2.5)*w,0,1)*.8)
    ins=(Y>top)&(Y<low)&(w>0); e=np.ones((112,160,3))*np.array((236,222,206.)); e=mix(e,(190,70,80),np.clip(.9-w*1.6,0,1)*.8); d=np.hypot(X-ex,Y-ey); a=np.arctan2(Y-ey,X-ex); e=np.where((d<25)[...,None],np.stack([60+40*np.sin(a*13),150+50*np.sin(a*13),120+30*np.sin(a*17)],-1)*np.clip(1.3-d/40,0,1)[...,None],e); e=np.where((np.abs(d-25)<1.6)[...,None],(24,46,46),e); e=np.where((d<11)[...,None],(8,2,8),e); e=np.where((np.hypot(X-ex-7,Y-ey+8)<4)[...,None],(255,255,255),e); e=e*np.clip(.45+(Y-top)/18,0,1)[...,None]
    im=np.where(ins[...,None],e,im); im=np.where(((np.abs(Y-top)<1.6)&(w>0))[...,None],(40,10,24),im); im=np.clip(im*(1.08-.5*np.hypot((X-80)/90,(Y-56)/70)[...,None]**3),0,255); IM.append(im); r,g,b=im[...,0],im[...,1],im[...,2]
    l=.299*r+.587*g+.114*b; cb=(b-l)*.564; cr=(r-l)*.713; w=[]
    for x in range(0,160,16):
        for y in range(0,112,16):
            m=lambda p:p[y:y+16,x:x+16].reshape(8,2,8,2).mean((1,3))
            w+=block(m(cr))+block(m(cb))
            for j,i in ((0,0),(0,8),(8,0),(8,8)): w+=block(l[y+j:y+j+8,x+i:x+i+8]-128)
    w+=[0xFE00]*(-len(w)%64); fat.append(len(film)); film+=w
fat.append(len(film)); arr("film_at","u32",fat); arr("film","u16",film)
defs="typedef struct { u8 nv,g4,g3,t4,t3; const V3* v; const u32* f; } Part; typedef struct { u8 n; u16 reach; const Part* p; } Thing;"
print("/* made by gen.py */\ntypedef struct { s16 x,y,z,pad; } V3;\n"+defs+"\n"+"\n".join(o)+"\n"+models.everything(cells))
print("film",len(film)*2,"spu",len(ad),file=sys.stderr)
if len(sys.argv)>1:
    A=np.zeros((256,1536,3),'uint8')
    for n in range(24):
        x,y=n%2*128+n//4*256,n//2%2*128; p=np.array([[(c&31)*8,(c>>5&31)*8,(c>>10&31)*8] for c in PAL[n]],'uint8'); A[y:y+128,x:x+128]=p[B[y:y+128,x:x+128]]
    Image.fromarray(A).save(sys.argv[1]+"/cells.png"); Image.fromarray(np.vstack([np.hstack(IM[i:i+4]) for i in range(0,16,4)]).astype('uint8')).save(sys.argv[1]+"/film.png"); pp=np.array([[(c&31)*8,(c>>5&31)*8,(c>>10&31)*8] for c in p1+p2],'uint8'); Image.fromarray(pp[I]).save(sys.argv[1]+"/sky.png")
