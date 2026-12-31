"""flat.py: takes the thin black lines out of a class picture, so that big blocks keep clean colours"""
import numpy as np; from scipy import ndimage as nd
from classes import classes
Y_,X_=np.mgrid[:208,:128]
def flat(im,s,win=5):
    raw=k=classes(im,s); bl=k==7; thick=nd.binary_dilation(nd.binary_erosion(bl,np.ones((5,4))),np.ones((5,4)))&bl; thin=bl&~thick
    cnt=np.stack([nd.uniform_filter(((k==c)&~thin).astype(np.float32),(7,5)) for c in range(8)],-1); near=cnt.argmax(-1); k=np.where(thin&(cnt.max(-1)>0),near,k)
    cnt=np.stack([nd.uniform_filter((k==c).astype(np.float32),(5,3)) for c in range(8)],-1); m=cnt.argmax(-1)
    if s==1: # the gate over the road: thin, but it belongs there
        g=nd.binary_dilation(((raw==0)|(raw==1))&(Y_<99)&(X_>66)&(X_<98),np.ones((3,3))); m=np.where(g&(m==6),0,m); q=(Y_>=44)&(Y_<71)&(X_>=54)&(X_<65); m=np.where(q,0,m)
    if s==2: m=np.where((Y_>=144)|(X_<27)|(X_>=101)&(Y_<76)|(X_>=101)&(raw==4),raw,m) # seats and curtains
    if s==3: q=(m==0)&(Y_<60); e=nd.binary_erosion(q,np.ones((9,1))); m=np.where(e&((X_//8*3+(X_%8)//3+Y_//4)%2==0),7,m) # the beams over the stage
    return m
