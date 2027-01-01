"""pics_hs.py : the Dreamcast's pictures at 320 x 240 in up to 1024 colors a scene, for the HyperScan -> idxN.npy, palN.npy"""
import sys,os,numpy as np; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'); sys.path.insert(0,T); import make as M, film as F
from concurrent.futures import ProcessPoolExecutor
W,H,NC=320,240,1024; L=dict(name='MATTEL HYPERSCAN',version=2,screen=dict(size=[W,H]),show=dict(every=[2,2,2,2],camera='moves',sparks=0),page=dict(width=26,height=25,indent=2,title_rows=[25.4,27,28.6],version_col=15))
def one(k):
    steps=list(range(0,600,L['show']['every'][k])) if k<4 else [120] if k==4 else [190]; a=M.render(L,k,steps)
    if k<4: M.bar(a,steps,W,H)
    M.pages(L,k,a); code=((a[...,0]>>3).astype(np.uint32)<<11)|((a[...,1]>>2).astype(np.uint32)<<5)|(a[...,2]>>3); u,inv,cnt=np.unique(code,return_inverse=True,return_counts=True); inv=inv.reshape(code.shape); w=cnt**.62; s=np.stack([(u>>11)*255./31,(u>>5&63)*255./63,(u&31)*255./31],1)
    lab=F.lab(s); pick=np.arange(len(u))
    if len(u)>NC: cand=np.argsort(-w,kind='stable')[:3000]; pick=cand[F.reduce(lab,w,NC,lab[cand])]
    near=F.near(lab,lab[pick]); np.save(f'idx{k}.npy',near[inv].astype(np.uint16)); np.savez(f'pal{k}.npz',lab=lab[pick].astype('<f4'),c=u[pick].astype('<u2')); np.savez(f'txt{k}.npz',t=np.array(L.get('_text',[0,0,0])))
    return k,len(steps),len(u),len(pick),float(np.sqrt(((lab-lab[pick][near])**2).sum(1)@cnt/cnt.sum()))
if __name__=='__main__':
    with ProcessPoolExecutor(2) as X:
        for r in X.map(one,range(6)): print(r)
