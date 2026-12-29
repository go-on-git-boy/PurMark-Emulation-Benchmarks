"""pal.py: the console's 256 colours as MAME makes them; number = colour*8+light"""
import math,numpy as np
def rgb(n):
    c,l=n>>3,(n&7)*2; t=2*math.pi*c/32; ry,by=(0,0) if c==0 else (.75*math.sin(t),1.15*math.cos(t)); y=l/15
    return [min(255,max(0,int(v*255))) for v in (ry+y,(y-.299*(ry+y)-.114*(by+y))/.587,by+y)]
PAL=np.array([rgb(n) for n in range(256)],np.uint8)
def lab(a):
    a=np.asarray(a,float)/255; a=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92); x=a@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/np.array([.9505,1,1.089]); f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
LAB=lab(PAL)
