"""pal.py : which of the Intellivision's 16 colours stands for a colour of the Dreamcast's scenes"""
from cells import *
# black blue red tan dgreen green yellow white gray cyan orange brown pink violet bgreen purple
BASE=np.array([0,900,0,300,900,700,0,0,0,900,0,5000,300,900,3000,0],np.float32)
def cost(im,sc,w=(.55,1.,1.),dark=0.,sat=1.15,gain=1.15,bias=()):
    a=im.astype(float); m=a.mean(-1,keepdims=True); a=np.clip((m+(a-m)*sat)*gain,0,255); l=lab(a); d=l[...,None,:]-LAB; c=(d*d*np.array(w)).sum(-1)+BASE
    g=(a[...,1]>a[...,0]+18)&(a[...,1]>a[...,2]+8) # really green
    c[...,4]-=np.where(g,900,0); c[...,5]-=np.where(g,700,0)
    for k,v in dict(bias).items(): c[...,k]+=v
    return c.astype(np.float32)
SC={0:dict(bias={15:-100}),1:dict(),2:dict(),3:dict(),4:dict(),5:dict()}
