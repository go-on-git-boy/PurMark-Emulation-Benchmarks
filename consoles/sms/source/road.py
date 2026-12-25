# road.py : the road of RACE runs by changing colours, not squares. 8 numbers are the teeth in 8 moments, 4 are the ridges of the tongue in 4 moments, 4 stand still. Each point gets the number that is most like the 8 pictures of the Dreamcast road
import numpy as np
from ramp import console,tame
from bg import *
from scipy.ndimage import gaussian_filter as blur
PH=8
def frames(w,h,**k): return dcart.cap(1,300,300,1,w,h,NOSHADOW=1,NOBITS=1,TCAM=5,**k)
def road(w,h,y0,gg,rough=.3):
    at=[5+j*2.5/PH/22 for j in range(PH)]; hh=h-y0
    v=grade(np.concatenate([frames(w,h,LAYERS=0x6,TRAV=t) for t in at]))[:,y0:]; te=np.concatenate([frames(w,h,LAYERS=0x4,TRAV=t) for t in at])[:,y0:,:,3]>.5; ro=np.concatenate([frames(w,h,LAYERS=0x2,TRAV=t) for t in at])[:,y0:,:,:3]
    pal=np.zeros((16,PH,3),np.float32)
    if gg: C1,C2,C3=np.array([13,11,8])/15,np.array([15,13,10])/15,np.array([10,2,3])/15; R1,R2=np.array([15,7,7])/15,np.array([13,6,6])/15; S=[(4,1,5),(10,5,6),(8,2,5),(13,11,8)]; S=np.array(S)/15; S[3]=S[3]*(not CLEAN)
    if gg and CLEAN: R1,R2=tame(np.array([1,1/3,1/3])),tame(np.array([2/3,1/3,1/3])); S[:3]=tame(np.array([(1,0,1),(2,1,1),(2,0,1)])/3)
    if gg: pass
    elif CLEAN: C1,C2,C3=np.array([1,1,2/3]),np.array([1,2/3,1/3]),np.array([2/3,0,0]); R1,R2=np.array([1,1/3,1/3]),np.array([2/3,1/3,1/3]); S=np.array([(1,0,1),(2,1,1),(2,0,1),(0,0,0)])/3
    else: C1,C2,C3=np.array([1,2/3,2/3]),np.array([1,2/3,1/3]),np.array([2/3,0,1/3]); R1,R2=np.array([1,1/3,1/3]),np.array([2/3,1/3,1/3]); S=np.array([(1,0,1),(2,1,1),(2,0,1),(3,2,2)])/3
    for i in range(4):
        for j in range(PH): pal[i,j]=C2 if (j//2+i)%4<(1 if CLEAN else 2) else C1; pal[4+i,j]=C3 if (j//2+i)%4<2 else C1
    for i in range(4):
        for j in range(PH): pal[8+i,j]=R2 if (j//2+i)%4==0 else R1
        pal[12+i]=S[i]
    if CLEAN: v=tame(console(v)) if gg else console(v)
    pal=pal.astype(np.float32); X=lab(v.reshape(-1,3)).reshape(PH,-1,3).transpose(1,0,2).reshape(-1,PH*3); P=[];Q=[];K=[]; ids=list(range(8))+[12,13,14,15]
    for a,i in enumerate(ids):
        for j in ids[a:]:
            if i!=j and (i<8 or j<8): continue
            for k in ((0,) if i==j else () if CLEAN else (.25,.5,.75)): P.append(lab(((1-k)*pal[i]**2+k*pal[j]**2)**.5).reshape(-1)); Q.append(((lab(pal[i])-lab(pal[j]))**2).sum()*k*(1-k)*rough); K.append((i,j,k*4))
    P=np.array(P); Q=np.array(Q); K=np.array(K).astype(int); b=np.concatenate([(((X[i:i+500,None]-P[None])**2).sum(2)+Q[None]).argmin(1) for i in range(0,len(X),500)]); x=K[b]; o4=np.tile((np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16,(hh//4,w//4)); f=o4.reshape(-1)
    ix=np.where(f<x[:,2]/4,x[:,1],x[:,0]).astype(np.uint8).reshape(hh,w)
    # the tongue: where no tooth ever is and it is red enough
    ro=grade(ro); m=ro.mean(0); print(m[60,::24].round(2)); tongue=(~te.any(0))&(m[...,0]>.62)&(m[...,1]<.55)&(m[...,1]>.27)
    # its left and right end: the sky beside it glows as well, so only one piece in each line
    for y in range(hh):
        xs=np.where(tongue[y])[0]; mid=w*150//256
        if len(xs): l=mid; 
        while len(xs) and l>0 and tongue[y,l-1]: l-=1
        r=mid
        while len(xs) and r<w-1 and tongue[y,r+1]: r+=1
        if len(xs): tongue[y,:l]=0; tongue[y,r+1:]=0
    te=te&~tongue
    g=np.stack([blur(a.mean(2),(1,1.5)) for a in ro]); d=g-g.mean(0); s=np.stack([sum(d[j] for j in range(PH) if (j//2+i)%4==0) for i in range(4)]); ri=8+s.argmin(0); l=blur(m.mean(2),1); dark=np.clip((.57-l)/.10,0,1); ri=np.where(o4<dark,13,ri); ix=np.where(tongue,ri,ix); raw=ix.copy(); cream=(v[...,1]>.47)&te; c=cream.sum(0); te_=te.any(0)&~tongue; body=te_&(c>=7); red=te_&(c<=2); g=np.stack([blur(a.mean(2),(1,1)) for a in v]); d=g-g.mean(0); s=np.stack([sum(d[j] for j in range(PH) if (j//2+i)%4<2) for i in range(4)]); s2=np.stack([sum(cream[j].astype(float) for j in range(PH) if (j//2+i)%4<2) for i in range(4)]); ix=np.where(te_,4+s2.argmin(0),ix); ix=np.where(red,14,ix); ix=np.where(body,s.argmin(0),ix).astype(np.uint8)
    if CLEAN: # the tongue: cross bands that come nearer, the groove in its middle
        Y,X_=np.mgrid[0:hh,0:w]; yy=(Y+y0+.5)*480/h; a=(240-yy)/384; pitch=.017*2*np.pi; X2=(X_+.5-w*150/256)/w; t=a-0; z=5.0/np.maximum(np.tan(np.arctan(-t)+pitch),.02); z=z-np.abs(X2)*2.5; band_=np.floor(z/2.5*4+100).astype(int)%4; far=z>34
        ri=np.where(far,13,8+band_); shade=blur(m.mean(2),1); g0=shade<np.median(shade[tongue])-.10; ri=np.where(g0,13,ri); wall=(te.mean(0)>.45)&~tongue
        x2=(X_+.5)*256/w; left=x2<140; zt=np.where(left,2270/np.maximum(200-x2,20),-5000/np.maximum(x2-60,60))/2.5 # which tooth, from the place on the screen
        redm=((v[...,1]<.45)&te).mean(0); top=np.where(wall.any(0),wall.argmax(0),0); bot=np.where(wall.any(0),hh-wall[::-1].argmax(0),0); H_=np.maximum(bot-top,1)[None]; low_=(Y-top[None])/H_
        q=lambda a: np.floor(a*4+400).astype(int)%4
        ix=raw; ix=np.where(wall,q(zt),ix); gum=wall&(low_>np.where(left,.70,.5))&(H_>4); ix=np.where(gum,4+q(zt+np.where(left,-1,1)*(low_-.7)*.3+.5),ix)
        ink=wall&~np.roll(wall,1,0); ink[0]=0; ix=np.where(ink,15,ix); ink=wall&(Y>=bot[None]-1)&(Y<hh-1); ix=np.where(ink,15,ix); ix=np.where(tongue,ri,ix); ix=np.where(~tongue&~wall&(bot[None]>0)&(Y>=bot[None])&(Y<bot[None]+4),15,ix)
        gap=~wall&~tongue; b2=np.zeros_like(gap); b2[1:]=wall[:-1]; ix=ix.astype(np.uint8)
    return ix,pal.transpose(1,0,2),v
SHAPE=np.zeros((16,3),np.float32) # how alike the numbers are, for making squares the same
for i in range(4): c,z=np.cos(i*np.pi/2)*.16,np.sin(i*np.pi/2)*.16; SHAPE[i]=(.9,.7+c,.6+z); SHAPE[4+i]=(.8,.4+c,.4+z); SHAPE[8+i]=(.9,.3+c*.7,.3+z*.7)
SHAPE[12:]=[(.3,0,.3),(.7,.3,.3),(.65,0,.3),(1,.7,.7)]
if __name__=='__main__':
    ix,pal,v=road(256,192,96,False); Image.fromarray(np.concatenate([np.concatenate([(v[j]*255).astype('u1'),(pal[j][ix]*255).astype('u1')],1) for j in (0,2,4,6)])).resize((1024,768),0).save('/tmp/m.png'); u=cells(ix); print(len(np.unique(u.reshape(len(u),-1),axis=0))); t,n=few(u,170,SHAPE); r=rebuild(t,n,32); Image.fromarray(np.concatenate([np.concatenate([(pal[j][ix]*255).astype('u1'),(pal[j][r]*255).astype('u1')],1) for j in (0,4)])).resize((1536,576),0).save('/tmp/m.png')
