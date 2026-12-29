# gen.py > data.h : tables, pictures, music, models and the little film. Our own ones are made by the lines below, the music lies in music.wav. Needs numpy and Pillow
import math,re,sys,numpy as np
from PIL import Image
import models
GAIN=int(__import__('os').environ.get('GAIN','288'))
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
def c15(c,stp=0): r,g,b=[min(31,max(0,int(v*31.99))) for v in c]; return (r|g<<5|b<<10|stp<<15) or 0x8000
def ramp(a,b,stp=0,hole=False): return [0 if hole and i==0 else c15([a[k]+(b[k]-a[k])*i/15 for k in range(3)],stp) for i in range(16)]
# ---- 24 pictures of 128 by 128 with 16 colours each: 12 at the top right of the picture memory, 12 below the font and the skies
B=np.zeros((256,1536),int); PAL=[[0]*16 for _ in range(24)]
def cell(n,v,p): x,y=n%2*128+n//4*256,n//2%2*128; B[y:y+128,x:x+128]=np.clip(v,0,15).astype(int); PAL[n]=p
Y,X=np.mgrid[0:128,0:128]; n1=fr(128,128,4,20,4); n2=fr(128,128,16,30,3)
def lum(v,lo,hi): return np.clip((v-lo)/(hi-lo),0,1)
def pic(n,rgb,holes=None,blend=0): # a picture of 256 or 128 points with real colours: made smaller, then the 15 or 16 best colours for it. holes: where nothing is drawn. blend: may be see-through
    rgb=np.clip(rgb,0,1); f=rgb.shape[0]//128; rgb=rgb.reshape(128,f,128,f,3).mean((1,3)); N=16 if holes is None else 15; q=Image.fromarray((rgb*255).astype('uint8')).quantize(N,Image.Quantize.MEDIANCUT,kmeans=2); i=np.asarray(q).astype(int); pal=(q.getpalette()+[0]*48)[:N*3]; P=[c15([pal[k*3+j]/255 for j in range(3)],blend) for k in range(N)]
    if holes is not None: i=np.where(holes,0,i+1); P=[0]+P
    cell(n,i,P)
YY,XX=np.mgrid[0:256,0:256]; nz=noise(256,256,16,16,11)*.5+noise(256,256,64,64,12)*.5; col=lambda k,r,g,b:np.stack([k*r,k*g,k*b],-1)
k=np.abs(noise(256,256,32,32,13)-noise(256,256,32,32,14)); k=np.where(k<.03,.74,np.where(k<.06,.86,.92))*(.8+nz*.32); pic(0,col(k,1.02,.58,.64))                       # leather: the land, the road, the gums, the curtains
fur=np.full((128,128,3),.86); r=np.random.RandomState(77)
for _ in range(1500):
    x,y,l,dx=r.randint(128),r.randint(128),r.randint(8,22),r.randint(-2,3); c=(.56,.53,.50) if r.randint(2) else (1.,1.,1.)
    for q in range(l): fur[(y+q)%128,(x+dx*q//l)%128]=(fur[(y+q)%128,(x+dx*q//l)%128]+c)/2
pic(2,fur)                                                                                                                     # fur, gets its colour from the thing
k=.16+nz*.08; im=col(k,1.1,.8,1.1)
for cy,rr in ((64,38),(176,66)): dx=XX-128; dy=YY-cy; d=np.hypot(dx,dy)/rr; l=np.where(d>.9,.75,np.where(d>.8,.2,np.where(d>.35,.30+.12*((d*30).astype(int)&1),np.where(d>.3,.1,.55-d)))); l=l*(1+.25*(dx-dy)/rr*.5); im=np.where((d<1)[...,None],col(l,.95,.85,1.),im)
im[(XX<6)|(YY<6)|(XX>249)|(YY>249)]=(.42,.32,.38); pic(3,im)                                                                     # a loudspeaker
ry=YY[:,:1]*0+(np.arange(256)[:,None]*24//256); yy=np.arange(256)[:,None]*24%256; xx=XX+(ry&1)*8; j=(yy<30)|((xx&15)<2); hh=np.random.RandomState(5).rand(24,16)[ry,(xx>>4)&15]; k=np.where(j,.62,.6+hh*.3+nz*.25); pic(4,np.where(j[...,None],col(k,.6,.42,.42),col(k,.72,.34,.30)))     # bricks, 8 by 6 steps of the wall
q=(YY>>5)*37; j=((YY&31)<2)|(((XX+q)&127)<2); g=noise(256,256,7,128,21)*.5+nz*.5; k=np.where(j,.42,.55+g*.5); pic(6,col(k,.72,.46,.36))   # boards
g=np.clip(1-d_(63.5,63.5)/63,0,1) if 0 else np.clip(1-np.hypot(X-63.5,Y-63.5)/63,0,1); cell(7,g*g*15.9,ramp((0,0,0),(1,1,1),1,True))                                      # a glow
def eye(cx,cy,big): # stoned: red veins from the edge, a wide pupil, a wet light
    q=np.hypot((X-63.5)/63,(Y-63.5)/63); a=np.arctan2(Y-63.5,X-63.5); v=np.where(q<1,13+(n2>.45)*1.-(q>.86),0); v=np.where((q>.5+.12*np.sin(a*5))&(q<1)&(np.abs(np.sin(a*8+q*4+n1*5))<.2*q),11,v); i=np.hypot(X-cx,Y-cy); v=np.where(i<big+3,7,v); v=np.where(i<big,8+3*np.abs(np.sin(np.arctan2(Y-cy,X-cx)*11+n1*3)),v); v=np.where(i<big*.6,1,v); return np.where(np.hypot(X-cx-big*.36,Y-cy+big*.3)<6,15,v)
EP=[0,c15((.02,.0,.03))]+[c15((.1,.1,.1))]*5+[c15((.05,.2,.18)),c15((.2,.5,.42)),c15((.3,.66,.52)),c15((.42,.78,.6)),c15((.86,.28,.32)),c15((.93,.56,.56)),c15((.96,.72,.70)),c15((1,.82,.79)),c15((1,1,1))]
cell(9,eye(63,63,34),EP)
pic(10,np.where(((X%16<4)|(Y%16<4))[...,None],col(np.full((128,128),.22),.95,1.,1.1),col(.56+n2*.12,.95,1.,1.1)))                    # the grid of a microphone
cell(11,np.clip((fr(128,128,4,50,4)-.36)*2.6,0,1)*np.clip(g*2.2,0,1)*15.9,ramp((.0,.0,.0),(1,1,1),1,True))                                  # a cloud
src=open("letters.py").read(); L={m.group(1) or m.group(2):m.group(3) for m in re.finditer(r"(?:'(.)'|\"(.)\"):\"([0-9A-F ]+)\"",src)}
v=np.where(((X//8+Y//42)&1)==1,1,14); v=np.where((Y//42==1)&(X>=24)&(X<104),1,v); cell(12,v,[0x8000,c15((.23,.08,.13))]+[c15((.5,.4,.2))]*12+[c15((.94,.9,.78))]*2)   # the finish line: 8 fields wide, 3 high
zig=np.minimum(np.abs((X%64)-Y/2),np.abs((X%64)-(64-Y/2)))<4; bar=(Y<12)|(Y>115); cell(13,np.where(bar|zig,8+4*np.sin(Y*.3)+n2*3,0),[0]+ramp((.25,.24,.27),(.85,.85,.9))[1:]) # a truss with holes
v=3+n2*3; v[(Y%32)<3]=12
for i in range(7): v[:,10+i*17:12+i*17+(i<3)]=15 if i else 13
p=ramp((.05,.02,.03),(.9,.85,.9)); p[13]=c15((1,.8,.25)); cell(14,v,p)                                              # the neck of the guitar, seven strings
v=np.full((128,128),12.)
for i in range(0,128,8): v[0:(90 if i%64==0 else 60 if i%32==0 else 36),i:i+2+(i%64==0)]=1
cell(15,v,ramp((.13,.02,.06),(1,.85,.3)))                                                                  # a measuring tape
def flame(sd): return np.clip(1-np.hypot((X-63.5)/(10+50*(Y/127)**1.1+1),np.maximum(0,(Y-96)/32)),0,1)*np.clip(1.7*fr(128,128,8,sd,3)+.15,0,1)
FP=[0]+[c15((min(1,.15+i*.095),max(0,i-4)*.095,max(0,i-11)*.15),1) for i in range(1,16)]; cell(16,flame(70)**.75*18,FP); cell(20,flame(75)**.75*18,FP) # two flames
rl=(Y%32-15.5)/16; ph=((X+np.sqrt(np.clip(1-rl**2,0,1))*5+Y%32*.35)%8)/8; cell(17,(3+9*np.sqrt(np.clip(1-(rl+.25)**2*.8,0,1)))*(.42+.75*np.sin(ph*math.pi)**.8)+1,ramp((.07,.05,.08),(1,1,1))) # a wound string
import logo; lg=logo.picture(); q=np.zeros((128,128),int); hh,ww=lg.shape; q[:hh,:ww]=lg; cell(18,q,logo.PAL(c15))   # the name
u=(X-63.5)/64; v=(Y-63.5)/64; o_=u*u+v*v*1.5; q=np.hypot(u,v-.12); w=noise(128,128,42,14,9); L2=np.where(o_>.86,0,np.where(v<-.12,2+(n2>.5),np.where(q<.2,1,np.where(q<.4,10,np.where((w>.62)&(q>.5),11,14))))); L2=np.where((X-74)**2+(Y-64)**2<30,15,L2); S=L2[1::2,1::2]; two=np.zeros((128,128),int); two[32:96,:64]=S; two[32:96,64:]=S; cell(19,two,[0,0x8000,c15((.36,.27,.2)),c15((.5,.27,.2))]+[c15((.5,.5,.5))]*6+[c15((.27,.64,.47)),c15((.86,.27,.27))]+[c15((.94,.72,.67))]*3+[c15((1,1,1))])  # two little eyes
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
def sky(a,b,c,k): # the same colours and clouds as in the Dreamcast version, only what the picture shows of it; 128 steps of colour from the top to the horizon
    P=[tuple(a[j]+(b[j]-a[j])*i/64 if i<64 else b[j]+(c[j]-b[j])*(i-64)/63 for j in range(3)) for i in range(128)]; v=.08+.84*YY/127; t=np.where(v<.55,v/.55*.5,.5+(v-.55)/.9); n=(noise(256,128,8,13,60+k)*.6+noise(256,128,32,32,61+k)*.4-.5)*.22; br=np.array([sum(p)+.02 for p in P]); want=np.interp(t*127,np.arange(128),br)*(1+n*1.25); return np.clip(np.minimum(np.interp(want,br,np.arange(128)),np.maximum(t*127+3,50))+bay*2,0,127).astype(int),[c15(p) for p in P]
s1,p1=sky((.165,.047,.18),(.63,.235,.314),(.91,.63,.41),0); s2,p2=sky((.08,.03,.094),(.353,.11,.267),(.94,.44,.376),3); I=np.vstack([s1,s2+128]); arr("sky_pic","u16",[int(I[y,x])|int(I[y,x+1])<<8 for y in range(256) for x in range(0,256,2)]); arr("sky_pal","u16",p1+p2)
# ---- places that the Dreamcast version throws with the same dice
def hsh(x,y): M=0xffffffff; h=(x*374761393+y*668265263)&M; h=((h^(h>>13))*1274126177)&M; return ((h^(h>>16))&0xffff)/65536
T=[]
for k in range(40):
    for i in range(13):
        x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10; s_=3+hsh(i+60,k)*2.6; gy=2.6*math.sin((x*.0143+.159)*2*math.pi)*math.cos(wz*.0127*2*math.pi)+1.2*math.sin((x*.0334+wz*.0207)*2*math.pi)
        T+=[round(v) for v in (x*80,wz*80,-(gy-.3)*80,s_*80,hsh(i+90,k)*1024,(hsh(i,k+50)-.5)*.17*1024,(.85+hsh(i+7,k)*.5)*4096,(hsh(i+3,k)-.5)*.3*4096)]
arr("grow","s16",[4096*2**(i/64*.73697) for i in range(66)]); arr("push","s16",[(i-127)/16*.0004/(((i-127)/16)**2+.2)*2**20 for i in range(255)]); arr("boxes","s16",T); arr("dice","u8",[int(hsh(i,j)*256) for j in range(16) for i in range(64)])
T=[]; n=0
for r in range(13):
    for i in range(-16,17):
        x=(i+(r&1)*.5)*1.02; z=r*1.05-7.4; d=z-8
        if x*x+d*d<49 or z>10: continue
        if abs(x)>(z+11.2)*.711+4.7: continue
        k=(i+20)*31+r*17; T+=[round(x*160),round((.05+r*.03-(.2 if r==0 else 0))*-160),round(z*160),(1+k%6 if (k*7>>3)%5==0 else 0)|(k%24)<<3|r<<8]
arr("seats","s16",T)
# ---- the film: 16 pictures of 160 by 112 for the video unit, in blocks of 8 by 8. An eye that looks for you
def mix(a,b,t): return a*(1-t[...,None])+np.array(b,float)*t[...,None]
sk=fr(160,112,8,90,4); IM=[]
LOOK=[0,3,7,11,14,16,16,15,12,8,3,-3,-9,-12,-9,-4]; LID=[1]*14+[.45,.5]
vein=np.abs(noise(160,112,20,14,31)-noise(160,112,20,14,32))<.045; bars=.9+.16*noise(160,112,22,8,33)
for f in range(16):
    Y,X=np.mgrid[0:112,0:160]; u=(X-79.5)/80; v=(Y-55.5)/56; e=np.abs(v)-.62*LID[f]*(1-u*u*1.1); im=np.array((244,134,152.))*np.where(e<.06,.45,np.where((e<.2)&(e>.15),.7,.92+.16*(sk-.5)))[...,None]*bars[...,None]
    w=np.ones((112,160,3))*np.array((240,184,172.))*bars[...,None]; w=np.where((vein&(np.abs(u)>.2))[...,None],(204,69,64),w); q=np.hypot(u-LOOK[f]/62,v+.08)*2.5; a=np.arctan2(v+.08,u-LOOK[f]/62)
    w=np.where((q<1)[...,None],np.stack([79*(.8+.3*np.sin(a*13)),158*(.85+.2*np.sin(a*13)),112*(.85+.2*np.sin(a*17))],-1),w); w=np.where(((q>.9)&(q<1))[...,None],(28,60,44),w); w=np.where((q<.56)[...,None],(6,4,8),w); w=np.where((np.hypot(u-LOOK[f]/62-.12,v+.17)<.07)[...,None],(255,255,255),w)
    im=np.where((e<0)[...,None],w,im); im=np.clip(im,0,255); IM.append(im)
# one list of 256 colours for all of them; every picture lies in rows 256 apart
q=Image.fromarray(np.vstack(IM).astype('uint8')).quantize(256,Image.Quantize.MEDIANCUT,kmeans=2); idx=np.asarray(q).reshape(16,112,160); pal=(q.getpalette()+[0]*768)[:768]
whole=np.zeros((16,112,256),int); whole[:,:,:160]=idx
arr("film_pal","u16",[c15([pal[k*3+j]/255 for j in range(3)]) for k in range(256)]); arr("film8","u8",whole.ravel())
defs="typedef struct { u8 nv,g4,g3,t4,t3,f4,f3,u4,u3; const V3* v; const u32* f; } Part; typedef struct { u8 n,sh; u16 reach; const Part* p; } Thing;"
print("/* made by gen.py */\ntypedef struct { s16 x,y,z,pad; } V3;\n"+defs+"\n"+"\n".join(o)+"\n"+models.everything(cells))
import wave
w=wave.open('music.wav'); assert w.getparams()[:3]==(1,2,24000); pcm=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(int)
print("static const s16 music[]={"+",".join(map(str,(pcm*GAIN+128>>8).tolist()))+"};\n#define MUSIC_LEN %d"%len(pcm))
