"""data.py : all pictures as squares, and the lists of changes, sized and shown -> data.npz"""
import sys,os,numpy as np
if not os.environ.get('NODRAW'): import post as P, targ as T, tiles as Q
def title():
    a=np.load('pic4.npy')[0,:196]; h,w=a.shape[:2]; i=P.one(a[None],gain=(1.25,)*3,pay=.07)[0]; b=(a==a[:,:1]).all(-1); i[b]=0
    y=np.flatnonzero((i>0).any(1)); g=np.flatnonzero(np.diff(y)>6)[0]; logo=i[y[0]:y[g]+1]; cat=i[y[g+1]:y[-1]+1]; o=np.zeros((192,224),np.uint8); x=(224-w)//2//2*2
    o[4:4+len(logo),x:x+w]=logo; o[46:46+len(cat),x:x+w]=cat; print('logo',len(logo),'cat',len(cat)); return T.cells(o)
def result():
    i=P.one(np.load('pic5.npy')[:,19:211],gain=(1.2,)*3,pay=.07)[0]; i[8:184,16:208]=0; return T.cells(i)
ORDER='ABCDEFGHIKLMNOPRSTUVWY0123456789' # the letters: squares E0 to FF, the last one is a dash on the title
WORDS=[[(4,'EMULATION BENCHMARKS'),(20,'CASIO PV-1000 VERSION 2'),(22,'YOU ARE BEING MEASURED')],
 [(2,'YOU HAVE BEEN MEASURED'),(4,'SCENE  LOWEST PICTURES'),(6,'FLIGHT              14'),(8,'RACE                14'),(10,'CROWD               14'),(12,'BATTLE              14'),(14,'FULL SPEED  42 SECONDS'),(16,'RUN CHECK     00000000'),(18,'    AS IT SHOULD BE'),(20,'TESTS THE PICTURE CHIP')]]
def words(m,L):
    for r,t in L:
        x=(28-len(t))//2
        for i,ch in enumerate(t):
            if ch!=' ': m[r*28+x+i]=0xe0+(31 if ch=='-' else ORDER.index(ch))
def group(items,n,fixed=()):
    """items: (squares, weight of each); all of them together with n squares"""
    X=np.concatenate([t for t,w in items]); W=np.concatenate([w for t,w in items]).astype(float); u,inv=np.unique(X.reshape(len(X),-1),axis=0,return_inverse=True); inv=inv.ravel(); w=np.bincount(inv,W); U=u.reshape(-1,8,8)
    f=[int(np.flatnonzero((u==np.asarray(t).ravel()).all(1))[0]) for t in fixed if (u==np.asarray(t).ravel()).all(1).any()]
    C,a,e=Q.choose(Q.feat(U),w,n,f); print('squares',len(U),'->',len(C),'wrong',int(e)); out=[]; i=0
    for t,_ in items: out.append(a[inv[i:i+len(t)]]); i+=len(t)
    return U[C],out
def make(N=(223,223,223,223)):
    z=np.load('comp.npz'); S=[T.load(k,z) for k in range(4)]; TI,RE=title(),result(); black=np.zeros((8,8),np.uint8); full=black.copy(); full[2:6]=3; half=full.copy(); half[:,4:]=0; out=[]
    for b in range(4):
        base,parts=S[b]; who=np.zeros(672,bool); items=[]
        for name,a,e,m in parts: who|=m
        look=np.ones(672); g=np.arange(672); x,y=g%28,g//28
        if b==2: look[(x>=12)&(x<=15)&(y>=4)&(y<=16)]=2; look[y>=17]=.7
        if b==3: look[y<=6]=1.3
        items.append((base,look*~who+.3*who))
        for name,a,e,m in parts:
            for s in range(len(a)): items.append((a[s][m],np.full(m.sum(),T.WEIGHT[name]/len(a)**.5)))
        extra={1:RE,2:TI}.get(b)
        if extra is not None:
            w=np.ones(672)*.8
            if b==2: w[(y>=9)&(y<=11)]=2; w[(y>=14)&(y<=18)&(x>=10)&(x<=17)]=3; w[y<4]=1.5
            items.append((extra,w))
        sq,maps=group(items+[(np.stack([black,full,half]),np.ones(3))],N[b],[black,full,half]); first=maps[0].copy(); st=[]; i=1
        for name,a,e,m in parts: # every state as a whole map of the cells of this part
            L=[]
            for s in range(len(a)): L.append(maps[i].copy()); i+=1
            st.append((name,L,e,np.flatnonzero(m)))
        for name,L,e,c in st: first[c]=L[0]
        out.append(dict(sq=sq,first=first,parts=st,page=maps[i].copy() if extra is not None else None))
    return out
def runs(old,new,cells):
    """old -> new on the cells: skip, count, squares ..., 0 0. A gap of 1 or 2 in a row is written over"""
    a=sorted((c//28*32+2+c%28,n) for c,o,n in zip(cells,old,new) if o!=n); return a
def view(sq,m,font=None):
    f=np.zeros((256,8,8),np.uint8); f[:len(sq)]=sq
    if font is not None: f[224:256]=font
    return P.PAL[f[m].reshape(24,28,8,8).swapaxes(1,2).reshape(192,224)]
if __name__=='__main__':
    from PIL import Image
    D=make(); import pickle; pickle.dump(D,open('squares.pkl','wb')); w=Image.new('RGB',(1840,1190)); tot=0
    for k,d in enumerate(D):
        w.paste(Image.fromarray(view(d['sq'],d['first'])).resize((448,384),0),(k*460,0)); m=d['first'].copy()
        for name,L,e,c in d['parts']:
            m[c]=L[min(1,len(L)-1)]; q=[len(runs(L[a],L[b],c)) for a,b in e]; print(k,name,len(c),'changes',q); tot+=sum(q)
        w.paste(Image.fromarray(view(d['sq'],m)).resize((448,384),0),(k*460,400))
        if d['page'] is not None: w.paste(Image.fromarray(view(d['sq'],d['page'])).resize((448,384),0),(k*460,800))
        s=np.zeros(672,bool)
        for name,L,e,c in d['parts']: s[c]=1
        print('\n'.join(''.join('.#'[int(v)] for v in r) for r in s.reshape(24,28)[:12]))
    print('changed cells',tot); w.save('squares.png')
