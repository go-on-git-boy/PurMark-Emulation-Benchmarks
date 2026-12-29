"""fit.py : rebuilds a target picture from few shapes: stripes that run to the right edge, slanted stripes, shapes of 7 by 7 points, strips of 8 by 7 that repeat. Painter's order; at most 12 shapes in a row, 5 over each other"""
import numpy as np,sys; from lab import lab
from PIL import Image
PAL=np.array([(0,0,0),(132,195,204),(176,223,11),(98,206,170),(255,129,196),(208,136,203),(255,161,31),(208,208,208),(0,0,0),(132,195,204),(176,223,11),(164,234,150),(255,135,190),(198,177,255),(255,160,34),(208,208,208)],float)
LP=lab(PAL); DD=np.sqrt(((LP[:,None]-LP)**2).sum(2)); DD=DD/DD[0,7]; DD=np.where(DD>0,.35+.65*np.minimum(DD,1.2),0); DD[np.arange(16)%8==0]=DD[0]; DD[0,8]=DD[8,0]=0; DD[0,0]=DD[8,8]=0
W,H=75,60
class Obj:
    def __init__(s,kind,y0,y1,x,c,mask=None,e=75,slope=0): s.kind,s.y0,s.y1,s.x,s.c,s.mask,s.e,s.slope=kind,y0,y1,x,c,mask,e,slope; s.slot=None
    def draw(s,P):
        for y in range(s.y0,min(H,s.y1)):
            if s.kind=='S': x=max(0,min(W,int(np.floor(s.x+s.slope*(y-s.y0))))); P[y,x:s.e]=s.c
            elif s.kind=='T':
                r=s.mask[(y-s.y0)%7]; 
                for i in np.nonzero(r)[0]:
                    if 0<=s.x+i<W: P[y,s.x+i]=s.c
            else:
                r=s.mask[(y-s.y0)%7]
                for x in range(max(0,s.x),s.e):
                    if r[(x-s.x)%8]: P[y,x]=s.c
    def span(s,y):
        if s.kind=='S': return max(0,int(s.x+s.slope*(y-s.y0))),s.e
        if s.kind=='T': return s.x,s.x+7
        return s.x,s.e
def over(a,b):
    for y in range(max(a.y0,b.y0),min(a.y1,b.y1)):
        p,q=a.span(y),b.span(y)
        if p[0]<q[1] and q[0]<p[1]: return True
    return False
def slots(objs,free,prio=0):
    """objs in painter's order. free[slot] = rows that are still free (set). top shape gets the lower slot (prio 0) or the higher (prio 1). returns False when it can't be done"""
    use=[set(f) for f in free]; got={}
    L=list(range(len(objs)))[::-1]; rng=range(12) if prio==0 else range(11,-1,-1)
    for i in L:
        o=objs[i]; rows=set(range(o.y0,o.y1)); lim=[got[j] for j in L if j>i and over(o,objs[j])]
        ok=None
        cand=[k for k in rng if (o.slope==0 or k in ((8,9,10) if o.slope<0 else (5,6,7)))]
        for k in cand:
            if rows<=use[k] and all((k>g if prio==0 else k<g) for g in lim): ok=k; break
        if ok is None: return False
        got[i]=ok; use[ok]-=rows
    for i in L: objs[i].slot=got[i]
    return use
def depth_ok(objs,o):
    for y in range(o.y0,o.y1):
        a=np.zeros(W+16,int); p=o.span(y); a[p[0]+8:p[1]+8]+=1
        for q in objs:
            if q.y0<=y<q.y1: r=q.span(y); a[r[0]+8:r[1]+8]+=1
        if a[p[0]+8:p[1]+8].max()>5: return False
    return True
def fit(T,colors,seeds=(),words=170,tiles=16,free=None,prio=0,rep={},have=(),tone=1.,minh=2,wt=None,maxtile=21,log=False,ymax=H):
    free=free or [set(range(H)) for _ in range(12)]; objs=list(seeds); cur=np.full((H,W),255 if (T==255).any() else 0,np.uint8); clear=(T==255)
    def err(P):
        t=np.where(clear,0,T); p=np.where(P==255,0,P); e=DD[p,t]; e=np.where(clear,np.where(P==255,0,1.1),np.where(P==255,1.0,e)); return e if wt is None else e*wt
    for o in objs: o.draw(cur)
    assert slots(objs,free,prio) is not False,'seeds do not fit'
    ec={c:err(np.full((H,W),c,np.uint8)) for c in colors}; spent=sum(6 for o in objs); nt=len({id(o.mask) for o in objs if o.kind=='T'}); rep=dict(rep); bad=set(); masks=list(have)
    while spent<words:
        E=err(cur); best=[]
        for c in colors:
            g=E-ec[c]; I=np.zeros((H+1,W+1)); I[1:,1:]=g.cumsum(0).cumsum(1)
            for e in (75,69,53) if rep.get('solid') else (75,):
                C=I[:,e][:,None]-I[:,:e]; G=C[None]-C[:,None] # y1? G[y0,y1,x]
                iu=np.triu(np.ones((H+1,H+1),bool),minh); G=np.where(iu[:,:,None],G,-9)
                for q in np.argpartition(G.ravel(),-6)[-6:]: y0,y1,x=np.unravel_index(q,G.shape); best.append((G[y0,y1,x]/6.5,'S',c,y0,y1,x,e))
            for h in (7,14,21,28):
                if h>maxtile: break
                gg=np.zeros((H+14,W+14)); gg[7:7+H,7:7+W]=g; s=sum(gg[7*k:gg.shape[0]-h+7+7*k] for k in range(h//7)); s=np.maximum(s,0); J=np.zeros((s.shape[0]+1,s.shape[1]+1)); J[1:,1:]=s.cumsum(0).cumsum(1); Q=J[7:,7:]-J[:-7,7:]-J[7:,:-7]+J[:-7,:-7]
                Q[:7]=-1; Q[H-h+8:]=-1 # whole shapes only
                if nt<tiles:
                    for q in np.argpartition(Q.ravel(),-6)[-6:]: y,x=np.unravel_index(q,Q.shape); best.append((Q[y,x]/7.5,'T',c,y-7,y-7+h,x-7,0))
            for mi,m in enumerate(masks): # a shape that is there already, at another place
                for h in (7,14,21,28):
                    if h>maxtile: break
                    gg=np.zeros((H+14,W+14)); gg[7:7+H,7:7+W]=g; s=sum(gg[7*k:gg.shape[0]-h+7+7*k] for k in range(h//7)); V=np.lib.stride_tricks.sliding_window_view(s,(7,7)); Q=(V*m).sum((2,3)); Q[:7]=-1; Q[H-h+8:]=-1
                    for q in np.argpartition(Q.ravel(),-3)[-3:]: y,x=np.unravel_index(q,Q.shape); best.append((Q[y,x]/6.5,'T',c,y-7,y-7+h,x-7,mi+1))
            for e,n in rep.items():
                if e=='solid' or n<=0: continue
                for h in (7,14,21,28):
                    for y in range(0,H-h+1):
                        a=sum(g[y+7*k:y+7*k+7] for k in range(h//7))
                        for x in range(0,e-15):
                            w=(e-x)//8*8; z=a[:,x:x+w].reshape(7,-1,8).sum(1); r=(e-x)-w
                            if r: z=z.copy(); z[:,:r]+=a[:,x+w:e]
                            v=np.maximum(z,0).sum(); best.append((v/7.5,'R',c,y,y+h,x,e))
        best.sort(key=lambda b:-b[0]); done=False
        for b in best[:400]:
            v,k,c,y0,y1,x,e=b
            if v<=.12 or b[1:] in bad or y1>ymax: continue
            y0,y1,x=int(y0),int(y1),int(x); g=E-ec[c]
            if k=='S': o=Obj('S',y0,y1,x,c,e=e)
            elif k=='T':
                gg=np.zeros((H+14,W+14)); gg[7:7+H,7:7+W]=g; z=sum(gg[y0+7+7*j:y0+14+7*j,x+7:x+14] for j in range((y1-y0)//7)); o=Obj('T',y0,y1,x,c,masks[e-1] if e else z>0)
            else:
                a=sum(g[y0+7*j:y0+7*j+7] for j in range((y1-y0)//7)); w=(e-x)//8*8; z=a[:,x:x+w].reshape(7,-1,8).sum(1); r=e-x-w
                if r: z[:,:r]+=a[:,x+w:e]
                o=Obj('R',y0,y1,x,c,z>0,e=e)
            if not depth_ok(objs,o) or slots(objs+[o],free,prio) is False: bad.add(b[1:]); continue
            objs.append(o); o.draw(cur); spent+=6; done=True
            if k=='T' and not e: nt+=1; masks.append(o.mask)
            if k=='R': rep[e]-=1
            if log: print(k,'colour',c,'rows',y0,y1,'x',x,'e',e,'gain %.1f'%v,'left %.0f'%err(cur).sum())
            break
        if not done: break
    use=slots(objs,free,prio); return objs,cur,use,err(cur).sum()
def pic(P,f=10):
    q=PAL[np.where(P==255,0,P)].astype(np.uint8); return np.kron(q,np.ones((8,10,1),np.uint8))
