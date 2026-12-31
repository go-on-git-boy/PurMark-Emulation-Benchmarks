"""pic.py: the scenes in 32 by 16 signs of 2 by 2 squares: every sign has one of 8 colors, and each of its squares is that color or black"""
import os,pickle,numpy as np; from flat import flat; from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
W,Y,C,G,M,R,B,K,O=range(9); COL=np.array([0,1,2,3,4,5,6,8]); CODE=[4,1,5,0,6,3,2,0,7] # the chip's numbers
PAL=np.array([[0xbf,0xc8,0xad],[0xc1,0xe5,0],[0x41,0xaf,0x71],[0x30,0xd2,0],[0xc8,0x4e,0xf0],[0x9a,0x32,0x36],[0x4c,0x3a,0xb4],[0x26,0x30,0x16],[0xd4,0x7f,0]],np.uint8)
# how bad it is to show color b (across) where a belongs
#               W Y C  G M  R  B  K  O
DM=np.array([[0,5,5,8,7,10,10,9,7],[5,0,8,7,9,9,10,9,4],[5,8,0,5,9,10,7,8,10],[8,6,5,0,10,10,9,7,9],[7,9,9,10,0,5,5,7,8],[10,9,10,10,5,0,7,5,4],[10,10,8,9,5,6,0,3,10],[9,10,9,9,8,5,4,0,9],[7,4,10,9,8,4,10,8,0]],np.float32)
MOST=int(os.environ.get('MOST','46'))
TH=[float(x) for x in os.environ.get('TH','3.7,3.7,2.2,3.7').split(',')]
def orange(k,im,s): # what was yellow for want of an orange
    r=im.astype(int); q=(k==Y)&(r[...,1]<175); k=np.where(q,O,k)
    if s==0: k=np.array([W,Y,C,G,R,O,B,K,Y])[k]
    if s==2: # the wall in the dark: every other square
        n=(np.mgrid[:192,:128][0]//6+np.mgrid[:192,:128][1]//2)%2==0; q=(k==K)&(r[...,0]-r[...,2]>30)&(r[...,1]<50)&(r[...,1]>14)&(np.mgrid[:192,:128][0]<130); k=np.array([W,Y,C,G,R,O,B,K,O])[k]; k[q&n]=O
    return k
ET=(2,4.4,6.8,8.2); BL=[(150,420),(559,),(),(90,330)]
CAT="""
..kkwwwwkk..
..kwwwwwwk..
..wwwwwwww..
..wwkkkkww..
..kwwkkwwk..
..kkwwwwkk..
....kkkkwk..
....kkkkwk..
..wwkkkkww..
..wwwwwwww..
..wwwwwwww..
..kwwwwwwk..
...kwwwwk.kw
...kwwwwk.wk
...kwwwwkwk.
...kwwwwkkk.
...kwkkwk...
...kwkkwk...""".split()
GUITAR=["....wk...."]*10+"""
rrkkwkkkrr
rrrkwkkrrr
krrrrrrrrk
krrrrrrrrk
kkrrrrrrkk
kkrrkkrrkk
krrrrrrrrk
krrrrrrrrk""".split()
VOICE=np.load(os.path.dirname(os.path.abspath(__file__))+'/voice.npy')
def drawn(k,s,t):
    """too small for the big squares, so drawn anew: the singer with the microphone, and the guitar"""
    n=t//6
    if s==2:
        c=list(CAT)
        if not VOICE[2+n]: c[4]='..kwwwwwwk..'
        if n//4&1: c[12]=c[13]='...kwwwwk...'; c[14]='...kwwwwkwkw'; c[15]='...kwwwwkkwk'
        Y0,X0=6,28
    elif s==3: c=GUITAR; Y0,X0=6,28
    else: return k
    for y,l in enumerate(c):
        for x,ch in enumerate(l):
            v={'w':W,'k':K,'r':R}.get(ch,O if s==2 else None)
            if v is not None: k[(Y0+y)*6:(Y0+y)*6+6,(X0+x)*2:(X0+x)*2+2]=v
    return k
def eyes(k,im,s,t,med):
    """the eyes on the screens, drawn anew: too small to survive otherwise. Black ring, white, green with the pupil at the side they look to"""
    def put(y,x,c):
        if (np.abs(im[y*6:y*6+6,x*2:x*2+2].astype(int)-med[y*6:y*6+6,x*2:x*2+2]).sum(-1)<40).mean()>.5 or s in (0,1): k[y*6:y*6+6,x*2:x*2+2]=c
    g=[0,1,2,3,3,2,1,0][t//75]&1; shut=any(a<=t<a+12 for a in BL[s])
    if s<2:
        X,Y0,x0,x1,y1=((50,16,46,55,20),(30,8,26,33,11))[s]
        for y in range(Y0-2,Y0+3 if s else Y0+4):
            for x in range(x0,x1): put(y,x,W)
        for x in range(X-1,X+3): put(Y0-1,x,W if shut else K); put(Y0+2,x,W if shut else K)
        for y in (Y0,Y0+1):
            put(y,X-2,K); put(y,X+3,K); put(y,X-1,W); put(y,X+2,W)
            for x in (X,X+1): put(y,x,G if x-X!=g else K)
        if shut:
            for x in range(X-2,X+4): put(Y0,x,W); put(Y0+1,x,K)
    if s==3:
        for X in (20,28,38,46):
            for y in (14,15):
                for x in range(X-2,X+4): put(y,x,W if x<X or x>X+1 else K if shut or x-X==g else G)
    return k
def cost(im,s,t,med):
    im=im[8:200]; k=drawn(eyes(orange(flat8(im,s),im,s),im,s,t,med[8:200]),s,t); w=np.where(k==G,1.6,1.)[...,None]; return (DM[k]*w).reshape(32,6,64,2,9).sum((1,3))
def flat8(im,s):
    f=np.zeros((208,128,3),np.uint8); f[8:200]=im; return flat(f,s)[8:200]
BITS=np.array([[(v>>k)&1 for k in (3,2,1,0)] for v in range(16)])
def solve(E,lam):
    """the signs of all pictures: what is seen wrong + lam for every bit that it takes in the cartridge"""
    F=[]; last=np.zeros(512,int); IX=np.arange(9); lam0=lam
    for n,e in enumerate(E):
        q=e.reshape(16,2,32,2,9).transpose(0,2,1,3,4).reshape(512,4,9); a=q.transpose(0,2,1); bl=q[:,None,:,7]; on=a<bl; t=np.minimum(a,bl).sum(2); m=(on*np.array([8,4,2,1])).sum(2); m[:,7]=0; val=np.where(m>0,IX*16+m,0)
        T=np.where(BITS[None,None]>0,a[:,:,None],bl[:,:,None]).sum(3); v=last.copy(); prev=0; best=t.min(1); lm=lam*.5 if n==0 else lam; old=last
        for k in np.flatnonzero(T[np.arange(512),last>>4,last&15]>best+3*lm):
            c=t[k]+15*lm; i=int(c.argmin()); b=float(c[i]); w=int(val[k,i])
            for p,h in ((v[k-1] if k else 0,8),(v[k-32] if k>31 else 0,9.2),(last[k+1] if k<511 else 0,9.2),(last[k+32] if k<480 else 0,10.5),(prev,11)):
                x=T[k,p>>4,p&15]+h*lm
                if x<b: b=x; w=int(p)
            if T[k,last[k]>>4,last[k]&15]>b: 
                if w!=last[k]: v[k]=w; prev=w
        if n and (v!=old).sum()>MOST:
            ch=np.flatnonzero(v!=old); gain=T[ch,old[ch]>>4,old[ch]&15]-T[ch,v[ch]>>4,v[ch]&15]; o=ch[np.argsort(gain)][:len(ch)-MOST]; v[o]=old[o]
        F.append(v); last=v
    return F
def view(v):
    c,m=v>>4,v&15; b=(m[:,None]>>np.array([3,2,1,0]))&1; o=np.where(b[...,None]>0,PAL[c][:,None],PAL[K]).reshape(16,32,2,2,3).transpose(0,2,1,3,4).reshape(32,64,3); return np.repeat(np.repeat(o,12,0),8,1)
def scene(a): s,Q=a; med=np.median(Q[::3],0); return solve([cost(r,s,i*6,med) for i,r in enumerate(Q)],TH[s])
def size(L):
    from collections import Counter; A=Counter(); SK=Counter(); D=[]
    for l in L:
        for a,b in zip(l,l[1:]): i=np.flatnonzero(a!=b); g=np.diff(np.concatenate([[-1],i])); D.append((g,b[i],(a^b)[i])); A.update(b[i].tolist()); SK.update(g.tolist())
    H=lambda c:-sum(v*np.log2(v/sum(c.values())) for v in c.values())/8; X=Counter(int(x) for d in D for x in d[2]); R=Counter(len(d[0]) for d in D)
    print('changes',sum(A.values()),'entropy: sign',round(H(A)),'xor',round(H(X)),'skip',round(H(SK)),'count',round(H(R)),'signs',len(A),len(X))
if __name__=='__main__':
    from PIL import Image; Z=np.load('rgb.npz'); RR=[Z[k] for k in Z]
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(scene,[(s,RR[s]) for s in range(4)]))
    for s,l in enumerate(L): d=[int((a!=b).sum()) for a,b in zip(l,l[1:])]; print(s,len(l),'changes',sum(d),'most',max(d),'signs',len(np.unique(np.concatenate(l))))
    pickle.dump(L,open('film.pkl','wb'))
    size(L); Image.fromarray(np.vstack([np.hstack([view(l[i]) for l in L]) for i in (15,50,85)]+[np.hstack([np.asarray(Image.fromarray(r[27][8:200]).resize((512,384))) for r in RR])])).save('look.png')
