"""post.py : pictures in the console's 8 colours. Every colour of the Dreamcast becomes one colour, or two in a pattern of 2 x 2 points"""
import numpy as np
PAL=np.array([[(i&1)*255,(i>>1&1)*255,(i>>2&1)*255] for i in range(8)],np.uint8); K,R,G,Y,B,M,C,W=range(8)
def lin(v): v=v/255.; return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def lab(c):
    r=lin(np.asarray(c,float)); l=np.cbrt(r@[.4122,.5363,.0515]); m=np.cbrt(r@[.2119,.6807,.1074]); s=np.cbrt(r@[.0883,.2817,.63]); return np.stack([100*(.2105*l+.7936*m-.0041*s),130*(1.978*l-2.4286*m+.4506*s),130*(.0259*l+.7828*m-.8087*s)],-1)
MIX=[(a,a,0) for a in range(8)]+[(a,b,n) for a in range(8) for b in range(8) if a!=b for n in (4,8) if n<8 or a<b]
def mixes(ban=(),pay=.10):
    m=[q for q in MIX if q[0] not in ban and q[1] not in ban]; p=PAL/255.
    # a pattern looks like the mean of its light; far apart colours look rough, that costs
    L=lab(PAL); o=[]; c=[]
    for a,b,n in m: g=lin(PAL[a])*(1-n/16)+lin(PAL[b])*n/16; o.append(np.where(g<=.0031308,g*12.92,1.055*g**(1/2.4)-.055)*255); c.append(pay*np.linalg.norm(L[a]-L[b])*(n>0))
    return m,lab(np.array(o)),np.array(c)
BY=np.array([[0,8],[12,4]])
def one(a,gain=(1,1,1),ban=(),fix={},pay=.10,sat=1.25):
    """a: pictures n,h,w,3. gain: how much light, saturation"""
    n,h,w=a.shape[:3]; m,L,c=mixes(ban,pay); g=np.stack(np.meshgrid(*[np.arange(32)*255/31]*3,indexing='ij'),-1).reshape(-1,3); t=lab(np.clip(g*np.array(gain),0,255)); t[:,1:]*=sat
    d=((t[:,None]-L[None])*np.array([1,1.0,1.0])); near=(np.sqrt((d**2).sum(-1))+c).argmin(1); v=np.array(m)
    q=near.reshape(32,32,32)[a[...,0]>>3,a[...,1]>>3,a[...,2]>>3]; by=np.tile(BY,(h//2,w//2)); return np.where(v[:,2][q]>by[None],v[:,1][q],v[:,0][q]).astype(np.uint8)
SET=[dict(gain=(1.3,1.3,1.3)),dict(gain=(1.3,1.3,1.3)),dict(gain=(1.4,1.4,1.4)),dict(gain=(1.4,1.4,1.4))]
