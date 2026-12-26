"""film.py : the four scenes as the Intellivision gets them. A scene is a standing picture, signs in it that change by themselves (anim), and a film of pictures of the figure's cells with 7 figures that fill the lines with colour"""
from pal import *; from layer import *; from master import shot; import bg,sys,pickle; from bg import *
from concurrent.futures import ProcessPoolExecutor
B=lambda *a:sum(1<<i for i in a)
DD=((LAB[:,None]-LAB)**2).sum(2).astype(np.float32); PEN=np.zeros(16,np.float32); PEN[[TN,BR,VI,CY,LG,DG,PK]]=1500; PEN[[BL]]=800; DD+=PEN; DD[np.arange(16),np.arange(16)]=0
FL=float(__import__("os").environ.get("FL","138"))
A=dict(CT=1,NOBITS=1,THIN=.5,shadow=0)
def idx(a,sc,flat=False,**k):
    """figure picture -> colours, 255 where nothing is"""
    im=a[...,:3].astype(float); c=cost(im,sc,**k); 
    if flat: # cats in one colour each
        m=im.mean(2); s=im.max(2)-im.min(2); g=(s<70)&(m>38); c[...,GR]+=np.where(g&(m>FL),6000,0); c[...,WH]+=np.where(g&(m<=FL),6000,0); c[...,TN]+=3000; c[...,YE]+=3500; c[...,PU]+=4000; c[...,PK]+=4000
    r=c.argmin(2); return np.where(a[...,3]>127,r,255)
def clean(t,n=5):
    """little lonely spots go"""
    from collections import deque; t=t.copy(); H,W=t.shape; seen=np.zeros((H,W),bool)
    for y in range(H):
        for x in range(W):
            if seen[y,x] or t[y,x]==255: continue
            q=deque([(y,x)]); seen[y,x]=1; L=[]; nb={}
            while q:
                a,b=q.popleft(); L.append((a,b))
                for c,d in ((a+1,b),(a-1,b),(a,b+1),(a,b-1))+(((a+1,b+1),(a-1,b-1),(a+1,b-1),(a-1,b+1)) if t[y,x]==K else ()):
                    if 0<=c<H and 0<=d<W:
                        if t[c,d]==t[y,x]:
                            if not seen[c,d]: seen[c,d]=1; q.append((c,d))
                        else: nb[t[c,d]]=nb.get(t[c,d],0)+1
            if len(L)<n and nb:
                v=max(nb,key=nb.get)
                for a,b in L: t[a,b]=v
    return t
def comp(o,t): return np.where(t==255,o,t)
def picture(T,base,K,nm,SOFT=1e9,minus=1500,W=None):
    """-> cells that differ from the standing picture: {cell:(pattern,fg,bg)}, figures"""
    D=DD[T].copy(); q=(T==K_)&(base!=T); y,x=np.where(q); D[y,x,base[y,x]]=SOFT
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)):
        n=T[np.clip(y+dy,0,95),np.clip(x+dx,0,159)]; D[y,x,n]=np.minimum(D[y,x,n],SOFT)
    if W is not None: D*=W[...,None]
    C=split(D); t=split(T[...,None])[...,0]; g=split(base[...,None])[...,0]; m=(t!=g).any(1)
    if not m.any(): return {},[]
    Z=np.zeros_like(C); Z[m]=C[m]; Z=Z.reshape(12,20,8,8,16).transpose(0,2,1,3,4).reshape(96,160,16); s=solve(Z,K=K,nm=nm,rounds=4,it=8,minus=minus); cells={}
    for i in np.where(m)[0]: cells[int(i)]=(s['P'][s['a'][i]].tobytes(),int(s['f'][i]),int(s['b'][i]))
    return cells,[(int(x),int(y),sx,sy,c,np.pad(b,((0,16-len(b)),(0,0))).tobytes()) for x,y,sx,sy,c,b in s['M']]
def standing(o):
    """a picture without figures, each cell with its best two colours"""
    C=split(DD[o]); P,_,f,b=best2(C,C); r=[]
    for i in range(240):
        p=P[i]; 
        if not p.any(): r.append((bytes(64),0,int(b[i]))); continue
        if p.all() : r.append((bytes(64),0,int(f[i]))); continue
        if f[i]<8 and b[i]<8 and f[i]>b[i]: r.append(((1-p).astype(np.uint8).tobytes(),int(b[i]),int(f[i]))) # one way round, so that equal ones are found
        else: r.append((p.tobytes(),int(f[i]),int(b[i])))
    return r
def anim(L):
    """standing pictures of all phases -> classes: cells with the same patterns in every phase share a sign"""
    S=[standing(o) for o in L]; cl={}; cells=[]; bad=0
    for i in range(240):
        key=tuple(s[i][0] for s in S); cs=[(s[i][1],s[i][2]) for s in S]; 
        u=[c for k,c in zip(key,cs) if k!=bytes(64)]; c=max(set(u),key=u.count) if u else cs[0]; bad+=len(set(u))>1
        if u:
            key=list(key)
            for q in range(len(S)):
                if S[q][i][0]==bytes(64) and cs[q][1]!=c[1]: key[q]=bytes([1])*64 if cs[q][1]==c[0] else key[q]
            key=tuple(key)
        cells.append((cl.setdefault(key,len(cl)),)+c)
    return cells,list(cl),bad
FP={0:8,1:10}; K_=0; SOFT=float(__import__('os').environ.get('SOFT','250'))
def label(q): # groups of points, on a grid of 8 by 8
    g=q.reshape(48,8,80,8).any((1,3)); o=np.zeros(g.shape,int); n=0
    for y,x in zip(*np.where(g)):
        if o[y,x]: continue
        n+=1; st=[(y,x)]; o[y,x]=n
        while st:
            a,b=st.pop()
            for c in range(max(0,a-1),min(48,a+2)):
                for d in range(max(0,b-1),min(80,b+2)):
                    if g[c,d] and not o[c,d]: o[c,d]=n; st.append((c,d))
    return np.repeat(np.repeat(o,8,0),8,1),n
def eyes(t,f,**e):
    a=shot(0,t,640,384,B(1,5),HOLD=1,LOOPK=2,**{k:v for k,v in A.items() if k!='THIN'},**e); r,g,b=[a[...,i].astype(int) for i in range(3)]; q=(a[...,3]>127)&(a[...,:3].min(2)>215); L,n=label(q); W=np.ones((96,160),np.float32); f=f.copy()
    for i in range(1,n+1):
        m=q&(L==i); 
        if m.sum()<3: continue
        y,x=np.where(m); w=5; cx,cy=int(x.mean()/4),int(y.mean()/4); h=1
        for dy in range(-1,h+1):
            for dx in range(-(w//2),w//2+1):
                u,v=cy+dy,cx+dx
                if 0<=u<96 and 0<=v<160 and f[u,v]!=255: f[u,v]=K_ if dy in(-1,h) or abs(dx)==(0) or (abs(dx)==w//2 and dy in(-1,h)) else WH; W[u,v]=5 if dy not in(-1,h) else 2
    return f,W
def flight(t): 
    f=clean(idx(shot(0,t,160,96,B(1,5),HOLD=1,LOOPK=2,**A),0,flat=True),9); f,W=eyes(t,f); base=bg.flight(0); return picture(comp(base,f),base,27,5,2500,W=W)
def cars(t):
    """the cars in one colour each: bodies, bumpers, wheels, and a dark line round everything"""
    a=shot(1,t,640,384,B(3),EYES=0,**{k:v for k,v in A.items() if k!='THIN'}); r,g,b=[a[...,i].astype(int) for i in range(3)]; al=a[...,3]>127; hi=a[...,:3].max(2).astype(int); sat=hi-a[...,:3].min(2)
    c=np.full(r.shape,OR); c[(g>150)&(r>200)&(b<110)&(g>r*.66)]=YE; c[g>r+20]=GN; c[(sat<45)&(hi>120)]=GR; c[hi<85]=K; fr=lambda m:m.reshape(96,4,160,4).mean((1,3))
    W=np.stack([fr(al&(c==k))*w for k,w in ((OR,1),(RD,.8),(YE,1.1),(GN,1.1),(GR,1.2),(K,.9))]); F=fr(al)>.5; o=np.where(F,np.array([OR,RD,YE,GN,GR,K])[W.argmax(0)],255); n=np.zeros_like(F)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): n|=np.roll(np.roll(F,dy,0),dx,1)
    o[n&~F]=K; o=clean(o,4)
    return o
def race(t): base=bg.race(0,marks=0); return picture(comp(base,cars(t)),base,24,5,1500)
# the cat that carries the microphone, drawn again point by point: places, turn and mouth are measured in the Dreamcast's own figure
fr=lambda m:m.reshape(96,4,160,4).mean((1,3))
def mic(t):
    a=shot(2,t,640,384,B(2),**{k:v for k,v in A.items() if k!='THIN'}); r,g,b=[a[...,i].astype(int) for i in range(3)]; al=a[...,3]>127; o=np.full((96,160),255)
    F=fr(al)>.45; red=fr(al&(r>g+45)&(r>b+25)&(g<150)); ye=fr(al&(r>170)&(g>130)&(b<110)); dk=fr(al&(a[...,:3].max(2)<45)); y,x=np.where(F); top=y.min(); w=F.sum(1); ball=F.copy(); ball[top+13:]=0; by,bx=np.where(ball); cx=int(round(bx.mean())); cy=top+6
    o[F]=GR; o[(dk>.55)&F&~ball]=K; q=ball&(((np.arange(160)-cx)[None]%5==2)|((np.arange(96)-cy)[:,None]%4==2)); o[q]=K; o[ball&(ye>.2)]=YE
    m=red>.3; m[top+15:]=0; o[m&F]=RD; my,mx=np.where(m&F)
    if len(mx)>5: yy,xx=int(round(my.mean())),int(round(mx.mean())); h=my.max()-my.min(); [o.__setitem__((yy+j,slice(xx-2+abs(j),xx+3-abs(j))),K) for j in range(-1 if h>4 else 0,2 if h>4 else 1)]
    e=red>.35; e[:top+15]=0; e[top+27:]=0; ey,ex=np.where(e&F)
    if len(ex): o[e&F]=RD; X_,Y_=int(round(np.where(F[top+20:top+26,:cx+7])[1].mean())),int(round(ey.min()))+4; o[Y_,X_-4:X_-1]=K; o[Y_,X_+1:X_+4]=K; o[Y_+2,X_]=RD; o[Y_+3,X_-2:X_+3]=K
    n=np.zeros_like(F)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): n|=np.roll(np.roll(F,dy,0),dx,1)
    o[n&~F]=K; o[64:]=np.where(o[64:]==K,255,o[64:]); return o
def crowd(t): base=bg.crowd(); return picture(comp(base,mic(t)),base,29,4,2500)
def band(t): return clean(idx(shot(3,t,160,96,B(6),**A),3),3)
def stagepic():
    """guitar on its coffin and the candles, on the console's own squares"""
    o=bg.battle(); 
    o[16:32,80:88]=K; o[18:29,81:87]=RD; o[20:29,83:85]=K; o[30:58,80:88]=K; o[32:56,82]=GR; o[32:56,85]=GR; o[35:56:5,81:87]=GR
    yy,xx=np.mgrid[48:72,64:104]; c=np.abs(xx-83.5); d=yy-48; g=(c<4+d*.55)&(c<12)&(d<17)&~((d>10)&(c<(d-10)*2)); 
    for y0 in range(48,72,8):
        for x0 in range(64,104,8):
            q=g[y0-48:y0-40,x0-64:x0-56]; z=o[y0:y0+8,x0:x0+8]
            if q.any() and x0!=80: z[:]=np.where(q,RD,PU)
            elif x0==80 and y0<64: z[:]=np.where((xx[y0-48:y0-40,16:24]>81)&(xx[y0-48:y0-40,16:24]<86)&(yy[y0-48:y0-40,16:24]<62),K,RD)
    o[72:80,64:96]=OR; o[72:74,64:96]=K; o[72:80,64]=K; o[72:80,95]=K # the coffin
    c=art(CANDLE,WH,RD)
    for x in (0,16,48,104,128,152): o[72:80,x:x+8]=c
    return o
CANDLE="........ .##..##. .##..##. .##..##. .##..##. .##..##. ######## ........"
def stage(_): return picture(stagepic(),bg.battle(),19,0)
NECK="........ ........ ........ ##...... .##..... ..##.... ...##... ....##..",".....##. ......## .......# ........ ........ ........ ........ ........"
FACE="..####.. .######. .#.##.#. .######. .##..##. ..####.. ...##... ........"; AXE="..####.. .######. ##.####. ####.##. .######. .##..### .##...#. .##..##."
LONG="..####.. .######. .##..##. ##....## ##.##.## ##....## .#....#. ........"; SING="..####.. .######. .##..##. .#.##.#. .##..##. .######. .##..##. .#....#."; BODY="#.####.. ######.. ..###### ..####.# ..####.# ..#..#.. ..#..#.. .##..##."
def players(t):
    """the four who play, 8 or 16 points wide, on the console's squares. The heads go up and down, the arms with them"""
    base=stagepic(); o=base.copy(); n=(t-60)//15; h=(0,1,2,1)[n]; g=(0,1,0,1)[n]
    def cell(a,x,y,f,b,dy=0): q=art(a,1,0); q=np.roll(q,dy,0); q[:dy]=0; o[y:y+8,x:x+8]=np.where(q==1,f,b)
    for x,c in ((32,WH),(112,YE)): cell(NECK[0],x,56,RD,K,g); cell(NECK[1],x,64,RD,K,g); cell(FACE,x+8,56,c,K,h); cell(AXE,x+8,64,RD,K,g)
    cell(LONG,48,56,YE,PU,2-h); cell(AXE,48,64,RD,PU,1-g); cell(SING,104,56,K,PU,h); cell(BODY[::-1] if g else BODY,104,64,K,PU) if 0 else cell(BODY,104,64,K,PU,g)
    return picture(o,base,28,0)
def sprite(a,w,h,col,sx=2,sy=1,rows=8,near=None):
    """one figure in one colour, a grid of 8 by rows points, middle at the middle"""
    c=a[...,3]>127; y,x=np.where(c); cx,cy=(x.min()+x.max()+1)//2,(y.min()+y.max()+1)//2; o=np.zeros((rows,8),np.uint8); lum=a[...,:3].mean(2)
    for j in range(rows):
        for i in range(8):
            X0=cx-4*sx+i*sx; Y0=cy-rows*sy//2+j*sy; q=c[max(0,Y0):Y0+sy,max(0,X0):X0+sx]; l=lum[max(0,Y0):Y0+sy,max(0,X0):X0+sx]; o[j,i]=q.size>0 and (q&(l>30)).mean()>=.5
    return o,cx,cy
def title(_):
    """the cat with the tape, in one orange"""
    from PIL import Image; q=Image.fromarray(shot(4,120,640,384)[...,:3]).resize((592,344)); a=np.zeros((384,640,3),int); a[2:346,26:618]=np.asarray(q); r,g,b=a[...,0],a[...,1],a[...,2]; hi=a.max(2); fr=lambda m:m.reshape(96,4,160,4).mean((1,3)); o=np.full((96,160),K); body=(r>85)&(r>b*1.7)&(g>b*1.05); tape=(r>200)&(g>150)&(b<120); pink=(r>150)&(b>70)&(g<r*.62)
    B_=fr(body|tape|pink)>.5; B_[:24]=0; B_[72:]=0; B_[:,:46]=0; B_[:,112:]=0; o[B_]=OR; T=fr(tape)>.4; T[48:]=0; o[T&B_]=YE; o[(fr(pink)>.45)&B_]=RD
    for y in range(57,66): # the whiskers are figures of their own
        l,r_=[int(np.where(o[q]!=K)[0][i]) for q in (56,66) for i in (0,-1)][::2],[int(np.where(o[q]!=K)[0][i]) for q in (56,66) for i in (0,-1)][1::2]; u=(y-56)/10; u=u*u; x0=int(l[0]+(l[1]-l[0])*u); x1=int(r_[0]+(r_[1]-r_[0])*u); z=o[y,x0:x1+1]; z[z==K]=OR; o[y,:x0]=K; o[y,x1+1:]=K
    return o
def titlecells(o,k=20,nm=2,w=1.5): W=np.ones((96,160),np.float32); W[(o==K)|(o==RD)]=w; W[:24]=1; return picture(o,np.full((96,160),K),k,nm,2500,W=W)
def logo():
    a=shot(4,120,320,192)[...,:3]; return a
def job(q): r=globals()[q[0]](q[1]); return titlecells(r) if q[0]=='title' else r
def draw(cells,film,M=None,pal=STIC):
    """what the console shows"""
    P=np.zeros((240,64),np.uint8); f=np.zeros(240,int); b=np.zeros(240,int)
    for i,(p,a,c) in enumerate(cells): P[i]=np.frombuffer(p,np.uint8); f[i]=a; b[i]=c
    for i,(p,a,c) in film.items(): P[i]=np.frombuffer(p,np.uint8); f[i]=a; b[i]=c
    BB=unsplit(P); mm=mobmap([(x,y,sx,sy,c,np.frombuffer(q,np.uint8).reshape(16,8)) for x,y,sx,sy,c,q in M or []]); return pal[np.where(BB==1,unsplit(np.repeat(f[:,None],64,1)),np.where(mm>=0,mm,unsplit(np.repeat(b[:,None],64,1))))]
if __name__=='__main__':
    import re; T=open(bg.__file__.replace('intv/bg.py','render/build/jokes.h')).read(); w=[int(x) for x in re.findall(r'\d+',T[T.index('WIDE_OPEN'):].split('{')[1].split('}')[0])]
    key=lambda t:(min(3,w[min(299,t//2)]*4//256),t//150); mics={}; mt=[]
    for t in range(0,600,6):
        k=key(t); mics.setdefault(k,t); mt.append(mics[k])
    J=[('title',0)]+[('flight',t) for t in range(0,600,10)]+[('race',t) for t in range(0,600,10)]+[('crowd',t) for t in sorted(set(mt))]+[('stage',0)]+[('players',t) for t in (60,75,90,105)]
    with ProcessPoolExecutor(4) as ex: R=dict(zip(J,ex.map(job,J)))
    pickle.dump((R,mt),open('pictures.pkl','wb')); pats={x[0] for c,m in R.values() for x in c.values()}|{m[5][i:i+64] for c,M in R.values() for m in M for i in (0,64)}
    print(len(J),'pictures',len(pats),'patterns',sum(len(c) for c,m in R.values()),'cells')
