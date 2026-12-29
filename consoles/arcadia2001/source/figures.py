"""figures.py: four small figures of one colour (8 points wide, 8 rows of two lines) that put the fine detail over the blocks. film.pkl -> spr.pkl"""
import pickle,sys; from signs import *; from classes import *
from scipy import ndimage as nd
# scene: list of (colour, x0,y0,x1,y1 box of its left upper corner, weight colour set)
SP=[[(3,88,84,104,110),(7,20,40,64,150),(7,20,40,64,150),(5,20,20,64,112)],
    [(7,54,46,60,56),(7,36,120,62,176),(7,36,120,62,176),(7,66,104,92,130)],
    [(7,50,44,72,80),(7,50,44,72,80),(7,50,90,72,140),(1,50,44,72,80)],
    [(3,36,80,44,92),(3,51,80,59,92),(3,67,80,75,92),(3,83,80,91,92)]]
IRIS=[0x3C,0x7E,0xE7,0xE7,0x7E,0x3C,0,0]; EYE=[0,0x3C,0x42,0x99,0x99,0x42,0x3C,0]
CL=8 # points of moving that cost as much as a point of detail
def cell(a): # sums over a box 1 wide, 2 high at every place
    return a+np.roll(a,-1,0)
def track(G,box,lam):
    x0,y0,x1,y1=box; g=G[:,y0:y1,x0:x1]; n=len(g); S=g[0].copy(); B=[]; R=6; sh=[(dy,dx) for dy in range(-R,R+1) for dx in range(-R,R+1)]
    for i in range(1,n):
        P=np.pad(S,R,constant_values=-1e9); h,w=S.shape; C=np.stack([P[R+dy:R+dy+h,R+dx:R+dx+w]-lam*(abs(dy)*.6+abs(dx)) for dy,dx in sh]); b=C.argmax(0); B.append(b); S=C.max(0)+g[i]
    p=np.unravel_index(S.argmax(),S.shape); o=[p]
    for b in B[::-1]: dy,dx=sh[b[p]]; p=(min(max(p[0]+dy,0),S.shape[0]-1),min(max(p[1]+dx,0),S.shape[1]-1)); o.append(p)
    return [(y+y0,x+x0) for y,x in o[::-1]]
def one(a):
    s,im,l=a; n=len(im); K=np.stack([classes(r,s) for r in im]); inv={tuple(c):i for i,c in enumerate(C8.tolist())}
    V=np.stack([view3(l,i) for i in range(n)]); code=(V[...,0]>0)*4+(V[...,1]>0)*2+(V[...,2]>0); m=np.zeros(8,int)
    for c,i in inv.items(): m[(c[0]>0)*4+(c[1]>0)*2+(c[2]>0)]=i
    cur=m[code]; out=[]; own=[]
    for c,*box in SP[s]:
        if c==3 or s==1 and box[0]==54: # an eye: always the same shape, where the Dreamcast has its iris; away while a cat is before it
            T=[]; sh=[]; pos=None
            for i in range(n):
                if s==1: y,x=49,55; g=EYE; ok=1
                else:
                    x0,y0,x1,y1=box; q=K[i,y0-2:y1+14,x0-3:x1+11]==3; ok=q.sum()>=9; g=IRIS
                    if ok: yy,xx=np.nonzero(q); new=(int(round(yy.mean()+y0-2-6)),int(round(xx.mean()+x0-3-3.5))); pos=new if pos is None or max(abs(new[0]-pos[0]),abs(new[1]-pos[1]))>1 else pos
                    y,x=pos or (box[1],box[0])
                g=g if ok else [0]*8; T.append((y,x)); sh.append(g); b=np.unpackbits(np.array(g,np.uint8)[:,None],axis=1)>0; w=np.repeat(b,2,0); cur[i,y:y+16,x:x+8]=np.where(w,c,cur[i,y:y+16,x:x+8])
            v=np.array([any(g) for g in sh]); v=nd.binary_closing(np.pad(v,4,mode='edge'),np.ones(5))[4:-4]; v=nd.binary_opening(np.pad(v,4,mode='edge'),np.ones(4))[4:-4]; sh=[(EYE if s==1 else IRIS) if z else [0]*8 for z in v] # no blinking of a picture or two
            for i in range(1,n): T[i]=tuple(int(np.clip(T[i][k],T[i-1][k]-6,T[i-1][k]+6)) for k in (0,1))
            out.append((c,T,np.array(sh,np.uint8))); continue
        gain=(DM[K,cur]-DM[K,c]).astype(np.float32); gain[(K!=c)&(gain>0)]=0; c2=gain+np.roll(gain,-1,1); g=np.maximum(c2,0) # gain of a point of two lines
        # sum over 8 points, 8 rows of two lines
        a=sum(np.roll(g,-2*j,1) for j in range(8)); G=sum(np.roll(a,-j,2) for j in range(8)); T=track(G,box,CL); sh=[]; last=None
        for i,(y,x) in enumerate(T):
            q=np.array([[c2[i,y+2*j,x+k] for k in range(8)] for j in range(8)]); b=q>0
            if last is not None: b=np.where(np.abs(q)<9,last,b) # small doubts: as before
            last=b; sh.append(np.packbits(b,axis=1)[:,0]); w=np.repeat(b,2,0); cur[i,y:y+16,x:x+8]=np.where(w,c,cur[i,y:y+16,x:x+8])
        out.append((c,T,np.array(sh)))
    return out,cur
if __name__=='__main__':
    from PIL import Image
    Z=np.load('rgb.npz'); R=[Z[k] for k in Z]; L=pickle.load(open('film.pkl','rb'))
    with ProcessPoolExecutor(4) as ex: O=list(ex.map(one,[(s,R[s],L[s]) for s in range(4)]))
    tot=0
    for s,(o,_) in enumerate(O):
        b=[]
        for c,T,S in o: b.append((int((np.abs(np.diff(S.astype(int),axis=0))>0).sum()),int((np.abs(np.diff(np.array(T),axis=0))>0).sum())))
        print(s,b); 
    pickle.dump([o for o,_ in O],open('spr.pkl','wb')); I=(16,45,75)
    Image.fromarray(np.vstack([np.hstack([np.repeat(np.repeat(C8[O[s][1][i]],3,1),2,0) for s in range(4)]) for i in I])).save('look.png')
