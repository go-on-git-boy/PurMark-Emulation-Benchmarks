"""scenes.py: draws the title cat and the four scenes, with everything that moves in them -> show.pkl.
Canvas: 200 by 224 points; its corner lies at 28,24 of the chip. One can see 192 by 216 of it, from 2,4 on."""

from fit import *; from colours import A; from render import raw,B,G_,K0,shot,HERE,W as VW,HH as VH
import pickle; from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
W,H=200,224
def pad(a): return np.pad(a,((4,4),(2,6)),mode='edge')
def bgmap(im,n): return pad(cls(im,A[n]))
def actmap(im,n): return np.pad(cls(im,A[n]),((4,4),(2,6)),constant_values=255)
def boxof(m): q=np.argwhere(m!=255); return (*q.min(0),*(q.max(0)+1)) if len(q)>12 else None
def pieces(m,n,w=None,least=9): # a figure as shapes, places counted from its box (made even)
    y0,x0,y1,x1=boxof(m); y0&=~1; x0&=~1; T=np.full((H,W),255,np.uint8); T[16:16+y1-y0,16:16+x1-x0]=m[y0:y1,x0:x1]; S=fit(T,n,squares=False,least=least)[1]
    ox=min(s[0] for s in S); oy=min(s[1] for s in S); return [[s[0]-ox,s[1]-oy,s[2],s[3]] for s in S],(x0+ox-16,y0+oy-16),((x0+x1)//2-(x0+ox-16),y1-(y0+oy-16))
TS=list(range(0,636,6)) # 106 moments of a scene
def every(f):
    with ThreadPoolExecutor(4) as ex: return list(ex.map(f,TS))
def path(boxes,foot=True): # where the middle of the foot of a figure is, at each moment
    P=[]; last=None
    for b in boxes: 
        if b: last=((b[1]+b[3])//2,b[2])
        P.append((last,bool(b)))
    f=next(p for p,_ in P if p); return [(p or f,v) for p,v in P]
def smooth(P,n=2): # calmer paths
    a=np.array([p for p,_ in P],float); k=np.pad(a,((n,n),(0,0)),mode='edge'); return [((x,y),v) for (x,y),(_,v) in zip(sum(k[i:i+len(a)] for i in range(2*n+1))/(2*n+1),P)]
def group(name,frames,P,pick,count=None):
    """frames: [(pieces,(footx,footy))], P: path of the foot, pick: frame of each moment. Corner of the figure on the chip for each moment (0: not there)"""
    n=max(len(f[0]) for f in frames); X=[];Y=[];F=[]
    for i,((x,y),v) in enumerate(P):
        k=pick(i); fx,fy=frames[k][1]; a=int(round((x-fx)/2))*2+28; b=int(round((y-fy)/2))*2+22
        if not v or a<10 or a>226 or b>240: a=0; b=0
        X.append(a); Y.append(max(0,b)); F.append(k)
    return dict(name=name,n=n,frames=[f[0] for f in frames],X=X,Y=Y,F=F)
def flight():
    T=bgmap(raw(0,120,B(1,2,3,4)|G_,NOTUBE=1,**K0),'sky'); w=np.ones((H,W)); w[95:135,138:170]=2.5; w[:60]=.7; w[60:125,:138]=.6
    c=actmap(raw(0,300,B(5),HOLD=1,LOOPK=2,CT=1),'chain'); c[:4]=c[4]; cw=np.ones((H,W)); cw[80:118,44:84]=2; cw[150:,60:140]*=.8; hid=c!=255; w[hid]=.25
    b,s,_=fit(T,45,w,least=16); q=fit(c,60,cw,squares=False)[1]
    c=actmap(raw(0,480,B(5),HOLD=1,LOOPK=2,CT=1),'chain'); c[:4]=c[4]; q2=fit(c,60,np.ones((H,W)),squares=False)[1]; return dict(name='FLIGHT',B=b,S=s,chain=q,chain2=q2,groups=[])
def race():
    T=bgmap(raw(1,60,B(1,2,3,4)|G_,GT=2,LOOPK=3,CT=1,ST=120,SHAKE=.3,CAR=99,ET=2),'race'); w=np.ones((H,W)); w[45:80,80:105]=2; w[110:,60:145]=.4
    b,s,_=fit(T,58,w,least=16); G=[]
    for c,ts,n in((3,(150,),4),(2,(150,480),8),(1,(150,480),9),(0,(150,390),13)):
        R=every(lambda t:actmap(raw(1,t,B(3),EYES=0,CT=1,CAR=c),'trucks')); P=smooth(path([boxof(r) for r in R]),1)
        fr=[(lambda o:(o[0],o[2]))(pieces(actmap(raw(1,t,B(3),EYES=0,CT=1,CAR=c),'trucks'),n)) for t in ts]
        G.append(group('car%d'%c,fr,P,lambda i:min(range(len(ts)),key=lambda k:abs(ts[k]-TS[i]))))
    return dict(name='RACE',B=b,S=s,groups=G)
def crowd():
    T=bgmap(raw(2,60,B(1,4)|G_,CT=1,MICOFF=1),'crowd'); T[170:]=1; w=np.ones((H,W)); w[:,85:115]=.6
    b,s,_=fit(T,46,w,least=16); G=[]
    f=[pieces(actmap(raw(2,t,B(2),CT=1),'cat'),11) for t in (60,300,540)]; R=every(lambda t:actmap(raw(2,t,B(2),CT=1),'cat')); P=path([boxof(r) for r in R])
    G.append(group('cat',[(o[0],o[2]) for o in f],P,lambda i:(0,1,0,2)[i//2%4]))
    f=[pieces(actmap(raw(2,t,B(3),CT=1),'ear'),7) for t in (440,460,520)]; R=every(lambda t:actmap(raw(2,t,B(3),CT=1),'ear')); P=path([boxof(r) for r in R])
    G.append(group('ear',[(o[0],o[2]) for o in f],P,lambda i:2 if TS[i]>465 else i//2%2))
    return dict(name='CROWD',B=b,S=s,groups=G)
def battle():
    T=bgmap(raw(3,300,B(1,2,3,4,6,7)|G_,CT=1),'battle'); T[:14]=1; w=np.ones((H,W)); w[76:112,54:148]=4; w[112:164,46:152]=2; w[180:]=.8; e=np.zeros((H,W),bool); e[38:168,:49]=1; e[38:172,149:]=1; T[e&(T!=13)]=1; T[e&(T==0)]=1; w[e]=.45
    q=T[158:]; q[np.isin(q,(15,8,11,12))]=13; CA=[(4,164),(30,162),(60,166),(90,168),(122,172),(156,174),(190,172)]
    SP=[(x,y) for x in(-8,14,34,150,172) for y in(52,90,128)]
    T[30:62][np.isin(T[30:62],(15,14))]=0; T[34:52]=0; q=T[116:166,46:152]; q[np.isin(q,(0,1,2,14,15,3,10,4))&~((np.arange(46,152)>90)&(np.arange(46,152)<106))]=8; T[196:]=1; T[36:52,:49]=0; T[36:52,149:]=0; b,s,_=fit(T,45,w,least=10); G=[]
    for k in range(7):
        R=every(lambda t:actmap(raw(3,t,B(5),CT=1,KIT=k),'kittens')); bx=[boxof(r) for r in R]; i0=[i for i,q in enumerate(bx) if q and q[1]>4 and q[3]<194 and q[2]-q[0]>14]
        i=min(i0,key=lambda i:abs(TS[i]-330)); o=pieces(R[i],3,least=6); P=smooth(path(bx),1); G.append(group('kitten%d'%k,[(o[0],o[2])],P,lambda i:0))
    return dict(name='BATTLE',B=b,S=s,groups=G,speakers=SP,candles=CA)
def title():
    im=shot(4,120,VW,VH,-1,shadow=0,INK=99,VX=20,VY=70,VW=600,VH=450); T=bgmap(im,'title'); w=np.ones((H,W)); T[:34]=0; T[167:]=0; w[90:106,56:130]=3; w[112:128,80:100]=2
    b,s,_=fit(T,70,w,least=5); return dict(name='TITLE',B=b,S=s,groups=[])
def run(f): return f()
def tiles(sc): return {s[3].tobytes() for s in sc['S']+sc.get('chain',[])+[s for g in sc['groups'] for f in g['frames'] for s in f]}
def still(sc,i):
    c=draw(sc['B'],sc['S']+sc.get('chain',[]))
    for g in sc['groups']:
        if g['X'][i]: c=draw(None,[[g['X'][i]-28+s[0],g['Y'][i]-22+s[1],s[2],s[3]] for s in g['frames'][g['F'][i]]],c)
    return c[4:220,2:194]
if __name__=='__main__':
    import os; F=(title,flight,race,crowd,battle); O=pickle.load(open(HERE+'/show.pkl','rb')) if os.environ.get('ONLY') else [None]*5; I=[i for i,f in enumerate(F) if f.__name__ in os.environ.get('ONLY','title flight race crowd battle')]
    with ProcessPoolExecutor(4) as ex: [O.__setitem__(i,o) for i,o in zip(I,ex.map(run,[F[i] for i in I]))]
    for o in O: print(o['name'],'shapes',len(o['S'])+len(o.get('chain',[]))+sum(g['n'] for g in o['groups']),'patterns',len(tiles(o)),[(g['name'],[len(f) for f in g['frames']]) for g in o['groups']])
    pickle.dump(O,open(HERE+'/show.pkl','wb'))
    V=lambda a:PAL[a]
    Image.fromarray(np.vstack([np.hstack([V(still(o,20)) for o in O]),np.hstack([V(still(o,80)) for o in O])])).resize((1920,864),0).save(HERE+'/show.png')
