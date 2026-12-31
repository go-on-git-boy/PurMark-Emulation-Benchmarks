"""cells.py: pictures out of 16 by 26 signs of the console. Each sign: one of 64 blocks or 64 letters and shapes, and one of 4 pairs of colours"""
import os,re,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
C8=np.array([[255,255,255],[255,255,0],[0,255,255],[0,255,0],[255,0,255],[255,0,0],[0,0,255],[0,0,0]],np.uint8) # white yellow cyan green magenta red blue black
def lab(a):
    a=np.asarray(a,float)/255; a=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92); return llab(a)
def llab(a):
    x=a@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/np.array([.9505,1,1.089]); f=np.where(x>.008856,np.cbrt(np.maximum(x,1e-9)),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
LINE=np.where(C8>0,1.,0.)
S=open(HERE+'/shapes.txt').read().split('\n'); CH=np.zeros((64,8),np.uint8)
for i in range(56): CH[i]=[int(x) for x in S[i].split()]
UDC=[[0xAA,0x55]*4,[0x88,0,0x22,0]*2,[0x77,0xFF,0xDD,0xFF]*2,[255]*4+[0]*4,[0]*4+[255]*4,[0xF0]*8,[0x0F]*8,[0,0x3C,0x7E,0x7E,0x7E,0x7E,0x3C,0]]
CH[56:]=UDC; MIX={56:.5,57:.125,58:.875}
BL=np.zeros((64,8),np.uint8)
for i in range(64):
    t=(3 if i&1 else 0)|(0x1c if i&2 else 0)|(0xe0 if i&4 else 0); b=(3 if i&8 else 0)|(0x1c if i&16 else 0)|(0xe0 if i&32 else 0); BL[i]=[t]*4+[b]*4
bits=lambda a:np.unpackbits(a,axis=1).reshape(len(a),64).astype(np.float32)
PB,PC=bits(BL),bits(CH); SOL=lab(C8)
OK_=np.array([i for i in range(64) if i<16 or i>=56]) # no letters in the pictures
FLAT=[(f,b,k,m) for k,m in MIX.items() for f in range(8) for b in range(8)]
MIXLAB=np.stack([llab(LINE[f]*m+LINE[b]*(1-m)) for f,b,k,m in FLAT])
W3=np.array([1.,.75,.75])
def boost(im,sat=1.35,gain=1.25):
    a=im.astype(float); g=a.mean(-1,keepdims=True); return np.clip((g+(a-g)*sat)*gain,0,255)
def costs(im,dith=60.):
    """im: 208x128x3 -> the cost of every sign with every pair: blocks [416,64,8,8], letters [416,64,8,8]"""
    t=lab(im).reshape(26,8,16,8,3).transpose(0,2,1,3,4).reshape(416,64,3); E=(((t[:,:,None]-SOL)*W3)**2).sum(3).astype(np.float32) # cell, point, colour
    E=np.minimum(E,6000); T=E.sum(1) # cell, colour
    A=np.einsum('pk,cke->cpe',PB,E); B=T[:,None]-A; cb=A[...,:,None]+B[...,None,:]
    A=np.einsum('pk,cke->cpe',PC,E); B=T[:,None]-A; cc=A[...,:,None]+B[...,None,:]
    M=np.minimum((((t[:,:,None]-MIXLAB[None,None])*W3)**2).sum(3),6000).sum(1)+dith*64
    M=M.reshape(416,3,8,8)
    for i in range(3): cc[:,56+i]=M[:,i]
    bad=np.ones(64,bool); bad[OK_]=0; cc[:,bad]=1e9; return cb,cc
def rows(cb,cc,f2,b2,default=None,w=None):
    """best first colours of each row and the kind of row, for the fixed second pair. cb, cc may be lists of pictures (summed)"""
    # cell cost with f in {f1,f2}, b in {b1,b2}
    R=[]
    for kind,c in (('b',cb),('c',cc)):
        m=c.min(2) # pictures,cells,8,8 : best pattern for each pair
        o=np.zeros(m.shape[:2]+(8,8),np.float32)
        a=np.minimum(m,m[:,:,f2:f2+1,:]); a=np.minimum(a,a[:,:,:,b2:b2+1]); R.append(a.sum(0).reshape(26,16,8,8)) # f1 rows, b1 columns
    return R
def bestpair(cb,cc):
    r=[]
    for f2 in range(8):
        for b2 in range(8):
            if f2==b2: continue
            x=rows(cb,cc,f2,b2); e=np.minimum(x[0].sum(1).reshape(26,64).min(1),x[1].sum(1).reshape(26,64).min(1)).sum(); r.append((float(e),f2,b2))
    return sorted(r)
def picture(cb,cc,pal,f2,b2):
    """one picture: numbers of the signs for the colours of its rows: pal [26][kind,f1,b1]"""
    o=np.zeros(416,np.uint8)
    for y,(k,f1,b1) in enumerate(pal):
        c=(cb if k=='b' else cc)[y*16:y*16+16]; q=np.stack([c[:,:,f1,b1],c[:,:,f2,b1],c[:,:,f1,b2],c[:,:,f2,b2]],1).reshape(16,256); o[y*16:y*16+16]=q.argmin(1) # number = colours*64+pattern, as the chip wants it
    return o
def view(o,pal,f2,b2):
    r=np.zeros((208,128,3),np.uint8)
    for i,v in enumerate(o):
        y,x=i//16,i%16; k,f1,b1=pal[y]; P=(PB if k=='b' else PC)[v&63].reshape(8,8)>0; r[y*8:y*8+8,x*8:x*8+8]=np.where(P[...,None],C8[f2 if v&64 else f1],C8[b2 if v&128 else b1])
    return r
