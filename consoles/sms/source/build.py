# build.py sms|gg : all pictures of the game out of the Dreamcast master, cut into banks of 16 KB (pics.bin) and what the program has to know about them (data.h)
import sys,re,os,numpy as np,pickle
from bg import *; import bg
from dcart import cap,on
from ramp import console,tame
import road as rd, multiprocessing as MP
GG=sys.argv[1]=='gg'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
w,h=(168,144) if GG else (256,192); OX,OY=(5,3) if GG else (0,0); U=w/256; UY=h/192; bg.RATE=RATE=15 if GG else 16; K=dict(NOBITS=1,**(dict(NORAY=1) if bg.CLEAN else {})); SM=bg.CLEAN
def paint(v,**k):
    if not SM: return v
    o=console(v,**k)
    return tame(o) if GG else o
def paint_c(c): c=np.array(c)/3; return tame(c) if GG else c
def outline(raw,v): # a black line round what stands before the sky, but not round the whiskers
    a=(np.abs(raw-raw[:,:,2:3])[...,:3].max(-1)>.02); S=lambda q,f: f.reduce([np.roll(np.roll(q,y,1),x,2) for y in (-1,0,1) for x in (-1,0,1)]); b=S(S(a,np.logical_and),np.logical_or); e=b.copy()
    for ax in (1,2): e|=np.roll(b,1,ax)|np.roll(b,-1,ax)
    v[e&~a]=0; return v
PG=(1.05,.95,1.1) if SM else (); EV=4; END=440
FONT=np.array([[int(x) for x in l.split(',')] for l in re.findall(r'\{([\d,]+)\}',open(os.path.dirname(rd.dcart.HOST)+'/source/font.h').read())]) if os.path.exists(os.path.dirname(rd.dcart.HOST)+'/source/font.h') else np.array([[int(x) for x in l.split(',')] for l in re.findall(r'\{([\d,]+)\}',open('font.h').read())])
def snap(c): n=15 if GG else 3; return np.round(np.array(c)*n)/n
GOLD,ORANGE,BONE,ROSE,GREY,DARK=[snap(np.array([(c>>16)&255,(c>>8)&255,c&255])/255) for c in (0xffd850,0xff6a18,0xf0e4c8,0xe0708c,0xb0a4b0,0x000000)]
if not GG: GOLD,ORANGE,BONE,ROSE,GREY=[np.array(x)/3 for x in ((3,3,1),(3,1,0),(3,3,2),(3,1,2),(2,2,2))]
def glyph(c,s=1):
    a=np.array([[r>>i&1 for i in range(7)] for r in FONT[ord(c)-32]],bool); return a.repeat(s,0).repeat(s,1)
def text(v,x,y,t,c,s=1,step=7,c2=None,mark=None):
    for i,ch in enumerate(t):
        g=glyph(ch,s); X=x+i*step*s
        for k,yy in enumerate(range(y,y+12*s)):
            r=g[k]; col=np.array(c if c2 is None or k<7*s else c2,np.float32); n=min(7*s,v.shape[2]-X); v[:,yy,X:X+n][:,r[:n]]=col
            if mark is not None and r.any(): mark[yy,X:X+n]|=True
def bar(v): # the small bar at the top right, as far as the scene is
    n=len(v); x0,x1,y0=round(500*w/640),round(616*w/640),round(26*h/480)
    for f in range(n): v[f,y0:y0+4,x0:x1]=np.array([.08,.03,.06]); v[f,y0+1:y0+3,x0+1:x0+1+round((x1-x0-2)*min(1,(f*4+4)/600))]=GOLD
def figure(v,fw,fh,sm=2.): # v: n,h,w,4: cuts it out where its middle is. Gives the pictures and the left upper corner each step
    from scipy.ndimage import gaussian_filter1d
    n=len(v); al=v[...,3]>.45; ys,xs=np.arange(h),np.arange(w); c=np.full((n,2),np.nan)
    for i in range(n):
        if al[i].any(): r=np.where(al[i].any(1))[0]; k=np.where(al[i].any(0))[0]; c[i]=((k[0]+k[-1]+1)/2,(r[0]+r[-1]+1)/2)
    ok=~np.isnan(c[:,0]); see=ok.copy()
    for a in (0,1): c[:,a]=np.interp(np.arange(n),np.where(ok)[0],c[ok,a]); c[:,a]=gaussian_filter1d(c[:,a],sm/2,mode='nearest')
    o=np.round(c-np.array([fw,fh])/2).astype(int); P=np.pad(v,((0,0),(fh,fh),(fw,fw),(0,0))); f=np.stack([P[i,o[i,1]+fh:o[i,1]+2*fh,o[i,0]+fw:o[i,0]+2*fw] for i in range(n)]); f=np.concatenate([paint(grade(f,*PG),soft=False),f[...,3:]],3)
    t=np.arange(4*n)/4; pos=np.stack([np.interp(t,np.arange(n),o[:,a]) for a in (0,1)],1).round().astype(int); return f,pos,see
def camera(i): # how far the pictures move to the right, 0 to 7, each step, like the camera of the master, and how much of it is far away
    T=np.arange(600)/60; s=lambda x: np.sin(x*2*np.pi)
    c,far=[(3+s(T*.05)*3,.35),(s(T*.13)*1.2,.15),(-.8+s(T*.06)*2.4,.35),(s(T*.08)*4,.25)][i]; c=(c.max()-c)/(c.max()-c.min()); return np.round(c*7).astype(int),far
def kittens(v,t): # a dark line round each, else they are lost before the stage
    a=t[...,3]>.45; g=a.copy(); g[:,1:]|=a[:,:-1]; g[:,:-1]|=a[:,1:]; g[:,:,1:]|=a[:,:,:-1]; g[:,:,:-1]|=a[:,:,1:]; v=v.copy(); v[g]=0; c=grade(t,1.45,.8,1.3); v[a]=c[a]; return v
def scene(i):
    n=150; A=dict(split=[120,96,128,144][i]); low=None; force=None; figs=[]; pos=[]; shape=None; smooth=None; see=None; tcam=dict(TCAM=5)
    if i==0: v=cap(0,0,596,4,w,h,LAYERS=0x1003e,NOMIST=1,LIDS=1,**tcam,**K,**(dict(TRAV=5) if bg.CLEAN else {})); mv=395 if not GG else 378; front=[(1,2/3,2/3)]
    if i==1:
        p=cap(1,300,300,1,w,h,LAYERS=0x6,TRAV=5,NOSHADOW=1,**tcam,**K); m=cap(1,0,596,4,w,h,LAYERS=0x10010,LIDS=1,NOSHADOW=1,**tcam,**K); t=cap(1,0,596,4,w,h,LAYERS=8,ONLY0=140,NOSHADOW=1,**tcam,**K); v=on(on(p,t),m); mv=150 if not GG else 200; front=[(1,1/3,1/3)]
        far=(t[...,3]>.4).any(0).reshape(h//8,8,w//8,8).any((1,3)).reshape(-1); force=far&(np.arange(w*h//64)//(w//8)>=A['split']*h//192//8)
        s=round(A['split']*UY)//8*8; ix,pals,_=rd.road(w,h,s,GG); q=np.zeros((h,w),np.uint8); q[s:]=ix; low=(q,pals); shape=rd.SHAPE
        for k in range(4):
            fw,fh=[(48,48),(32,32),(24,32),(16,16)][k] if not GG else [(32,48),(24,32),(16,16),(16,16)][k]; f=cap(1,0,596,4,w,h,LAYERS=8,ONLY0=101+k*8,ONLY1=106+k*8,NOSHADOW=1,**tcam,**K); figs.append(figure(f,fw,fh))
    if i==2: v=cap(2,0,596,4,w,h,LAYERS=0x10016,NOSMOKE=1,RAYT=4,**tcam,**K); mv=190 if not GG else 300; front=[(1,1,2/3)]; smooth=None if bg.CLEAN else curtains; f=cap(2,0,596,4,w,h,LAYERS=8,NOSHADOW=1,**tcam,**K); figs.append(figure(f,40 if not GG else 32,64 if not GG else 48))
    if i==3:
        v=cap(3,0,596,4,w,h,LAYERS=0x100de,RAYT=4,**tcam,**K); v=grade(v,1.02,1.,1.25)
        for L,g_ in ((0x40,(1.2,.85,1.3)),(0x80,(1.35,.8,1.2) if not SM else (1.05,.95,1.1))): t=cap(3,0,596,4,w,h,LAYERS=L,NOSHADOW=1,**tcam,**K); a=t[...,3]>.45; v[a]=grade(t,*g_)[a] # the band, the candles and the audience stay before the beams
        t=cap(3,0,596,4,w,h,LAYERS=0x20,NOSHADOW=1,**tcam,**K); v=kittens(v,t) if not bg.CLEAN else on(v,np.concatenate([grade(t,1.5,.85,1.1),(t[...,3:]>.45)],-1))[...,:3]; mv=280 if not GG else 300; front=[(1,2/3,0)]
    sp=round(A['split']*UY)//8*8; 
    if SM and i==2: # the folds of the curtains hang straight, the audience sits outside the light
        v=v.copy(); v[...,:3]=np.clip(v[...,:3]*1.25,0,1); t=cap(2,0,596,4,w,h,LAYERS=0x10010,NOSMOKE=1,NOSHADOW=1,**tcam,**K); a=t[...,3]>.45; v[a]=t[a]
    PINKS=[(.13,'000'),(.30,'100'),(.42,'201'),(.70,'211'),(.80,'311'),(9,'322')]; sc=[dict(dark=.24,neutral=.35,purple=[(.10,'000'),(.34,'101'),(.46,'201'),(.70,'211'),(.90,'311'),(9,'322')],cream=[(.17,'000'),(.40,'111'),(.66,'222'),(9,'332')]),dict(pink=[(.13,'000'),(.30,'100'),(.42,'201'),(.66,'211'),(.96,'311'),(9,'322')],cream=[(.17,'000'),(.40,'211'),(.70,'321'),(9,'332')]),dict(soft=False,dark=.13,purple=[(.18,'000'),(.36,'100'),(.60,'211'),(9,'311')],pink=[(.16,'000'),(.36,'100'),(.66,'211'),(.84,'311'),(9,'322')],cream=[(.17,'000'),(.36,'100'),(.52,'211'),(.80,'321'),(9,'322')]),dict(soft=False,dark=.2,neutral=.35,purple=[(.10,'000'),(.46,'101'),(.66,'211'),(.86,'311'),(9,'322')],pink=[(.13,'000'),(.36,'100'),(.68,'211'),(.86,'311'),(9,'322')],cream=[(.17,'000'),(.34,'100'),(.60,'211'),(.80,'321'),(9,'322')])][i]
    if SM and i==3: # the light beams beside the stage are weaker, else 16 colours can't show what stands behind them
        s0=grade(cap(3,0,596,4,w,h,LAYERS=0xde,RAYT=4,**tcam,**K),1.02,1.,1.25); k=np.full((h,w),.45,np.float32); k[round(60*UY):round(140*UY),round(78*U):round(182*U)]=1; k[:round(52*UY)]=.8; b=v-s0; b[np.abs(b)<.004]=0; v=np.where((b.max(-1)>0)[...,None],s0+b*k[None,...,None],v)
    raw=v; v=paint(grade(v,*PG),**sc) if i!=3 else paint(v,**sc)
    if SM and i==0: t=cap(0,0,596,4,w,h,LAYERS=0x20,TRAV=5,NOSHADOW=1,**tcam,**K); a=t[...,3]>.45; a&=(np.abs(t[...,:3]-raw[...,:3]).max(-1)<.2); v[a]=paint(grade(raw,*PG),dark=.10,neutral=.42)[a]
    if SM and i==1: a=m[...,3]>.45; v[a]=paint(grade(raw,*PG),soft=False,dark=.4,neutral=.35,pink=[(.17,'000'),(.44,'100'),(.70,'211'),(.80,'311'),(9,'322')])[a]
    if SM and i==2:
        t=cap(2,0,596,4,w,h,LAYERS=4,NOSHADOW=1,**tcam,**K); a=(t[...,3]>.45)&(cap(2,0,596,4,w,h,LAYERS=0x10,NOSHADOW=1,**tcam,**K)[...,3]<.45); v[a]=paint(grade(t,1.35,.8,1.),neutral=.45,soft=False)[a]
        for x0,x1 in ((0,round(52*U)),(round(200*U),w)):
            f=np.array([int(q) for q in ('1122233221122332112223322112233221122233211223322112'+'12233211'*2)[:x1-x0]]); a_=np.zeros((x1-x0,3),np.float32); a_[:,0]=f/3; v[:,round(28*UY):round(122*UY),x0:x1]=np.round(a_*(13 if GG else 15))/15
    bar(v)
    if figs: # the colours in front have to fit the figures too: a few are kept for them
        px=np.concatenate([f[0][::10][f[0][::10][...,3]>.5][:,:3] for f in figs]); front=front+[GOLD]+list(choose(px,[0,10,8,11][i],GG,fixed=front+[GOLD]))[2:]
    else: front=front+[GOLD]
    force=np.zeros(w*h//64,bool) if force is None else force; q_=np.zeros((h,w),bool); q_[round(26*h/480):round(26*h/480)+4,round(500*w/640):round(616*w/640)]=1; alw=q_.reshape(h//8,8,w//8,8).any((1,3)).reshape(-1); force=force|alw
    ns=sum(f[0].shape[1]*f[0].shape[2]//64 for f in figs); first=END-ns
    B=Behind('ABCD'[i],v,sp,first,GG,front=front,maxmove=mv,force=force,always=alw,lowq=low,smooth=smooth,figs=[f[0] for f in figs],shape=shape,first=first,one=bg.CLEAN and i in (0,2),must=[tuple(paint_c((0,2,1)))] if SM and i==3 else ())
    # strips: one row of 8 by 16 squares of a figure
    cam,far=camera(i); strips=[]; info=[]
    def shift(y,c): return c if y>=h else int(c*far) if y<sp else int(c*(far+(1-far)*(y-sp)/(h-sp)))
    for (f,ps,seen),(k0,any_) in zip(figs,B.fig):
        rows,un=any_.shape[1:]
        for r in range(rows):
            R=[]
            for t in range(600):
                g=min(149,(t+7)//4); m=any_[g,r]|any_[max(0,g-1),r]; x=ps[t,0]+shift(ps[t,1]+f.shape[1],cam[t])+OX*8; y=ps[t,1]+16*r+OY*8-1; bits=0
                for u in range(un):
                    if m[u] and 0<=x+u*8<=248 and seen[min(149,t//4)] and -16<y<OY*8+h: bits|=128>>u
                R.append((x&255,y&255,bits))
            strips.append(R); info.append((k0-256+r*un*2,un))
    if i==2: # the eyes that fly out of the mouth
        def pt(x,y,z): # a point of the room on the screen, camera as in the master at T=5
            T=5; s=lambda a: np.sin(a*2*np.pi); cx,cy,cz=-.8+s(T*.06)*2.4,4.7+s(T*.09)*.5,-11.2; ya,pi=(.006-s(T*.06)*.02)*2*np.pi,.008*2*np.pi; X,Y,Z=x-cx,y-cy,z-cz; X,Z=X*np.cos(ya)-Z*np.sin(ya),X*np.sin(ya)+Z*np.cos(ya); Y,Z=Y*np.cos(pi)+Z*np.sin(pi),Z*np.cos(pi)-Y*np.sin(pi); return 320+X*451/Z,240-Y*451/Z,451/Z
        for k in range(14):
            R=[]
            for t in range(600):
                T=t/60; a=T*.5+k/14; a-=int(a); s=lambda q: np.sin(q*2*np.pi); X,Y,z=pt(7.6-a*9+s(k*.37)*3,4.6+a*5+s(k*.7+T*.2),5-a*4); x,y=round(X*w/640)-4,round(Y*h/480)-4; ok=((3.3<T<5) or T>9.2) and 8<=x<w-8 and 0<=y<h-16 and a<.93; big=(.12+a*.16)*z*w/640>=4; R.append(((x+OX*8-8*big)&255,(y+OY*8-1)&255,(64 if big else 128) if ok else 0))
            strips.append(R); info.append((444-256,2))
    return dict(B=B,cam=cam,far=far,split=sp,strips=strips,info=info,front=front)
LOGO='''
..................#.....#.................
..................##...##.................
#####.............###.###...............##.....
##.##.............#######...............##.....
##.##.##.##.##.##.#######..####..##.##..##.##..
#####.##.##.####..##.#.##.....##.####...####...
##....##.##.##....##...##..#####.##.....###....
##....##.##.##....##...##.##..##.##.....####...
##....##.##.##....##...##.##..##.##.....##.##..
##.....####.##....##...##..#####.##.....##.##..'''.split()
LOGO=[r.ljust(46,'.')[:45] for r in LOGO] # drawn by hand, the M has ears
def page(k): # 4 the title, 5 the mouth
    n=60 if k==4 else 46; raw=cap(k,0,n*4-4,4,w,h,**(dict(NOTEXT=1) if k==4 else {})); raw=np.concatenate([__import__('scipy.ndimage',fromlist=['x']).uniform_filter(raw[...,:3],(0,9,9,0)),raw[...,3:]],-1) if bg.CLEAN and k==5 else raw; v=paint(grade(raw,*PG),soft=k==4,**(dict(orange=[(.13,'000'),(.27,'100'),(.44,'210'),(.86,'310'),(9,'320')]) if k==4 else {})); v=outline(raw,v) if bg.CLEAN and k==4 else v; mk=np.zeros((h,w),bool); c=lambda t,s=1: round(w/2-len(t)*3.5*s)
    if GG: c=lambda t,s=1: round(w/2+4-len(t)*3.5*s)
    if k==4:
        y=6 if GG else 8; L=np.array([[ch=='#' for ch in r] for r in LOGO]).repeat(2,0).repeat(2,1); H,W=L.shape; x=(w-W)//2+(4 if GG else 0); y0=y-3
        for dx,dy,k_ in ((1,1,0),(0,0,1)):
            for r in range(H): v[:,y0+dy+r,x+dx:x+dx+W][:,L[r]]=DARK if not k_ else GOLD if r<H*.62 else ORANGE
        mk[y0:y0+H+1,x:x+W+1]=1
        text(v,c('EMULATION BENCHMARKS'),y+24,'EMULATION BENCHMARKS',BONE,mark=mk); name='GAME GEAR' if GG else 'MASTER SYSTEM'; b=h-(34 if GG else 35)
        if GG: text(v,w-12-63+8,h-12,name,BONE,mark=mk); name=''
        for t,yy,col in ((name,b,BONE),('YOU ARE BEING MEASURED',b+11,ROSE)): text(v,c(t)+1,yy+1,t,DARK,mark=mk); text(v,c(t),yy,t,col,mark=mk)
        text(v,20 if not GG else 12,h-12,'VERSION 3',GREY,mark=mk); front=[GOLD,ORANGE,BONE,ROSE,GREY]; mv=260
    else: front=[BONE,GOLD,ROSE,GREY]; mv=200
    f=mk.reshape(h//8,8,w//8,8).any((1,3)).reshape(-1)
    plan=None
    if k==5: plan=letters(); f|=plan['cell']>=0; see=np.where(plan['cell']>=0,0,1.)
    B=Behind('TR'[k-4],v,h,END-(len(plan['tiles']) if plan else 0),GG,front=front,maxmove=mv,skip=(plan["cell"]>=0) if plan else None,force=f if f.any() else None,see=see if k==5 else None,first=256)
    if plan: c=plan['cell']; m=c>=0; at=B.used; B.nt[m]=c[m]+at|0x800; B.extra=plan['tiles']; B.at=at; B.plan=plan
    return dict(B=B)
def letters(): # the board with the numbers: letters stand in squares of 8, lines 12 points apart, so every second line stands half in one row and half in the next
    W=20 if GG else 27; R=17 if GG else 20; x0,y0=(1 if GG else 3),(1 if GG else 2); tiles=[np.zeros((8,8),np.uint8)]; key={tiles[0].tobytes():0}; cell=np.full((h//8,w//8),-1); I=dict(B=1,G=2,R=3,g=4); dyn={}
    def add(t):
        b=t.tobytes()
        if b not in key: key[b]=len(tiles); tiles.append(t.copy())
        return key[b]
    pic=np.zeros((R*8,W*8),np.uint8)
    def put(x,y,t,c):
        for i,ch in enumerate(t): g=glyph(ch)[2:10]; pic[y:y+8,(x+i)*8:(x+i)*8+7][g[:,:7]]=I[c]
    T=[]; NM=['FLIGHT','RACE','CROWD','BATTLE']; L=lambda k: 12*k+4
    if GG: head,cols='SCENE   FPS  LOWEST',(10,17)
    else: head,cols='SCENE    GAME FPS  LOWEST',(15,23)
    m=lambda t: (W-len(t))//2
    if GG: lines=[('G',m('YOU HAVE BEEN'),0,'YOU HAVE BEEN'),('G',m('MEASURED'),1,'MEASURED'),('g',1,2,'SCENE     FPS  LOW')]+[('B',1,3+i,NM[i]) for i in range(4)]+[('G',m('THAT IS'),7,'THAT IS'),('G',m('ALL OF YOU.'),8,'ALL OF YOU.'),('g',1,9,'CHECK')]; fps,low,chk=(10,3),(18,3),(11,9); tot=None
    else: lines=[('G',m('YOU HAVE BEEN MEASURED'),0,'YOU HAVE BEEN MEASURED'),('g',1,2,head)]+[('B',1,3+i,NM[i]) for i in range(4)]+[('G',m('THAT IS ALL OF YOU.'),7,'THAT IS ALL OF YOU.'),('g',1,8,'FULL SPEED'),('g',18,8,'SECONDS'),('g',1,9,'SAME RUN CHECK'),('g',1,11,'PurMark MASTER SYSTEM V 3')]; fps,low,chk=(17,3),(25,3),(17,9); tot=(17,8)
    for c,x,k,t in lines: put(x,L(k),t,c)
    # what the program writes: number of the square for each sign and height
    dy=[]
    for name,c,signs in (('G','G','0123456789.'),('B','B','0123456789ABCDEF.'),('O','R' if 0 else 'G','ASITHOULDBEN')):
        for odd in (0,1):
            t=[]
            for ch in ' '+signs:
                a=np.zeros((16,8),np.uint8); g=glyph(ch)[2:10]; o=4 if odd else 0; a[o:o+8,:7][g]=I[c]; t.append((add(a[:8]),add(a[8:])))
            dy.append((name+str(odd),' '+signs,t))
    for r in range(R):
        for q in range(W): cell[y0+r,x0+q]=add(pic[r*8:r*8+8,q*8:q*8+8])
    # a frame round it, 1 point
    return dict(tiles=tiles,cell=cell.reshape(-1),dy=dy,x0=x0+OX,y0=y0+OY,fps=fps,low=low,chk=chk,tot=tot,W=W)
def colours(p):
    p=np.vstack([p,np.zeros((16-len(p),3))])
    if GG: v=np.round(p*15).astype(int); return b''.join(bytes([r|g<<4,b]) for r,g,b in v)
    v=np.round(p*3).astype(int); return bytes(int(r|g<<2|b<<4) for r,g,b in v)
def plate(S):
    B=S['B']; t=bytearray(448*32); a=b''.join(code(x) for x in B.tiles); t[:len(a)]=a
    if hasattr(B,'extra'): a=b''.join(code(x) for x in B.extra); t[B.at*32:B.at*32+len(a)]=a
    if B.fig: k=B.fig[0][0]*32; a=b''.join(code(x) for x in B.figtiles); t[k:k+len(a)]=a
    for k,p in enumerate(SMALL): t[(440+k)*32:(441+k)*32]=code(p) if S.get('small',1) else t[(440+k)*32:(441+k)*32]
    n=np.zeros((24,32),int); n[OY:OY+h//8,OX:OX+w//8]=B.nt.reshape(h//8,w//8)
    if GG: n[OY:OY+h//8,OX-1]=n[OY:OY+h//8,OX]
    o=bytes(t)+n.astype('<u2').tobytes(); p=colours(B.pals[0])+colours(B.pals[1] if np.ndim(B.pals[1])==2 else B.pals[1][0])+colours(B.pals[2]); o+=p+bytes(96-len(p))
    if S.get('phases') is not None: o+=b''.join(colours(x) for x in S['phases'])
    assert len(o)<=16384; return o+bytes(16384-len(o))
def small(): # two sizes of dust, colour 1, and two eyes: white 2.. taken from the colours in front
    Z=np.zeros((8,16,8),np.uint8); Z[0][2:5,3:4]=1; Z[0][3,2:5]=1; Z[2][3,3]=1; Z[2][3,4]=1; return [Z[i][j*8:j*8+8] for i in (0,2) for j in (0,1)]
def eyes(pal): # needs a light and a dark number
    L=lab(pal[1:]); li,da=1+int(L[:,0].argmax()),1+int(L[:,0].argmin()); o=[]
    for t in ('...... .###.. #####. ##@@#. ##@@#. .###..','..####.. .######. ######## ###@@### ###@@### ######## .######. ..####..'):
        a=np.zeros((16,8),np.uint8)
        for y,r in enumerate(t.split()):
            for x,q in enumerate(r.ljust(8,'.')): a[y,x]={'.':0,'#':li,'@':da}[q]
        o+=[a[:8],a[8:]]
    return o
def film(S,n):
    B=S['B']; per=16384//(RATE*34); o=b''
    for f in range(0,n,per):
        b=b''
        for t in range(f,min(n,f+per)):
            u=B.up[t]; b+=b''.join(int(k*32|0x4000).to_bytes(2,'little') for k,_ in u)+b''.join(code(x) for _,x in u)
        o+=b+bytes(16384-len(b))
    return o,per
def one(k):
    import contextlib,io
    f=io.StringIO()
    with contextlib.redirect_stdout(f): S=scene(k) if k<4 else page(k)
    return S,f.getvalue()
if __name__=='__main__':
    which=[int(c) for c in sys.argv[2]] if len(sys.argv)>2 else range(6)
    # RACE hands its colours over as 8 sets; the squares behind use the first
    with MP.Pool(4) as p: R=p.map(one,which,chunksize=1)
    for _,s in R: print(s,end='')
    pickle.dump({k:r[0] for k,r in zip(which,R)},open(f'{OUT}/all.pkl','wb'))
