"""zones.py: cuts the picture of each scene into bands with 4 colours on the left and 4 on the right -> zones.pkl"""
import os,sys,pickle; from pal import *; HERE=os.path.dirname(os.path.abspath(__file__))
from concurrent.futures import ProcessPoolExecutor
LW=np.array([1.15,.8,.8])
D=(((LAB[:,None]-LAB)*LW)**2).sum(2); DF=D.copy(); GRN=(PAL[:,1].astype(int)>PAL[:,0].astype(int)+20); DF[np.ix_(~GRN,GRN)]+=4000; D=np.minimum(D,2500.)
def nearest(im):
    q=im.reshape(-1,3); k=(q[:,0].astype(int)>>2)<<12|(q[:,1].astype(int)>>2)<<6|q[:,2]>>2; u,inv=np.unique(k,return_inverse=True); t=lab(np.stack([(u>>12)*4+2,(u>>6&63)*4+2,(u&63)*4+2],1)); d=(((t[:,None]-LAB)*LW)**2).sum(2); return d.argmin(1).astype(np.uint8)[inv].reshape(im.shape[:-1])
# the colours each scene may use: few, so that a figure keeps its colours from band to band
USE=[[0,1,2,4,6,112,104,56,48,77,79,86,87,113,202,114],[0,1,3,5,6,112,48,56,77,79,86,87,85,94,202,104],[0,1,5,112,96,113,87,102],[0,1,2,3,5,6,79,202,112,113,107,87,96,118,56,216,72]]
SPLIT=None
MEET=[23,14,29,10] # where left and right meet, in 4 points: the same for a whole scene, so that it need not change on the way down
MIN,MAX,PEN=4,20,float(os.environ.get('PEN','4500'))
def best4(h,C):
    """h: weights over the candidates (for the left and the right part), C: costs. greedy, then swaps"""
    A=h[:,None]*C; tot=A.sum(0); S=[int(tot.argmin())]; cur=A[:,S[0]]
    while len(S)<4: n=np.minimum(cur[:,None],A).sum(0); j=int(n.argmin()); S.append(j); cur=np.minimum(cur,A[:,j])
    e=cur.sum()
    for _ in range(3):
        ch=0
        for i in range(4):
            r=A[:,[S[k] for k in range(4) if k!=i]].min(1); n=np.minimum(r[:,None],A).sum(0); j=int(n.argmin())
            if n[j]<e-1e-6: S[i]=j; e=n[j]; ch=1
        if not ch: break
    return e,S
def clean(s,im):
    """the drawing tool's hard light steps on the road are not in the Dreamcast's picture"""
    im=im.astype(int); r,g,b=im[...,0],im[...,1],im[...,2]; o=im.copy()
    if s<2: m=(r>225)&(g>100)&(g<152)&(b>98)&(b<160)&(abs(g-b)<26); m[:,:(56 if s else 78)]=0; o[m]=(248,109,112)
    if s==1: o[:,:8]=o[:,9:10]
    if s==2: m=(r>150)&(r<205)&(g>70)&(g<108)&(b>35)&(b<80); m[:,70:]=0; o[m]=(129,60,29)
    if s==2: # the eyes of the audience are too small for this screen: each gets two points
        e=(g>150)&(r<g+45); e[:,:66]=0; e[:,:,1:]|=e[:,:,:-1]; o[e]=(190,190,190)
    return o.astype(np.uint8)
def weight(s,im,I):
    """what must not get lost: the green of the eyes, what moves, the colours of cars and cats"""
    im=im.astype(int); r,g,b=im[...,0],im[...,1],im[...,2]; w=np.ones(I.shape,np.float32)
    mv=(I!=np.median(I[::5],0).astype(np.uint8)); w[mv]=2.2
    w[(g>r+25)&(g>b)]=25 if s!=2 else 8
    w[(r>190)&(g>r*.3)&(b<g-35)]*=2+3*(s==1)
    if s==1: q=(r>150)&(r<195)&(g>50)&(g<95)&(b>55)&(b<100); q[:,:40]=0; w[q]=9; w[I==77]=2.5; w[:,72:,50:90][((r>235)&(b<100)&(g>75)&(g<150))[:,72:,50:90]]=22 # the shadows on the road
    if s==2: w[(r>85)&(g<30)]=7; w[:,30:52,68:92][(r+g+b)[:,30:52,68:92]<70]=6; q=w[:,28:46,66:94]; q[(r[:,28:46,66:94]>170)&(b[:,28:46,66:94]<110)&(g[:,28:46,66:94]>120)]=30; q[(r[:,28:46,66:94]>85)&(abs(r-b)[:,28:46,66:94]<30)]=12; w[(r>90)&(r<180)&(g>r*.38)&(g<r*.62)&(b<g)&(np.arange(I.shape[1])[None,:,None]<70)]=3
    return w
def scene(a):
    global SPLIT
    s,im=a; H=im.shape[1]; SPLIT=(MEET[s],) if s<4 else (20,); im=clean(s,im)[::4]; I=nearest(im); W=weight(s,im,I); used=np.unique(I); m=np.zeros(256,int); m[used]=range(len(used)); 
    keep=np.array(USE[s]); C=D[np.ix_(used,keep)]; X=m[I]; n=len(used); N=len(I)
    # how often each colour stands in each row in each column of 4
    Q=np.zeros((H,40,n),np.float32); y=np.arange(H)[None,:,None]; x=np.arange(160)[None,None]//4; np.add.at(Q,(np.broadcast_to(y,X.shape),np.broadcast_to(x,X.shape),X),W/N)
    Q=Q**.85; P=np.concatenate([np.zeros((1,40,n)),Q.cumsum(0)]); 
    cost={}
    for y0 in range(0,H,2):
        for L in range(MIN,MAX+1,2):
            if y0+L>H: break
            q=(P[y0+L]-P[y0]).cumsum(0); b=None
            for sp in (range(4,38,3) if SPLIT is None else SPLIT):
                l,A=best4(q[sp-1],C); r,B=best4(q[39]-q[sp-1],C)
                if b is None or l+r<b[0]: b=(l+r,sp,A,B)
            cost[y0,L]=b
    f={0:(0,None)}
    for y1 in range(MIN,H+1,2):
        f[y1]=min((f[y1-L][0]+cost[y1-L,L][0]+PEN,L) for L in range(MIN,MAX+1,2) if y1-L in f)
    z=[]; y=H
    while y: L=f[y][1]; e,sp,A,B=cost[y-L,L]; z.append((y-L,L,sp,[int(keep[i]) for i in A],[int(keep[i]) for i in B])); y-=L
    if s==2: # the line of the glasses keeps the light on the wall
        for q in z:
            if 102 in q[3] and 113 not in q[3]: q[3][q[3].index(96)]=113
    return z[::-1],f[H][0]
def draw(I,z):
    """numbers of the console's colours -> the 0 to 3 of each point"""
    o=np.zeros(I.shape,np.uint8)
    for y,L,sp,A,B in z:
        o[...,y:y+L,:sp*4]=DF[:,A].argmin(1)[I[...,y:y+L,:sp*4]]; o[...,y:y+L,sp*4:]=DF[:,B].argmin(1)[I[...,y:y+L,sp*4:]]
    return o
def specks(I):
    """lonely points take the colour that most of their neighbours have"""
    n=np.stack([np.roll(np.roll(I,a,-2),b,-1) for a,b in ((0,1),(0,-1),(1,0),(-1,0))]); d=np.stack([np.roll(np.roll(I,a,-2),b,-1) for a,b in ((1,1),(1,-1),(-1,1),(-1,-1))])
    alone=(n!=I).all(0)&(d!=I).all(0); same=(n[0]==n[1])&((n[0]==n[2])|(n[0]==n[3])); alone[...,[0,-1],:]=0; alone[...,:,[0,-1]]=0; return np.where(alone&same,n[0],I)
def view(o,z):
    r=np.zeros(o.shape+(3,),np.uint8)
    for y,L,sp,A,B in z: r[...,y:y+L,:sp*4,:]=PAL[np.array(A)][o[...,y:y+L,:sp*4]]; r[...,y:y+L,sp*4:,:]=PAL[np.array(B)][o[...,y:y+L,sp*4:]]
    return r
def whole(a):
    s,im,z=a; return specks(draw(nearest(clean(s,im)),z))
if __name__=='__main__':
    from PIL import Image
    Z=np.load(HERE+'/rgb.npz'); R=[Z[k] for k in Z]
    with ProcessPoolExecutor(4) as ex: S=list(ex.map(scene,enumerate(R))); O=list(ex.map(whole,[(k,r,S[k][0]) for k,r in enumerate(R)]))
    pickle.dump([z for z,_ in S],open(HERE+'/zones.pkl','wb')); np.savez_compressed(HERE+'/idx.npz',*O); print([(len(z),int(e)) for z,e in S])
    N=len(R[0]); V=np.vstack([np.hstack([view(O[k][i],S[k][0]) for k in range(4)]) for i in (N//10,N//2,N*9//10)]); Image.fromarray(V[:,:320]).resize((1600,1500),0).save(HERE+'/zones-a.png'); Image.fromarray(V[:,320:]).resize((1600,1500),0).save(HERE+'/zones-b.png')
    for k,o in enumerate(O):
        for st in (1,2):
            b=np.packbits(np.unpackbits(o[::st].reshape(-1,1),axis=1)[:,6:].reshape(-1)).reshape(len(o[::st]),100,40); d=b[1:]!=b[:-1]; n=d.sum((1,2)); rn=(d[:,:,1:]&~d[:,:,:-1]).sum((1,2))+d[:,:,0].sum(1); print(k,'every',st,'bytes mean %d max %d, runs mean %d max %d'%(n.mean(),n.max(),rn.mean(),rn.max()))
