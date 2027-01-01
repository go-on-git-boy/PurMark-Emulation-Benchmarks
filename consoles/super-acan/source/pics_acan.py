"""pics.py : the Dreamcast's pictures at 256 x 240 in 255 colors a scene, for the Super A'can -> idxN.npy, palN.npy"""
import sys,os,numpy as np; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'); sys.path.insert(0,T); import make as M, film as F
from concurrent.futures import ProcessPoolExecutor
L=dict(name="SUPER A'CAN",version=2,screen=dict(size=[256,240]),show=dict(every=[3,2,3,4],camera='moves',sparks=0),color=dict(space='rgb555'),page=dict(width=28,height=25,indent=2,title_rows=[26,27.4,29]))
def one(k):
    steps=list(range(0,600,L['show']['every'][k])) if k<4 else [120] if k==4 else [190]; a=M.render(L,k,steps)
    if k<4: M.bar(a,steps,256,240)
    M.pages(L,k,a); q=a>>3; code=(q[...,0].astype(np.uint32)<<10)|(q[...,1].astype(np.uint32)<<5)|q[...,2]; u,inv,cnt=np.unique(code,return_inverse=True,return_counts=True); inv=inv.reshape(code.shape); s=np.stack([u>>10,u>>5&31,u&31],1); rgb=s*255./31; w=cnt**.62
    if k==5: e=np.array([[30,28,25],[3,1,2]]); s=np.concatenate([s,e]); rgb=np.concatenate([rgb,e*255./31]); w=np.concatenate([w,[w.sum()]*2])
    lab=F.lab(rgb); cand=np.argsort(-w)[:900]; pick=cand[F.reduce(lab,w,255,lab[cand])]; near=F.near(lab,lab[pick]); idx=(near[inv]+1).astype(np.uint8); pal=np.concatenate([np.zeros((1,3),int),s[pick]]); pal=np.concatenate([pal,np.zeros((256-len(pal),3),int)]); np.save(f'idx{k}.npy',idx); np.save(f'pal{k}.npy',pal); np.savez(f'txt{k}.npz',t=np.array(L.get('_text',[0,0,0])))
    return k,len(steps),len(u),len(pick),float(np.sqrt(((lab[:len(cnt)]-lab[pick][near[:len(cnt)]])**2).sum(1)@cnt/cnt.sum()))
if __name__=='__main__':
    with ProcessPoolExecutor(3) as X:
        for r in X.map(one,range(6)): print(r)
