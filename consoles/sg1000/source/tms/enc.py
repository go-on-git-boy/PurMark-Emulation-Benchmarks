"""enc.py : pictures.npz -> what the console has to load and to change for every picture -> film.pkl
Each third of the screen has 256 signs. New ones are written into signs nobody shows, then the cells are changed all at once."""
from conv import *; import pickle,time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
E=lambda n,d:float(os.environ.get(n,d)); MAXL,KEEP=int(E('MAXL','200')),1
THRS=[float(x) for x in os.environ.get('THRS','2500,2500,700,2500').split(',')]  # the calm CROWD can be drawn more exactly
MAXLS=[int(x) for x in os.environ.get('MAXLS','205,190,175,185').split(',')]
D2=DD.copy(); D2[1]=D2[:,1]; D2=np.minimum(D2,D2.T); D2[0]=D2[1]; D2[:,0]=D2[:,1]; np.fill_diagonal(D2,0)
def canon(b,F,Bk): # rows of 8 -> pattern, colour, always the same way round
    p=np.packbits(b,axis=-1)[...,0]; c=(F<<4|Bk); c=np.where(p==0,Bk<<4|Bk,np.where(p==255,F<<4|F,c)); p=np.where(p==255,0,p); return p.astype(np.uint8),c.astype(np.uint8)
def cells(T):
    b,F,Bk=two(T); p,c=canon(b,F,Bk); q=np.concatenate([p.reshape(24,8,32),c.reshape(24,8,32)],1).transpose(0,2,1).reshape(768,16); r=undo(b,F,Bk).astype(np.uint8); pic=r.reshape(24,8,32,8).transpose(0,2,1,3).reshape(768,64); t=T.reshape(24,8,32,8).transpose(0,2,1,3).reshape(768,64); return q,pic,t
def feat(p): return LAB[p.reshape(-1,2,4,2,4)].mean((2,4)).reshape(-1,12).astype(np.float32)
def scene(a):
    s,Z=a; N=len(Z); THR=LOSSY=ALT=THRS[s]; C=[cells(z) for z in Z]; tiles=[]; tp=np.zeros((60000,64),np.uint8); tf=np.zeros((60000,12),np.float32); nt=0; idxof={}
    slot=[[-1]*256 for _ in range(3)]; last=[[-1]*256 for _ in range(3)]; where=[{} for _ in range(3)]; disp=[None]*768; dp=np.zeros((768,64),np.uint8); out=[]; late=[]
    for n in range(N):
        q,pic,t=C[n]; e=D2[dp,t].sum(1) if n else np.full(768,1e9); e0=D2[pic,t].sum(1); gain=e-e0; flat=(pic==pic[:,:1]).all(1); gain=np.where(flat&(e>e0),np.maximum(gain,THR+1),gain); load=[]; inpl=[]; users=dict(Counter(x for x in disp if x)); names=[]; used=[{x[1] for x in disp[k*256:k*256+256] if x} for k in range(3)]; free=[sorted([i for i in range(256) if i not in used[k]],key=lambda i:last[k][i]) for k in range(3)]; taken=[set() for _ in range(3)]; nl=0; miss=0
        f=feat(pic); lim=MAXLS[s] if n else 768
        for c in np.argsort(-gain):
            if gain[c]<=THR: break
            k=c//256; key=q[c].tobytes(); u=idxof.get(key,-1); 
            if u<0 or u not in where[k]:
                best=None
                if n and not flat[c]:
                    if u<0:
                        d=((tf[:nt]-f[c])**2).sum(1); m=min(12,nt); L=np.argpartition(d,m-1)[:m]; z=D2[tp[L],pic[c]].sum(1); j=int(z.argmin()); 
                        if z[j]<=LOSSY: u=int(L[j])
                    if u<0 or u not in where[k]: # one that this third has already
                        L=np.fromiter(where[k].keys(),int,len(where[k])); 
                        if len(L): z=D2[tp[L],pic[c]].sum(1); j=int(z.argmin()); u=int(L[j]) if z[j]<=ALT else u
            if u>=0 and u in where[k]: sl=where[k][u]
            else:
                while free[k] and free[k][0] in taken[k]: free[k].pop(0)
                if nl>=lim: miss+=1; continue
                ip=0
                if free[k]: sl=free[k].pop(0)
                elif disp[c] and users.get(disp[c])==1 and disp[c][1] not in taken[k]: sl=disp[c][1]; ip=1
                else: miss+=1; continue
                old=slot[k][sl]; 
                if old>=0: del where[k][old]
                new=u<0
                if new: u=nt; tiles.append(key); tp[nt]=pic[c]; tf[nt]=f[c]; idxof[key]=nt; nt+=1
                slot[k][sl]=u; where[k][u]=sl; (inpl if ip else load).append((k,sl,u,new)); nl+=1
            taken[k].add(sl); last[k][sl]=n; 
            if disp[c]!=(k,sl): names.append((int(c),sl)); users[disp[c]]=users.get(disp[c],0)-1; disp[c]=(k,sl); users[(k,sl)]=users.get((k,sl),0)+1
            dp[c]=tp[u]
        for x in disp:
            if x: last[x[0]][x[1]]=n
        out.append((load,sorted(names),inpl)); late.append(miss)
    sz=lambda b:1+(b[:8]!=bytes(8))*8+1+sum(b[i]!=b[i-1] for i in range(9,16))
    A=sum(sz(b)+1 for b in tiles); Rf=sum(4 for l,_,i in out for x in l+i if not x[3]); 
    def runs(L): return sum(1 for i in range(len(L)) if i==0 or L[i][0]!=L[i-1][0]+1)
    Nm=sum(len(m)+3*runs(m) for _,m,_ in out)
    print(s,'signs',nt,'bytes: signs %d, again %d, names %d = %d'%(A,Rf,Nm,A+Rf+Nm),'loads mean %d max %d'%(np.mean([len(l)+len(i) for l,_,i in out[1:]]),max(len(l)+len(i) for l,_,i in out[1:])),'names max',max(len(m) for _,m,_ in out[1:]),'runs max',max(runs(m) for _,m,_ in out[1:]),'put off mean %d max %d'%(np.mean(late),max(late)),flush=True); return tiles,out
def view(r,n): # what stands on the screen after picture n
    tiles,out=r; sl=[[bytes(16)]*256 for _ in range(3)]; d=[(0,0)]*768
    for l,m,i in out[:n+1]:
        for k,s,u,_ in l+i: sl[k][s]=tiles[u]
        for c,s in m: d[c]=(c//256,s)
    o=np.zeros((192,256),int)
    for c,(k,s) in enumerate(d): b=np.frombuffer(sl[k][s],np.uint8); y,x=c//32*8,c%32*8; o[y:y+8,x:x+8]=np.where(np.unpackbits(b[:8]).reshape(8,8)==1,b[8:,None]>>4,b[8:,None]&15)
    return PAL[o]
if __name__=='__main__':
    Z=np.load('pictures.npz')
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(scene,[(s,Z['arr_%d'%s]) for s in range(4)]))
    pickle.dump(R,open('film.pkl','wb')); show([view(R[s],n) for s,n in ((0,50),(0,119),(1,30),(1,100),(2,40),(2,113),(3,30),(3,91))],'/tmp/v/h.png'); Image.open('/tmp/v/h.png').resize((1280,1920),0).save('/tmp/v/h.png')
