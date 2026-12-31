"""prep.py: pictures as bytes and the errors that show, for enc"""
import sys,numpy as np; from quant import *
def prep(o,P,name):
    (o[...,::2]|o[...,1::2]<<4).astype(np.uint8).tofile(name+'.pic'); Rl=lin(PAL/255.); E=np.zeros((100,256,256),np.float32); a=np.arange(256)
    for y in range(100):
        c=np.array(FIX+list(P[2*y])); r=Rl[c]; m=lab(gam((r[a&15]+r[a>>4])/2)*255); q=LAB[c]; w=np.array([1,1.5,1.5]); d=((m[:,None]-m[None])**2*w).sum(2); p=((q[a&15][:,None]-q[a&15][None])**2).sum(2)+((q[a>>4][:,None]-q[a>>4][None])**2).sum(2); E[y]=np.sqrt(d)**2+.04*p
    E.tofile(name+'.err')
