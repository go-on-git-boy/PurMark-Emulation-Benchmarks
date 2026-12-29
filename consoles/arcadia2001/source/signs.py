"""signs.py: rgb.npz -> the signs of every picture and the two free colours of each row, with few changes -> film.pkl
Signs 0 to 415: number = pattern + 64 if the second first-colour + 128 if the second ground. 416 to 441: colours of the rows (first*8+ground)"""
from fit import *; from flat import flat; from concurrent.futures import ProcessPoolExecutor; import pickle
FIX=[(0,7),(0,6),(5,7),(0,7)] # the pair that holds for the whole scene: white with black or blue
UD=[56,58,60,62]              # which of the shapes of my own there is room for
TH=[float(x) for x in os.environ.get('TH','74,90,45,90').split(',')]; MOST=int(os.environ.get('MOST','75')); THP=[float(x) for x in os.environ.get('THP','200,500,200,200').split(',')]
def weight(k,med):
    w=np.where(k!=med,2.,1.).astype(np.float32); w[k==3]=4; return w
def scene(a):
    s,R=a; n=len(R); K=[flat(r,s) for r in R]; med=np.median(np.stack(K[::9]),0).astype(int); q=[ccost(k,weight(k,med)) for k in K]; cb=np.stack([a for a,_ in q]); cc=np.stack([b for _,b in q]); f2,b2=FIX[s]
    for i in range(56,64):
        if i not in UD: cc[:,:,i]=1e9
    cc[:,::16]=1e9; cc[:,::16,0]=np.stack([ (q_[:,::16,0]) for q_ in [cc*0+0]])[0] if 0 else cc[:,::16,0]
    # letters rows: the first sign only switches the kind of the row and shows ground 1
    for i in range(n):
        for y in range(26): c=cb[i,y*16,0]; cc[i,y*16]=1e9; cc[i,y*16,0]=c
    # for every row and pair (f1,b1) the least cost of each sign
    def best(c): m=c.min(2); a=np.minimum(m,m[:,:,f2:f2+1,:]); return np.minimum(a,a[:,:,:,b2:b2+1])
    mb,mc=best(cb),best(cc); ch=mc.copy(); ch[:,::16]=cb[:,::16,0] # only (f1,b1) matters there: solid ground 1
    rb=mb.reshape(n,26,16,8,8).sum(2); rc=ch.reshape(n,26,16,8,8).sum(2); kind=[0]*26
    bad=np.zeros((8,8)); bad[f2]=1e7; bad[:,b2]=0; bad[:,3]=1e7; bad[:,7]=1e7*(s==1); np.fill_diagonal(bad,1e7)
    P=[]; O=[]; stat=[]
    for i in range(n):
        for mul in ((1.,1.6,2.5,4,7,12,20) if i else (1.,)): # not too much at once
            o=np.zeros(416,np.uint8); pal=[]; 
            for y in range(26):
                r=(rc if kind[y] else rb)[i,y]+bad; c=(cc if kind[y] else cb)[i,y*16:y*16+16]
                def signs(j):
                    f1,b1=j//8,j%8; C=np.stack([c[:,:,f1,b1],c[:,:,f2,b1],c[:,:,f1,b2],c[:,:,f2,b2]],1).reshape(16,256).copy()
                    sw=C[:,0x40].copy(); C[:,[0x40,0xC0]]=1e9
                    if kind[y]: C[0]=1e9; C[0,0x40]=c[0,0,f1,b1]
                    return C
                def keep(C,p): b=C.argmin(1); return np.where(C[range(16),p]-C[range(16),b]>np.where(C[range(16),b]<6,TH[s]*mul*.45,TH[s]*mul),b,p)
                if i==0: j=int(r.argmin()); C=signs(j); v=C.argmin(1)
                else:
                    p=O[-1][y*16:y*16+16]; j=P[-1][y]; C=signs(j); v=keep(C,p); e=C[range(16),v].sum()+TH[s]*mul*(v!=p).sum()
                    jj=int(r.argmin())
                    if jj!=j:
                        C2=signs(jj); v2=keep(C2,p); e2=C2[range(16),v2].sum()+TH[s]*mul*(v2!=p).sum()+THP[s]*mul
                        if e2<e: j,v=jj,v2
                pal.append(j); o[y*16:y*16+16]=v
            if not i or (o!=O[-1]).sum()+(np.array(pal)!=np.array(P[-1])).sum()<=MOST: break
        P.append(pal); O.append(o)
        if i: d=np.flatnonzero(np.concatenate([O[-1]!=O[-2],np.array(P[-1])!=np.array(P[-2])])); stat.append((len(d),len(d)+1+int((np.diff(d)>1).sum())+1 if len(d) else 1))
    return dict(s=s,kind=kind,P=P,O=O,stat=stat,show=[K[n//6],K[n*7//10]],fix=(f2,b2))
def view3(L,i):
    k,P,o=L['kind'],L['P'][i],L['O'][i]; r=np.zeros((208,128,3),np.uint8); f2,b2=L['fix']
    for y in range(26):
        g=1-k[y]
        for x in range(16):
            v=int(o[y*16+x])
            if v==0xC0: g=1
            if v==0x40: g=0
            p=(PB if g else PC)[v&63].reshape(8,8)>0; r[y*8:y*8+8,x*8:x*8+8]=np.where(p[...,None],C8[f2 if v&64 else P[y]//8],C8[b2 if v&128 else P[y]%8])
    return r
if __name__=='__main__':
    from PIL import Image
    Z=np.load('rgb.npz'); R=[Z[k] for k in Z]
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(scene,[(s,R[s]) for s in range(4)]))
    for s,l in enumerate(L): st=np.array(l['stat']); print(s,'letters rows',sum(l['kind']),'changed mean %.1f max %d'%(st[:,0].mean(),st[:,0].max()),'bytes',st[:,1].sum()+442)
    pickle.dump([dict(s=l['s'],fix=tuple(l['fix']),kind=l['kind'],O=np.array(l['O'],np.uint8),P=np.array(l['P'],np.uint8)) for l in L],open('film.pkl','wb')); n=100
    Image.fromarray(np.vstack([np.hstack([np.hstack([C8[l['show'][k]],view3(l,(n//6,n*7//10)[k])]) for l in L]) for k in (0,1)])).resize((1600,1300)).save('look.png')
