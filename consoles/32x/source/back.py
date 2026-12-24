# back.py OUTDIR : the pictures behind, for the Mega Drive's own picture chip: cells of 8 x 8 with four palettes of 15 colours. Makes back.bin (sound program first) and back.h
import sys,math,random
import numpy as np
from PIL import Image
from art import *
OUT=sys.argv[1]; B=bytearray(); H=["/* made by back.py */"]
def noise(w,h,cx,cy,seed):
    q=np.random.default_rng(seed).random((cy+1,cx)); q[cy]=q[0]; y,x=np.mgrid[0:h,0:w].astype(float); x=x*cx/w; y=y*cy/h; xi,yi=x.astype(int),y.astype(int); f=lambda t:t*t*(3-2*t); u,v=f(x-xi),f(y-yi); X=(xi+1)%cx
    return (q[yi,xi]*(1-u)+q[yi,X]*u)*(1-v)+(q[yi+1,xi]*(1-u)+q[yi+1,X]*u)*v
def fbm(w,h,cx,cy,seed,n=5): return sum(noise(w,h,cx<<i,cy<<i,seed+i)*.5**(i+1) for i in range(n))
def sky():
    W,HH=1024,160; y,x=np.mgrid[0:HH,0:W].astype(float); t=np.clip(y/130,0,1)[...,None]; im=(1-t)*np.array([30,70,170])+t*np.array([200,225,250]); c=np.clip((fbm(W,HH,6,3,11)-.47+.0006*(70-y))*4.2,0,1); li=np.clip(.75+(fbm(W,HH,6,3,11)-np.roll(np.roll(fbm(W,HH,6,3,11),6,0),4,1))*3.5,.55,1.1); im=im*(1-c[...,None])+(np.array([255,252,248])*li[...,None])*c[...,None]
    for base,amp,sd,cx,cc,sn in ((104,62,40,5,(126,146,192),1),(124,46,50,8,(88,108,146),1),(141,30,60,11,(48,80,80),0)):
        r=fbm(W,2,cx,1,sd,6)[0]; top=base-(r-.3)*amp*1.6; d=y-top[None]; q=fbm(W,HH,cx*4,6,sd+3,5); rid=np.abs(q-.48)*2; lx=(np.roll(q,-2,1)-np.roll(q,2,1))*9; f=np.clip(.92+lx-rid*.35,.45,1.3)[...,None]; m=np.array(cc)*f; k=np.clip((20-d*.8+(q-.5)*70-np.maximum(0,top[None]-base+38)*1.3)/7,0,1)[...,None]*sn; m=m*(1-k)+np.array([236,241,250])*np.clip(f*.35+.66,.6,1.05)*k; h=np.clip(d/90,0,.5)[...,None]; m=m*(1-h)+np.array([170,195,220])*h; im=np.where(d[...,None]>0,m,im)
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8))
def space():
    """a planet with rings over a nebula, larger than on the other consoles"""
    a=np.asarray(picture(3).convert('RGB').resize((608,480),Image.LANCZOS).crop((0,60,608,316))).astype(float); k=np.arange(96)[None,:,None]/96; b=a[:,:512].copy(); b[:,:96]=a[:,:96]*k+a[:,512:]*(1-k); return Image.fromarray(b.astype(np.uint8)) # its end goes over into its beginning
def city():
    W,HH=512,256; y,x=np.mgrid[0:HH,0:W].astype(float); t=np.clip(y/200,0,1)[...,None]; im=(1-t)*np.array([28,12,52])+t*np.array([250,110,50]); c=np.clip((fbm(W,HH,4,4,5)-.42)*3,0,1)[...,None]; im=im*(1-c*.65)+np.array([120,40,70])*c*.65; s=np.hypot(x-350,(y-120))/44; im=np.where((s<1)[...,None],np.array([255,225,140]),im+np.exp(-np.clip(s-1,0,9)*1.5)[...,None]*np.array([90,60,20]))
    g=np.random.default_rng(8)
    for layer,(cc,lo,hi) in enumerate((((88,44,84),80,150),((56,30,64),110,190),((26,18,40),150,215))):
        X=0
        while X<W:
            w=int(g.integers(18,46)); top=int(g.integers(lo,hi)); b=(x>=X)&(x<X+w)&(y>=top); f=.8+.4*((x-X)/w); im=np.where(b[...,None],np.array(cc)*f[...,None],im); win=b&(((x-X)%6)<3)&(((y-top)%9)<4)&(y>top+5)&(x>X+3)&(x<X+w-3); lit=np.random.default_rng(int(X)*7+layer).random((40,16))[np.clip(((y-top)//9).astype(int),0,39),np.clip(((x-X)//6).astype(int),0,15)]<.36; im=np.where((win&lit)[...,None],np.array([255,200,100])*(.45+.2*layer),im); X+=w+int(g.integers(0,5))
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8))

def put(n,b):
    while len(B)&1: B.append(0)
    H.append(f"#define {n} (DATA+0x{len(B):x})"); B.extend(b)
def w16(l): return np.array([int(v)&0xffff for v in np.ravel(l)],">u2").tobytes()
def md(im,name,pr):
    """512 by 192 points"""
    a=np.asarray(im.convert("RGB")).astype(float); h,w=24,64; c=a.reshape(h,8,w,8,3).swapaxes(1,2).reshape(h*w,64,3); f=np.concatenate([c.mean(1),c.std(1)*.7],1); r=np.random.default_rng(1); y0=np.repeat(np.arange(h),w); C=np.stack([f[y0*4//h==i].mean(0) for i in range(4)])
    for _ in range(30):
        k=((f[:,None]-C[None])**2).sum(2).argmin(1)
        for i in range(4):
            if (k==i).any(): C[i]=f[k==i].mean(0)
    P=[]
    for i in range(4):
        q=c[k==i].reshape(-1,3) if (k==i).any() else np.zeros((1,3)); s=Image.fromarray(q.astype(np.uint8)[None]).quantize(15,Image.MEDIANCUT,kmeans=2); p=np.array((s.getpalette()+[0]*48)[:45]).reshape(15,3); P.append(np.round(p/255*7)*255/7)
    by=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47); d=np.tile(by,(2,2)).reshape(-1,1)*30; E=np.stack([((c[:,:,None]+d[None,:,None]*0-p[None,None])**2).sum(3).min(2).sum(1) for p in P]); k=E.argmin(0)
    M={}; T=[]; m=np.zeros((32,64),int)
    for i in range(h*w):
        o=(((c[i]+d)[:,None]-P[k[i]][None])**2).sum(2).argmin(1)+1; b=bytes(int(o[q])<<4|int(o[q+1]) for q in range(0,64,2))
        if b not in M: M[b]=len(T)+1; T.append(b)
        m[4+i//w,i%w]=M[b]|int(k[i])<<13
    m[:4]=m[4]; m[28:]=m[27]; print(name,len(T),"cells"); put(name+"_T",b"".join(T)); H.append(f"#define {name}_n {len(T)}"); put(name+"_M",w16(m)); assert len(T)<1500
    put(name+"_P",w16([0 if j==0 else (lambda v:int(v[0])<<1|int(v[1])<<5|int(v[2])<<9)(np.round(p[j-1]/255*7)) for p in P for j in range(16)]))
def ground(im,c0,c1,hy=104):
    """the lower part: land in the haze"""
    a=np.asarray(im.convert("RGB")).astype(float).copy(); n=a.shape[0]-hy; t=np.linspace(0,1,n)[:,None,None]**.6; a[hy:]=np.array(c0)*(1-t)+np.array(c1)*t; return Image.fromarray(a.astype(np.uint8))
B.extend(open(OUT+"/z80.bin","rb").read()); H.append(f"#define Z80_n {len(B)}")
s=sky().crop((0,10,512,202)); a=np.asarray(sky()).astype(float); k=np.linspace(0,1,128)[None,:,None]; w=a[:,:512].copy(); w[:,:128]=a[:,512:640]*(1-k)+a[:,:128]*k; s=Image.fromarray(w.astype(np.uint8)).resize((512,140),Image.LANCZOS); f=Image.new("RGB",(512,192)); f.paste(s.crop((0,0,512,104)),(0,0)); f.paste(s.crop((0,104,512,140)),(0,104))
md(ground(f,(176,200,224),(120,160,110)),"BACK0",1); md(ground(f.transpose(Image.FLIP_LEFT_RIGHT),(176,200,224),(90,140,70)),"BACK1",1)
b=np.asarray(picture(3).convert("RGB").resize((608,360),Image.LANCZOS).crop((0,20,608,212))).astype(float); k=np.arange(96)[None,:,None]/96; o=b[:,:512].copy(); o[:,:96]=b[:,:96]*k+b[:,512:]*(1-k); md(Image.fromarray(o.astype(np.uint8)),"BACK2",0)
md(city().resize((512,215),Image.LANCZOS).crop((0,23,512,215)),"BACK3",0)
open(OUT+"/back.bin","wb").write(B); open(OUT+"/back.h","w").write("\n".join(H)+"\n"); print("data for the Mega Drive",len(B))
