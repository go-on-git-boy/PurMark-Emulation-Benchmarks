# art.py: PurMark's scenes in lines, in the Dreamcast picture's own 640 by 480 points (x right, y down).
# static: lines that stand still. actors: a small shape drawn at a place and size that come from a list, one entry for every
# `step` pictures; the list repeats. Every place and movement follows the Dreamcast version's scenes.h.
from math import sin,cos,tan,atan,pi,sqrt
TAU=2*pi
def S(t): return sin(TAU*t)                    # the Dreamcast's fsin: one period is 1
def C(t): return cos(TAU*t)
def line(*p): return [list(p)]
def poly(*p,close=True): p=list(p); return [p+[p[0]]] if close else [p]
def ell(x,y,rx,ry,n=8,a0=0.0,a1=1.0): return [[(x+rx*C(a0+(a1-a0)*i/n),y+ry*S(a0+(a1-a0)*i/n)) for i in range(n+1)]]
def rect(x0,y0,x1,y1): return poly((x0,y0),(x1,y0),(x1,y1),(x0,y1))
def mirror(pl,cx=0): return [[(2*cx-x,y) for x,y in p] for p in pl]

class Cam:
    def __init__(s,zoom,x,y,z,yaw,pitch): s.zoom,s.x,s.y,s.z,s.yaw,s.pitch=zoom,x,y,z,yaw,pitch
    def __call__(s,X,Y,Z):
        dz=Z-s.z; dx=X-s.x; dy=Y-s.y
        return (320+s.zoom*tan(atan(dx/dz)-s.yaw*TAU), 240-s.zoom*tan(atan(dy/dz)+s.pitch*TAU), s.zoom/dz)

FRAMES=352          # pictures of a scene, 0.03 s each
def T(n): return n*.03

SHAPES={}
def shape(name,pl): SHAPES[name]=pl
# ---------------------------------------------------------------- shared shapes (local: -1..1, y down)
def catface(open_mouth):
    s=poly((-.95,.05),(-.75,-1.0),(-.35,-.65),(.35,-.65),(.75,-1.0),(.95,.05),(.6,.85),(-.6,.85))
    s+=line((-.55,-.25),(-.2,-.2))+line((.2,-.2),(.55,-.25))+ell(0,.42,.42,.3,4)
    s+=line((-.55,.3),(-1.0,.2))+line((.55,.3),(1.0,.2))
    return s
shape("headopen",catface(True))
shape("eye",ell(0,0,1,.55,6)+ell(.1,0,.3,.42,4))
shape("speaker",rect(-.7,-1,.7,1)+ell(0,.2,.48,.48,4))
shape("speakerb",poly((-.62,-1),(.76,-.9),(.7,1),(-.72,.96))+ell(0,.2,.5,.5,4))
shape("peep",ell(0,0,1,1.1,4,.5,1.0))
shape("spark",line((-1,0),(1,0)))
shape("car",poly((-1,.5),(-1,-.1),(-.6,-.1),(-.45,-.65),(.45,-.65),(.6,-.1),(1,-.1),(1,.5)))
shape("cartop",poly((-1,.5),(-.6,-.65),(.6,-.65),(1,.5)))
shape("tooth",poly((-1,.7),(-.9,-.7),(.9,-.7),(1,.7),close=False)+line((-1,.3),(1,.3)))
shape("cathead",line((-1,.6),(-.8,-.9),(-.3,-.35),(.3,-.35),(.8,-.9),(1,.6)))
shape("cateyes",line((-.6,.15),(-.2,.15))+line((.2,.15),(.6,.15)))
shape("kitten",poly((-.7,.45),(-.65,-.95),(0,-.4),(.65,-.95),(.7,.45)))
shape("laugh",ell(0,-.45,.55,.55,6)+ell(.06,-.45,.28,.3,4)+line((-.2,.1),(-.34,.55),(-.12,1),(-.34,1))+line((.2,.1),(.06,.55),(.28,1),(.06,1))+line((.52,-.3),(.98,-.12),(.98,-.28)))
shape("flame",poly((-1,.3),(0,-1),(1,.3)))
shape("fire",poly((-1,1),(-.7,-.1),(-.35,.4),(0,-1),(.35,.3),(.75,-.3),(1,1),close=False))

# ---------------------------------------------------------------- FLIGHT
def flight():
    T0=5.0
    cam=Cam(370,3+S(T0*.05)*3,7,-17,-.03-S(T0*.05)*.014,-.032)
    st=[]; act=[]
    # six people are the mountains
    peeps=[]
    for x,y,r in ((70,346,34),(262,336,26),(388,338,30),(560,334,40)):
        peeps+=ell(x,y,r,r*.95,5,.5,1.0)+line((x-r*.55,y-r*.35),(x-r*.1,y-r*.35))+line((x+r*.1,y-r*.35),(x+r*.55,y-r*.35))
    st.append((45,peeps))
    # threads from the sky
    st.append((34,line((255,0),(214,300))+line((430,0),(490,330))+line((520,0),(600,360))))
    # the ground's edge
    st.append((40,line((0,455),(90,440),(200,452),(330,470))+line((420,466),(520,448),(640,462))))
    # the eye on its board
    px,py,sc=cam(15,15,34); px,py=488,258
    st.append((75,poly((px-44,py-40),(px+38,py-46),(px+42,py+34),(px-42,py+38))))
    act.append((100,"eye",lambda n:(px+S(T(n)*.19)*3,py-3+S(T(n)*.13)*3,34),4,176))
    # speakers: they stand in the land and breathe
    spk=[(50,388,36,0),(150,396,38,1),(506,404,40,0),(596,412,34,1)]
    for i,(x,y,r,k) in enumerate(spk):
        act.append((62,"speakerb" if k else "speaker",lambda n,x=x,y=y,r=r,i=i:(x,y+S(T(n)*.6+i*.17)*3,r*(1+.07*S(T(n)*1.6+i*.3))),2,4*int(1/1.6/.06+1)*0+ (1 if False else 42)))
    # the chain of heads, each .6 of the one it falls out of
    per=1/.16/.03                    # pictures for one head to take the next one's place (208.3)
    def chain(T_,i):
        ph=T_*.16; first=int(ph); q=ph-first
        x,y,z,s=-2.2,4.2,13,4.6/(0.6**q); a=s*2.55-4.6*2.55; y-=a*.9; x+=a*.05
        pts=[]
        for k in range(i+2):
            idn=k+first; o=(-.034 if idn&1 else .030)+S(T_*.21+idn*.3)*.008
            m=(x,y-.82*s,z-1.1*s); ns=s*.6; nxt=(m[0]-o*ns*30,m[1]+s*2.05,m[2]-ns*.15)
            pts.append(((x,y,z,s),m,nxt)); x,y,z,s=nxt[0],nxt[1],nxt[2],ns
        return pts[i]
    N=208
    for i in range(4):
        def head(n,i=i):
            (x,y,z,s),m,nx=chain((n%N)*(6.25/N),i); X,Y,k=cam(x,y,z); return (X,Y,k*s*1.0)
        act.append((110 if i<3 else 80,"headopen",head,2,N))
    # the necks: two sides from one mouth to the next head, as pieces
    for i in range(4):
        for j,f in enumerate((.2,.7)):
            def neck(n,i=i,f=f):
                T_=(n%N)*(6.25/N); (x,y,z,s),m,nx=chain(T_,i); ns=s*.6
                a=(m[0],m[1]-ns*.1,m[2]+ns*.35); c=((m[0]+nx[0])*.5+S(T_*.5+i*.37)*ns*.3,(m[1]+nx[1])*.5,m[2]-ns*1.5); b=(nx[0],nx[1]-ns*.5,nx[2]+ns*.1)
                def bz(t): return [(1-t)**2*a[k]+2*t*(1-t)*c[k]+t*t*b[k] for k in range(3)]
                p,q=cam(*bz(f)),cam(*bz(min(1,f+.01)))
                ang=atan((q[0]-p[0])/(q[1]-p[1]+1e-6))
                return (p[0],p[1],p[2]*ns*.62,ang)
            # three leaning pairs of lines make the neck
            for side in (0,):
                for lean,nm in ((-.5,"neckl"),(0,"neckm"),(.5,"neckr")):
                    pass
            def nk(n,neck=neck): X,Y,r,a=neck(n); return (X,Y,r)
            lean=neck(60)[3]
            nm="neck%d"%int(round(max(-2,min(2,lean*3))))
            act.append((90,nm,nk,2,N))
    # sparks
    for i in range(5):
        x0=40+(i*173)%560; y0=60+(i*97)%300
        act.append((100,"spark",lambda n,x0=x0,y0=y0,i=i:(x0+S(T(n)*.2+i*.13)*14,y0+((n*(1+i%3)*.7+i*31)%90)-45,3),2,176))
    return st,act
for k in range(-2,3):
    l=k/3.0
    shape("neck%d"%k,line((-.6+l*1.3,-1.25),(-.6-l*1.3,1.25))+line((.6+l*1.3,-1.25),(.6-l*1.3,1.25)))

# ---------------------------------------------------------------- RACE
def cx_(z): return 7*S(z*.00557)+z*z*.0011
def cy_(z): return 1.4*S(z*.0119)
def race():
    cam=Cam(384,cx_(-12),5.4,-13.5,0.0,.017)
    st=[]; act=[]
    # the road's two edges and its middle
    zs=[-8,1,12,28,52,104]
    for side,inten in ((-7.5,75),(7.5,75)):
        p=[cam(cx_(z)+side,cy_(z),z)[:2] for z in zs]; st.append((inten,[p]))
    # teeth along both sides: they come closer and the next one takes its place
    def teeth(n,i,s):
        travel=T(n)*22; z=i*2.5-12-(travel%2.5); z=z
        X,Y,k=cam(cx_(z)+s*8.6,cy_(z)+.9,z); return (X,Y,k*1.15) if -30<X<670 and Y<500 else None
    for s in (-1,1):
        for i,m in enumerate((2,3,5,7,10,14,20)):
            act.append((95 if i<7 else 68,"tooth",lambda n,m=m,s=s:teeth(n%11,m,s),1,11))
    # the eye at the left of the finish
    ex,ey,ek=cam(cx_(60)-15,cy_(60)+19,60)
    st.append((70,rect(ex-31,ey-30,ex+31,ey+30)))
    act.append((100,"eye",lambda n:(ex+S(T(n)*.19)*2,ey+S(T(n)*.17)*2,24),4,176))
    # six cars, each driven by a smaller car
    z0=[-4.6,1,9,19,31,44]; tower=[2,3,4,3,4,3]
    for i in range(6):
        def car(n,k,i=i):
            T_=T(n); z=z0[i]+S(T_*.07+i*.23)*2; l=(2.6 if i&1 else -2.6)+S(T_*(.05+i*.006)+i*.37)*.9; s=1.45
            X,Y,z_,h=cx_(z)+l,cy_(z)+1.15-l*l*.022,z,0.0
            sc=s
            for j in range(k):
                Y+=1.27*sc*.95; X+=S(T_*.5+j*.3+i*.2)*.02*sc*j; sc*=.66
            hop=abs(S(T_*(1.3+k*.4)+i*.3+k*.2))*.07*(k+1)*sc
            px,py,f=cam(X,Y+hop*1.6,z_); return (px,py,f*sc*.93)
        for k in range(2 if i<4 else 1):
            act.append((105 if i<2 else 75,"car" if k==0 else "cartop",lambda n,k=k,i=i,car=car:car(n,k),2,175))
    # the finish line: it walks backwards
    def fin(n):
        T_=T(n); d=T_*.09%1; z=48-d*16+((d-.8)*80 if d>.8 else 0); return cam(cx_(z),cy_(z)+1+11.5,z)
    def bar(n): X,Y,k=fin(n); return (X,Y,k*8.5)
    act.append((95,"finbar",bar,2,175))
    for s in (-1,1):
        def leg(n,s=s):
            X,Y,k=fin(n); return (X+s*k*7.8,Y+k*5.6+abs(S(T(n)*1.4*1+(0 if s<0 else .5)))*k*.3,k*5.4)
        act.append((80,"legl" if s<0 else "legr",leg,2,175))
    return st,act
def checker():
    s=rect(-1,-.15,1,.15)+line((-1,0),(1,0))
    for i in range(1,8): s+=line((-1+i*.25,-.15),(-1+i*.25,.15))
    return s
shape("finbar",checker())
shape("legl",line((.12,-1),(-.12,-.55),(-.2,0),(-.08,.6),(.06,1))+line((-.2,1),(.3,1)))
shape("legr",mirror(line((.12,-1),(-.12,-.55),(-.2,0),(-.08,.6),(.06,1))+line((-.2,1),(.3,1))))

# ---------------------------------------------------------------- CROWD
JOKEOPEN=None
def crowd():
    st=[]; act=[]
    # curtains
    folds=[]
    for x0 in (8,80,150):
        folds+=line((x0,46),(x0+5,190),(x0,338))
    folds+=line((0,50),(78,40),(156,50))
    st.append((60,folds)); st.append((60,mirror(folds,320)))
    # the brick wall
    bricks=[]
    for r,y in enumerate((150,)):
        for x in (196+(r%2)*40,412+(r%2)*20):
            bricks+=line((x,y),(x+34,y),(x+34,y+12))
    st.append((30,bricks)); st.append((45,line((164,34),(478,34))+line((164,34),(164,318))+line((478,34),(478,318))))
    # the round stage
    st.append((72,ell(322,343,155,45,12,0,1)+ell(322,361,155,45,6,0,.5)))
    # light from above
    st.append((26,line((290,0),(262,120))))
    # the comedian: a gray cat that holds the microphone
    body=(poly((298,262),(295,236),(310,247),(334,247),(349,236),(346,262),(336,281),(308,281))
          +line((309,263),(317,264))+line((327,264),(335,263))
          +line((308,274),(282,268))+line((336,274),(362,268))
          +line((308,281),(306,330),(298,331))+line((336,281),(338,330),(346,331))
          +line((342,306),(362,300),(366,276))
          +line((303,246),(316,196))+line((341,246),(328,196)))
    st.append((95,body))
    # the microphone is the one who talks
    head=ell(322,156,33,31,8)+line((294,140),(350,140))+line((309,128),(305,184))+line((335,128),(339,184))
    st.append((88,head)); st.append((120,line((289,160),(355,156))))
    def mouth(n):
        t=n; jt=int(T(n)*30); o=JOKEOPEN[min(299,jt)]/255.0; return (318+S(T(n)*.17)*2,172,6+10*o,o)
    for lv,(a,b) in enumerate(((-1,.12),(.12,.45),(.45,.75),(.75,2))):
        def m(n,a=a,b=b):
            x,y,r,o=mouth(n); return (x,y,14) if a<o<=b else None
        act.append((115,"mouth%d"%lv,m,2,175))
    # laughter walks in
    def laugh(n):
        T_=T(n); a=0 if T_<3 else (T_-3)/5 if T_<8 else 1
        return (690-a*172,262+abs(S(T_*1.6))*(9 if a<1 else 2),54) if T_>=3 else None
    act.append((110,"laugh",laugh,2,175))
    # the cats of the audience, seen from behind; they hop when they laugh, and at the end they look back
    seats=[]
    for r,(y,w,xs) in enumerate(((368,16,(60,560)),(412,22,(70,160,250,390,480,570)),(462,30,(60,190,320,450,580)))):
        for i,x in enumerate(xs): seats.append((x,y,w,len(seats)))
    groups=[]
    for y0 in (368,412,462):
        row=[q for q in seats if q[1]==y0]
        while row:
            g=[row.pop(0)]
            while row and len(g)<3 and row[0][0]+row[0][2]-g[0][0]+g[0][2]<260: g.append(row.pop(0))
            groups.append(g)
    for gi,g in enumerate(groups):
        cx=(g[0][0]+g[-1][0])/2; y=g[0][1]; w=g[0][2]; R=(g[-1][0]-g[0][0])/2+w
        heads=[]; eyes=[]
        for x,_,_,k in g:
            heads+=[[((x-cx+a*w)/R,(b*w)/R) for a,b in p] for p in SHAPES["cathead"]]
            eyes+=[[((x-cx+a*w)/R,(b*w)/R) for a,b in p] for p in SHAPES["cateyes"]]
        shape("cats_%d"%gi,heads); shape("eyes_%d"%gi,eyes)
        def cat(n,cx=cx,y=y,w=w,R=R,gi=gi):
            T_=T(n); hop=abs(S(T_*2.2+gi*.13*3)) if (3.2<T_<3.9) or T_>9.2 else 0
            return (cx,y-hop*w*.6,R)
        shape("cats_e%d"%gi,heads+(eyes[::2] if y>400 else []))
        def plain(n,cat=cat,gi=gi): return cat(n) if T(n)<=7.9+(gi%5)*.08 else None
        def looks(n,cat=cat,gi=gi): return cat(n) if T(n)>7.9+(gi%5)*.08 else None
        act.append((62 if y<400 else 78,"cats_%d"%gi,plain,6,59))
        act.append((100,"cats_e%d"%gi,looks,6,59))
    return st,act
for k,h in enumerate((.12,.34,.6,.9)):
    shape("mouth%d"%k,ell(0,0,1,h*.8,8)+line((-.55,-h*.5),(.55,-h*.5)))

# ---------------------------------------------------------------- BATTLE
def battle():
    st=[]; act=[]
    # the frame above with its lamps
    truss=line((20,92),(620,74))+line((20,106),(620,90))
    zz=[(20+i*60,(92 if i&1==0 else 106)-i*1.8) for i in range(11)]
    st.append((50,line((210,86),(430,81))))
    # walls of loudspeakers
    for side in (0,1):
        boxes=[]
        for x,y in ((40,160),(40,262)):
            X=640-x if side else x
            boxes+=ell(X,y,36,44,5)
        st.append((50,boxes))
    # the four screens with their eyes
    xs=(239,293,347,401)
    st.append((66,rect(214,172,426,214)))
    four=[]
    for x in xs: four+=[[((x-320+px*19)/93,py*19/93) for px,py in p] for p in ell(0,0,1,.6,4)]
    shape("fourxeyes",four)
    st.append((105,[[(320+x*93,193+y*93) for x,y in p] for p in four]))
    # the stage
    st.append((70,line((130,412),(510,412))))
    # the guitar, as tall as a church
    g=(poly((303,148),(308,103),(337,104),(335,148))
       +line((313,148),(311,320))+line((328,148),(330,320))
       +poly((311,320),(270,312),(284,394),(320,372),(366,394),(372,312),(330,320),close=False)
       )
    st.append((105,g))
    st.append((88,line((268,412),(268,392),(374,392),(374,412))))
    fire=[]
    for x in (190,452): fire+=line((x-30,356),(x,312),(x+30,348))
    st.append((50,fire))
    cs=[]
    for i,x in enumerate((44,596)):
        cs+=line((x,436),(x,418))
    # the band
    for i,(x,y) in enumerate(((150,352),(212,364),(428,364),(486,352))):
        def pl(n,x=x,y=y,i=i):
            T_=T(n); b=S(T_*2+i*.1); b=b*b if b>0 else 0
            return (x,y+b*9,42)
        act.append((100,"body%d"%i,pl,2,167))
    # seven small cats on the strings
    ex=[1.6,3.2,1.2,4.6,1.4,3,1.9]
    home=[(46,212),(150,166),(232,250),(268,140),(372,200),(466,184),(556,232)]
    for i,(hx,hy) in enumerate(home):
        def kit(n,i=i,hx=hx,hy=hy):
            T_=T(n); loose=T_-1.2*i-1; dy=-S(T_*.3+i*.29)*14
            if loose>0: dy-=loose*3
            return (hx+S(T_*.21+i*.31)*16,hy+dy,23)
        act.append((100,"kitten",kit,2,175))
        # its string: three pieces from the guitar's neck to the small cat
        sx,sy=308+i*4,210+i*9
        for j,f in enumerate((.3,.72)):
            def st_(n,i=i,f=f,kit=kit,sx=sx,sy=sy):
                x,y,r=kit(n); y-=22; c=((sx+x)/2,min(sy,y)-52)
                X=(1-f)**2*sx+2*f*(1-f)*c[0]+f*f*x; Y=(1-f)**2*sy+2*f*(1-f)*c[1]+f*f*y
                return (X,Y,3)
            pass
        x,y=hx,hy-22; c=((sx+x)/2,min(sy,y)-52)
        st.append((48,[[((1-f)**2*sx+2*f*(1-f)*c[0]+f*f*x,(1-f)**2*sy+2*f*(1-f)*c[1]+f*f*y) for f in (0,1)]]))
    # the pit: cats from behind
    pit=((40,26),(600,24))
    st.append((64,[[(x-w,478),(x-w*.8,446),(x-w*.3,460),(x+w*.3,460),(x+w*.8,446),(x+w,478)] for x,w in pit]))
    return st,act
shape("cone",ell(0,0,1,1,4))
shape("head",ell(0,0,.62,.8,6)+line((-.45,-.62),(-1,0),(-.85,.95))+line((.45,-.62),(1,0),(.85,.95)))
def body(i):
    s=poly((0,-1.3),(.22,-.95),(0,-.6),(-.22,-.95))+line((-.34,1),(0,-.6),(.34,1))
    if i!=2:
        g=line((-.55,.05),(.95,-.42),(.0,.3),(-.55,.05))
        s+=g if i>1 else mirror(g)
    else: s+=line((-.7,-.6),(-.1,-.3),(.6,.0))
    return s
for i in range(4): shape("body%d"%i,body(i))

# ---------------------------------------------------------------- the title and the results
def vector_logo():
    """PurMark in letters of our own, with the cat's ears on the M"""
    L={"P":[[(0,1),(0,0),(.55,0),(.72,.14),(.72,.38),(.55,.52),(0,.52)]],
       "u":[[(0,.32),(0,.86),(.16,1),(.46,1),(.6,.84)],[(.6,.32),(.6,1)]],
       "r":[[(0,.32),(0,1)],[(0,.52),(.22,.32),(.48,.32)]],
       "M":[[(0,1),(0,0),(.45,.55),(.9,0),(.9,1)],[(0,0),(.04,-.34),(.24,-.1)],[(.9,0),(.86,-.34),(.66,-.1)]],
       "a":[[(.06,.42),(.22,.32),(.48,.32),(.6,.44),(.6,1)],[(.6,.62),(.14,.64),(0,.76),(0,.88),(.14,1),(.42,1),(.6,.84)]],
       "k":[[(0,0),(0,1)],[(.56,.32),(0,.74)],[(.18,.6),(.6,1)]]}
    W={"P":.72,"u":.6,"r":.48,"M":.9,"a":.6,"k":.6}
    gap=.2; tot=sum(W[c] for c in "PurMark")+gap*6; H=44.0; x=320-tot*H/2; out=[]; inner=[]
    for c in "PurMark":
        for p in L[c]:
            out.append([(x+px*H,24+py*H) for px,py in p])
            inner.append([(x+px*H+4,24+py*H+3) for px,py in p])
        x+=(W[c]+gap)*H
    return out,inner
def title():
    st=[]
    a,b=vector_logo(); st.append((110,a))
    head=(poly((228,205),(226,150),(270,190),(320,183),(372,190),(410,140),(418,208),(447,272),(444,322),(414,372),(360,406),(286,406),(228,372),(196,322),(196,262))
          +line((236,170),(238,200),(262,197))+line((402,165),(382,197),(408,205))
          +ell(320,321,13,9,6)+line((320,330),(320,346))
          +line((262,374),(276,384),(292,374),(306,366),(320,372),(334,366),(348,374),(364,384),(378,372))
          +ell(286,352,36,22,8,.05,.45)+ell(354,352,36,22,8,.05,.45))
    st.append((85,head))
    eyes=[]
    for x in (252,378):
        eyes+=ell(x,274,26,24,9,0,.5)+line((x-28,270),(x+28,266 if x<320 else 274))+ell(x+2,281,9,11,6)+ell(x,300,28,12,5,.05,.45)
    st.append((100,eyes))
    tape=line((182,232),(200,226),(320,214),(458,213))+line((184,252),(202,246),(320,235),(458,235))+line((182,232),(184,252))+line((458,213),(458,235))
    for i in range(9): x=200+i*30.0; y=228-(x-196)*.06; tape+=line((x,y+1),(x,y+(9 if i%2==0 else 5)))
    st.append((105,tape))
    wh=[]
    for p,q in (((236,338),(96,299)),((240,346),(96,337)),((242,354),(96,372))):
        m=((p[0]+q[0])/2,(p[1]+q[1])/2); wh+=[[p,(m[0]+10,m[1]+2),m,(q[0]+30,q[1]+1),q]]
    wh+=line((244,360),(170,382),(100,410))
    for p,q in (((404,338),(545,309)),((406,346),(547,347))):
        m=((p[0]+q[0])/2,(p[1]+q[1])/2); wh+=[[p,m,q]]
    st.append((66,wh)); st.append((127,line((404,354),(470,367),(548,386))+line((405,358),(470,372),(548,388))))
    texts=[("EMULATION BENCHMARKS",320,94,12),("VECTREX",320,420,13),("YOU ARE BEING MEASURED",320,446,11),("VERSION 3",132,470,9)]
    return st,texts
def results_frame():
    """the inside of the mouth: teeth above and below, and the board"""
    teeth=[]
    for i in range(4):
        x=40+i*150; teeth+=line((x,4),(x+14,38),(x+96,38),(x+110,4))+line((x,476),(x+14,442),(x+96,442),(x+110,476))
    return [(75,teeth)]

# ---------------------------------------------------------------- letters of our own for every text, on a grid 2 wide and 4 high

def _g(s): return [[(int(p[0]),int(p[1])) for p in q.split()] for q in s.split(",")]
FONT={k:_g(v) for k,v in {
 "A":"04 01 10 21 24,02 22","B":"04 00 10 21 12 23 14 04,02 12","C":"20 00 04 24","D":"00 10 21 23 14 04 00","E":"20 00 04 24,02 12","F":"20 00 04,02 12",
 "G":"20 00 04 24 22 12","H":"00 04,20 24,02 22","I":"00 20,10 14,04 24","J":"20 23 14 03","K":"00 04,20 02 24","L":"00 04 24","M":"04 00 12 20 24","N":"04 00 24 20",
 "O":"00 20 24 04 00","P":"04 00 20 22 02","R":"04 00 10 21 12 02,12 24","S":"20 00 02 22 24 04","T":"00 20,10 14","U":"00 04 24 20","V":"00 14 20","W":"00 04 12 24 20","X":"00 24,20 04","Y":"00 12 20,12 14",
 "0":"00 20 24 04 00","1":"01 10 14","2":"00 20 22 02 04 24","3":"00 20 24 04,02 22","4":"00 02 22,20 24","5":"20 00 02 22 24 04","6":"20 00 04 24 22 02","7":"00 20 14","8":"00 20 24 04 00,02 22","9":"22 02 00 20 24",
 "/":"04 20","=":"01 21,03 23","-":"02 22"," ":""}.items() if v} 
FONT[" "]=[]
def letters(s,cx,cy,h=25.0,adv=22.5,w=15.0):
    """the polylines of the text s, centred on the Dreamcast point cx,cy"""
    x=cx-((len(s)-1)*adv+w)/2; out=[]
    for c in s:
        out+=[[(x+a*w/2,cy-h/2+b*h/4) for a,b in q] for q in FONT[c]]; x+=adv
    return out
