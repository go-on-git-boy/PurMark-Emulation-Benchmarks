"""pic.py: the scenes in 32 by 50 squares. A square is a figure's (one color for eight squares of a row) or the ground's (two colors a row, chosen for 16 columns by 10 bands)"""
import os,pickle,numpy as np; from flat import flat; from fit import DM; from cells import C8; from concurrent.futures import ProcessPoolExecutor
N=int(os.environ.get('N','27')); FROM=[int(x) for x in os.environ.get('FROM','0,0,72,0').split(',')]; EV=[int(x) for x in os.environ.get('EV','1,1,1,1').split(',')]
MOST=int(os.environ.get('MOST','16')); TV=float(os.environ.get('TV','25')); TH=[float(x) for x in os.environ.get('TH','38,45,28,40').split(',')]
EYES=[[(25,25,3),(26,25,3)],[],[],[(20,10,3),(20,13,3),(20,17,3),(20,21,3)]] # row, column, color: the eyes on the screens
def cost(im,s):
    k=flat(im,s)[4:204].copy(); w=np.where(k==3,1.5,1.)
    if s==1: k[:72][k[:72]==5]=0 # the gate and the sign are white
    for y,x,c in EYES[s]: k[y*4:y*4+4,x*4:x*4+4]=c; w[y*4:y*4+4,x*4:x*4+4]=3
    if s==1: # the eye sits in the middle of the sign, which moves
        c=np.flatnonzero((k[44:66]==0).sum(0)>14); c=c[c<c[0]+20]; x=int(c.mean())//4; k[48:56,x*4:x*4+4]=7; w[48:56,x*4:x*4+4]=3
    w=w[...,None]; return (DM[k]*w).reshape(50,4,32,4,8).sum((1,3)) # row, column, color
FIG=float(os.environ.get('FIG','1.5')); SIDE=float(os.environ.get('SIDE','4')) # the ground's second color is also the border
def fitrow(E,g):
    """E: pictures,32,8. g: 16 bits -> best cost, ground colors, the 4 figure colors"""
    gg=np.repeat(g,2); best=None; e=E.reshape(len(E),4,8,8); r=np.zeros((8,8)); S={}
    for G in range(8):
        for B in range(8):
            b=np.where(gg,E[...,G],E[...,B]).reshape(len(E),4,8); c=np.minimum(e+FIG,b[...,None]).sum((0,2)); j=c.argmin(1); t=c.min(1).sum()+SIDE*(E[:,0,B]+E[:,31,B]).sum(); 
            if best is None or t<best[0]-1e-6: best=(t,G,B,j)
    return best
def scene(a):
    s,R=a; return solve(np.stack([cost(r,s) for r in R]),TH[s])
def solve(E,th):
    K=E[::max(1,len(E)//6)]; P=[]; GR=[]
    med=E.sum(0) # 50,32,8
    for b in range(10):
        q=K[:,b*5:b*5+5]; # start: the two most wanted colors of the band
        c=med[b*5:b*5+5].reshape(5,16,2,8).sum((0,2)); o=c.argmin(1); u,n=np.unique(o,return_counts=True); g=o==u[n.argsort()[0]] if len(u)>1 else np.zeros(16,bool); g[0]=g[15]=False
        def tot(g): r=[fitrow(q[:,y],g) for y in range(5)]; return sum(x[0] for x in r),r
        T,r=tot(g)
        for it in range(2):
            ch=0
            for i in range(1,15): # the outer columns show the color of the border
                h=g.copy(); h[i]^=1; t2,r2=tot(h)
                if t2<T-1: T,r,g,ch=t2,r2,h,1
            if not ch: break
        GR.append(g); P+=[(x[1],x[2],x[3]) for x in r]
    O=[]; last=None
    for e in E:
        o=np.zeros((50,4),np.uint8)
        for mul in (1,1.4,2,3,5,8):
         for y in range(50):
            G,B,S=P[y]; gg=np.repeat(GR[y//5],2); b=np.where(gg,e[y,:,G],e[y,:,B]); f=e[y,np.arange(32),np.repeat(S,8)]
            for k in range(4):
                bb,ff=b[k*8:k*8+8],f[k*8:k*8+8]; bit=ff+FIG<bb; v=int(np.packbits(bit)[0])
                if last is not None:
                    l=last[y,k]; lb=np.unpackbits(np.array([l],np.uint8))>0; c0=np.where(lb,ff,bb).sum(); c1=np.where(bit,ff,bb).sum()
                    if c0-c1<=th*mul: v=int(l)
                elif y:
                    l=o[y-1,k]; lb=np.unpackbits(np.array([l],np.uint8))>0; c0=np.where(lb,ff,bb).sum(); c1=np.where(bit,ff,bb).sum()
                    if c0-c1<=TV: v=int(l) # as the row above: packs better
                o[y,k]=v
         if last is None or (o!=last).sum()<=MOST: break
        O.append(o); last=o
    P=[[p[0],p[1],list(p[2])] for p in P]; U=np.stack(O)
    for y in range(1,50): # what nobody sees gets the color of the row above
        for k in range(4):
            if not U[:,y,k].any(): P[y][2][k]=P[y-1][2][k]
        if not GR[y//5].any(): P[y][0]=P[y-1][0]
    return dict(P=P,G=GR,O=O)
def view(L,i):
    r=np.zeros((50,32),int)
    for y in range(50):
        G,B,S=L['P'][y]; b=np.where(np.repeat(L['G'][y//5],2),G,B); m=np.unpackbits(L['O'][i][y])>0; r[y]=np.where(m,np.repeat(S,8),b)
    return C8[r]
def pages():
    """the title with its cat and the result page; the program writes the words"""
    W,Y,C,G,M,R,B,K=range(8); col={'o':Y,'r':R,'w':W,'k':K,'g':G,'.':B}; o=[]
    for t,words in ((1,((0,Y),(32,W),(38,W),(45,M))),(0,((0,W),(6,W),(12,W),(18,W),(25,Y),(32,Y),(38,G),(45,C)))):
        q=np.full((50,32),B if t else K)
        if t:
            for r,l in enumerate(open('title.txt').read().split()): q[7+r,10:22]=[col[c] for c in l]
        L=solve(DM[q][None]*16,0)
        for y,c in words:
            for i in range(y,y+5): L['P'][i]=(q[i,0],q[i,0],[c]*4)
        for y in range(50): # empty rows: as the row above, that packs better
            if len(set(q[y]))==1: L['O'][0][y]=0; L['P'][y]=(q[y,0],q[y,0],L['P'][y][2] if any(a<=y<a+5 for a,_ in words) else L['P'][y-1][2] if y else [W]*4)
        o.append(L)
    return o
if __name__=='__main__':
    from PIL import Image
    Z=np.load('rgb.npz'); R=[Z[k] for k in Z]
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(scene,[(s,R[s][FROM[s]:FROM[s]+N*EV[s]:EV[s]]) for s in range(4)]))
    for s,l in enumerate(L): d=[int((l['O'][i]!=l['O'][i-1]).sum()) for i in range(1,N)]; print(s,'changes',sum(d),'most',max(d))
    pickle.dump(L,open('film.pkl','wb')); Q=pages(); pickle.dump(Q,open('pages.pkl','wb'))
    Image.fromarray(np.vstack([np.hstack([view(l,i) for l in L]) for i in (4,N-4)]+[np.hstack([view(l,0) for l in Q*2])])).resize((1200,1350),0).save('look.png')
