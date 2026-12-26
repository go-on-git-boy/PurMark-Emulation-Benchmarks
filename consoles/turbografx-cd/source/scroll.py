# scroll.py : from how the lines move to the scroll of every line on the screen, and which cells are seen while a key picture is up
import numpy as np
STEP=dict(f=6,r=2,c=10,b=10); LOOP=dict(f=270,r=20,c=0,b=0)
def tables(n):
    l=np.fromfile('/tmp/k/%s.lines'%n,'<f4').reshape(-1,2,240); bx=np.zeros((600,240),int); by=np.zeros((600,240),int); y=np.arange(240.)
    for t in range(600):
        dst=np.maximum.accumulate(y+l[t,1]); r=np.interp(np.arange(240.),dst+np.arange(240)*1e-6,y); bx[t]=np.round(128-np.interp(r,y,l[t,0])); over=np.arange(240)-dst[-1]; r=np.where(over>0,239+over,r); by[t]=np.clip(np.round(r),0,255) # the line of the 512 x 256 picture
    return bx,by
def keyof(n,t): return (t%LOOP[n] if LOOP[n] else t)//STEP[n]
def mask(n,K):
    bx,by=tables(n); m=np.zeros((K,32,64),'u1')
    for t in range(600):
        k=keyof(n,t)
        for y in range(240): a=bx[t,y]>>3; b=(bx[t,y]+255)>>3; m[k,by[t,y]>>3,np.arange(a,b+1)&63]=1
    return m
if __name__=='__main__':
    for n in 'frcb':
        K=(LOOP[n] or 600)//STEP[n]; m=mask(n,K); m.tofile('/tmp/k/%s.mask'%n); bx,by=tables(n); print(n,K,'seen cells a key',m.sum()/K,'bx',bx.min(),bx.max(),'different tables',len({a.tobytes() for a in bx}),len({a.tobytes() for a in by}))
