"""pages.py: the title and the result page -> qt.npz, qr.npz"""
from quant import *; from quant import _L
GOLD,BONE,ROSE,GREY=(255,208,64),(240,228,200),(224,112,140),(184,168,176)
def page(k,step,words,panel=None):
    L=dict(screen=dict(size=[W,H]),show=dict(camera='moves'),name='VTech Socrates',version=2); a=M.render(L,k,[step]); a=a.copy()
    if panel: x0,y0,x1,y1=panel; a[0,y0-2:y1+2,x0-2:x1+2]=ROSE; a[0,y0:y1,x0:x1]=0
    m=np.zeros((H,W),bool)
    for y,x,s,c in words:
        z=np.zeros((H,W,3),np.uint8); M.write(z,(30-len(s))//2 if x is None else x,y/8,s,(255,255,255)); q=z[...,0]>0; a[0][q]=c; m|=q
    if not panel: # a dark edge around the letters
        d=m.copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1): d|=np.roll(np.roll(m,dy,0),dx,1)
        a[0][d&~m]=0
    b=bins(a); t=np.where(m,b[0],0); P=lines(np.concatenate([b]+[t[None]]*12)); o=nearest(b,P)
    for y in range(H): # letters in one clean colour
        if m[y].any(): c=[IDX[v] for v in FIX+list(P[y])]; o[0,y][m[y]]=(((_L[b[0,y][m[y]]][:,None]-LAB[CAND][c][None])**2).sum(2)).argmin(1)
    if not panel: o[0][d&~m]=0
    if panel: q=np.zeros((H,W),bool); q[y0:y1,x0:x1]=1; o[0][q&~m]=0
    return o,P
if __name__=='__main__':
    T=page(4,120,[(33,None,'EMULATION BENCHMARKS',BONE),(168,None,'VTECH SOCRATES',BONE),(180,None,'YOU ARE BEING MEASURED',ROSE),(191,None,'VERSION 2',GREY)])
    R=page(5,190,[(20,None,'YOU HAVE BEEN MEASURED',BONE),(36,None,'FULL SPEED: 42 SECONDS',GOLD),(52,3,'SCENE   GAME FPS  LOWEST',GREY)]+[(y,3,n,BONE) for y,n in ((64,'FLIGHT'),(76,'RACE'),(88,'CROWD'),(100,'BATTLE'),(122,'SAME RUN CHECK'))]+[(154,None,'THAT IS ALL OF YOU.',ROSE),(170,None,'VERSION 2',GREY)],(16,12,224,186))
    for n,(o,P) in zip('tr',(T,R)): np.savez_compressed(f'q{n}.npz',o=o,P=P)
