"""strings78.py : the seven strings of BATTLE, laid out of straight pieces: steep ones of 16 lines, flat ones of 32 points"""
import numpy as np
STEEP=list(range(-28,29,4)); FLAT=list(range(-14,15,4)) # points to the side for 16 lines, lines for 32 points
def shapes():
    o={}
    for d in STEEP:
        a=np.zeros((16,max(4,(abs(d)+1+3)//4*4)),np.uint8)
        for y in range(16): x=round((y+.5)*abs(d)/16); x=min(a.shape[1]-1,x); a[y,x if d>=0 else abs(d)-x]=1
        o['s',d]=(a,0 if d>=0 else d,0)
    for d in FLAT:
        a=np.zeros((16,32),np.uint8)
        for x in range(32): y=min(15,int(x*abs(d)/32+.5)); a[y if d>=0 else abs(d)-y,x]=1
        o['f',d]=(a,0,0 if d>=0 else d)
    return o
def curve(p): # through the middle point, as the tubes of the Dreamcast are
    a,b,c=[np.array(q,float) for q in p]; t=np.linspace(0,1,200)[:,None]; return a*(1-t)**2+2*b*t*(1-t)+c*t*t
def lay(p):
    """pieces (shape,x,y) from the guitar to the kitten"""
    C=curve(p); o=[]; i=0; x,y=C[0]
    while i<len(C)-6 and len(o)<5:
        d=C[i:]-[x,y]; far=np.where((np.abs(d[:,1])>=16)|(np.abs(d[:,0])>=32))[0]; j=far[0] if len(far) else len(d)-1; dx,dy=d[j]
        if len(far)==0 and max(abs(dx)/32,abs(dy)/16)<.5: break
        if abs(dy)/16>=abs(dx)/32:
            u=1 if dy>0 else -1; e=min(STEEP,key=lambda s:abs(s-dx*16/abs(dy))) # going down or up
            if u>0: o.append((('s',e),x,y)); x+=e; y+=16
            else: o.append((('s',-e),x+e,y-16)); x+=e; y-=16
        else:
            u=1 if dx>0 else -1; e=min(FLAT,key=lambda s:abs(s-dy*32/abs(dx)))
            if u>0: o.append((('f',e),x,y)); x+=32; y+=e
            else: o.append((('f',-e),x-32,y+e)); x-=32; y+=e
        # on from the nearest point of the curve that lies ahead
        q=C[i+1:]; i=i+1+int(((q-[x,y])**2).sum(1)[:max(1,j+25)].argmin())
    return o
