"""figs78.py : the figures. Every figure has, for every step, a picture (key), and where its anchor stands. Pictures come from the Dreamcast source"""
import sys,os,subprocess; os.environ['PLAIN']='1'; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np; from master import shot,HERE; from functools import lru_cache
VX,VY,VW,VH=-160,-240,960,960; W2,H2=240,448 # a view with room around the screen: 160 by 224 points begin at 40,112
CT=1
def marks(scene,n=600,**env):
    e=dict(os.environ,W='8',H='8',OVER='1',SAY='1',LAYERS='0',CT=str(CT),NOSHADOW='1',**{k:str(v) for k,v in env.items()})
    r=subprocess.run([HERE+'/render/host',str(scene),'0',str(n-1),'1'],env=e,stdout=subprocess.DEVNULL,stderr=-1).stderr.decode().split('\n'); o=[{} for _ in range(n)]; t=-1; last=None
    F={0:'e',1:'k',2:'m',3:'e'}[scene]
    for l in r:
        if not l: continue
        c,_,i,k,id_,x,y,s=l.split(); key=(c,int(i),int(k))
        if t<0 or key in o[t]: t+=1
        o[t][key]=(float(x)/4,float(y)*224/480,float(s)/4,int(id_))
    assert t==n-1,(t,n); return o
@lru_cache(None)
def pic(scene,step,layers,env=()): # whole figure, with room around, cover in the 4th number
    return shot(scene,step,W2,H2,layers,shadow=0,over=3,THIN=.4,VX=VX,VY=VY,VW=VW,VH=VH,CT=CT,NOBITS=1,**dict(env)).astype(float)
class Fig:
    """tl: for every step None or (key,x,y); src[key]=(picture h,w,4 , anchor in it x,y)"""
    def __init__(f,name,group,cut=110): f.name,f.group,f.cut=name,group,cut; f.tl=[None]*600; f.src={}
def bucket(v,r): return int(np.floor(np.log(max(v,1e-3))/np.log(r)))
def flight():
    """the chain of cats. Every figure is cut into rows of 16 lines that change to the next size one after the other, so that there is never a second whole cat in the memory"""
    M=marks(0); order=[]; ROWS=range(-7,13)
    def at(t,i): return M[t].get(('c',i,0))
    for id_ in range(8):
        for what in ('neck','head'):
            rows={j:Fig(f'{what}{id_}.{j}',('chain',id_),105) for j in ROWS}; own=id_ if what=='head' else id_-1; who=[None]*600
            for t in range(600):
                h=[(k[1],v) for k,v in M[t].items() if k[0]=='c' and v[3]==own and not(what=='neck' and k[1]>=5)]
                if h and h[0][1][2]>=4: who[t]=h[0]
            for j in ROWS:
                f=rows[j]; ph=(j*3%8)*5+id_*13; t=0
                while t<600:
                    if who[t] is None: t+=1; continue
                    q=(t+ph)//40; e=t
                    while e+1<600 and who[e+1] and (e+1+ph)//40==q: e+=1
                    tm=(t+e)//2//5*5; tm=max(t,tm); i,v=who[tm]
                    if what=='head': p=pic(0,tm,HL,(('HEAD',i),('NECKP',99))+HK)
                    else: p=neck(tm,i)
                    ax,ay=v[0]+40,v[1]+112; y0=int(round(ay))+16*j; r=np.zeros((16,W2,4)); lo,hi=max(0,y0),min(H2,y0+16)
                    if hi>lo: r[lo-y0:hi-y0]=p[lo:hi]
                    if (r[...,3]>f.cut).sum()>=16:
                        f.src[(t,)]=(r,ax,-16*j)
                        for u in range(t,e+1): f.tl[u]=((t,),who[u][1][0],who[u][1][1])
                    t=e+1
                if f.src: order.append(f)
    return order
HL=1<<5|1<<1; HK=(('HOLD',1),('LOOPK',2)) # the hills in front hide what is behind them
@lru_cache(None)
def neck(tm,i):
    a=pic(0,tm,HL,(('HEAD',i),('NECKP',i))+HK); b=pic(0,tm,HL,(('HEAD',i),('NECKP',99))+HK); n=pic(0,tm,HL,(('HEAD',99),('NECKP',i))+HK); m=(np.abs(a-b).sum(2)>24)&(n[...,3]>100); p=a.copy(); p[...,3]=np.where(m,255,0); return p
def race():
    M=marks(1); out=[]
    for i in range(5,-1,-1):
        for k in range(4 if i<3 else 1): # the three stacks far away are one picture each
            f=Fig(f'car{i}{k}',('car',(i+k)%3)); 
            for t in range(600):
                v=M[t].get(('k',i,k))
                if not v: continue
                b=bucket(v[2],1.09 if i<2 else 1.12); key=(i,k,b) if i<3 else (i,k,t//60)
                if key not in f.src:
                    p=pic(1,t,1<<3,(('CAR',i),('LEVEL',k if i<3 else -1),('EYES',0))); f.src[key]=(p,v[0]+40,v[1]+112)
                f.tl[t]=(key,v[0],v[1])
            if f.src: out.append(f)
    g=Fig('gate',('gate',0))
    for t in range(600):
        v=M[t].get(('g',0,0)); key=(bucket(v[2],1.08),(t//24)%2)
        if key not in g.src: g.src[key]=(pic(1,t,1<<4,(('EYES',0),)),v[0]+40,v[1]+112)
        g.tl[t]=(key,v[0],v[1])
    return [g]+out
def crowd():
    M=marks(2); out=[]; f=Fig('mic',('mic',0)); l=Fig('laughter',('laugh',0))
    import re; T=open(HERE+'/render/build/jokes.h').read(); w=[int(x) for x in re.findall(r'\d+',T[T.index('WIDE_OPEN'):].split('{')[1].split('}')[0])]
    for t in range(600):
        v=M[t][('m',1,0)]; key=(min(3,w[min(299,t//2)]*4//256),t//150)
        if key not in f.src: f.src[key]=(pic(2,t,1<<2,(('MICONLY',1),)),v[0]+40,v[1]+112)
        f.tl[t]=(key,v[0],v[1])
        v=M[t][('l',0,0)]
        if v[0]>185: continue
        key=(0,int((t*1.6/60*8)%8)) if t<480 else (1,int(t*2.3/60*2*4)%4)
        if key not in l.src: l.src[key]=(pic(2,t,1<<3),v[0]+40,v[1]+112)
        l.tl[t]=(key,v[0],v[1])
    return [f,l]
def battle():
    M=marks(3); out=[]
    z={i:np.mean([M[t][('t',i,0)][2] for t in range(600)]) for i in range(7)}
    for i in sorted(range(7),key=lambda i:z[i]):
        f=Fig(f'kitten{i}',('kitten',i),90)
        for t in range(600):
            v=M[t][('t',i,0)]; key=(i,(t+i*9)//60)
            if key not in f.src: u=min(599,t+30); v2=M[u][('t',i,0)]; f.src[key]=(pic(3,u,1<<5,(('KIT',i),)),v2[0]+40,v2[1]+112)
            f.tl[t]=(key,v[0],v[1])
        out.append(f)
    return out,M
