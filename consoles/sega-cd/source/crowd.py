# ==== CROWD: the microphone tells the jokes, the cat is only its stand. The laughter comes late, on its own legs
def crowd():
    N=601; pal=[None]*4; REF=[("noroll",2)]; cam=cut.draw([cut.view(2,s_) for s_ in range(N)]); put_camera("crowd_cam",[c[:12] for c in cam]); ref=cut.draw([cut.view(2,0)],sets=REF)[0]
    def pr(c,x,y,z): d=c[8]*x+c[9]*y+c[10]*z+c[11]; return (c[0]*x+c[1]*y+c[2]*z+c[3])/d/2,(c[4]*x+c[5]*y+c[6]*z+c[7])/d*224/480,d
    # ---- behind: wall and stage in brown, the curtains as numbers of their folds, whose light the console turns
    W=(-192,0,1024,480); wa,=cut.draw([cut.scene(2,300,2|1<<22,w=512,h=224,win=W)],sets=REF); wa=np.clip(wa[...,:3].astype(float)*1.4-6,0,255); wa[:,:96]=wa[:,96:97]; wa[:,416:]=wa[:,415:416]
    from PIL import Image as I_,ImageDraw as D_; ph=np.full((224*2,512*2),-1.); im=I_.new('F',(1024,448),-1.); dr=D_.Draw(im); t0=5.; F_=10
    for side in (-1,1):
        def at(i,j): w=0; return pr(ref,side*(8.2+i*.28),13-j*1.4,10.3+w*.55-i*.07+math.sin((t0*.2+j*.1)*2*math.pi)*.12)
        di,dj=.125,.25; g=[[at(i*di,j*dj) for i in range(int(33/di)+1)] for j in range(41)]
        for i in range(int(33/di)-1,-1,-1):
            for j in range(40): q=[g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]]; dr.polygon([((x+96)*2,y*2) for x,y,_ in q],fill=((i+.5)*di*.21+(j+.5)*dj*.05)%1.)
    ph=np.array(im)[::2,::2]; on=ph>=0; B_=np.tile(BAY,(56,128)); fold=(np.floor(ph*F_+B_*.35).astype(int)%F_)
    pw=Pal(); pw.fill([wa[8:176,80:432]]); wi=near_(wa,pw,14); s=Squares(1); sq=on.reshape(28,8,64,8).mean((1,3)); mp=np.zeros((28,64),int)
    # a square is wall or curtain: at the edge the one that has more of it
    for y in range(28):
        for x in range(64):
            c=(slice(y*8,y*8+8),slice(x*8,x*8+8))
            if sq[y,x]>.5: q=np.where(on[c],fold[c]+1,0); mp[y,x]=s.one(q)|1<<13
            else: mp[y,x]=s.one(wi[c])
    old=len(s.t); cu=(mp>>13)==1; # both kinds are thinned out by themselves
    pc=Pal(); pc.c=[(128+100*math.cos(2*math.pi*(k+.5)/F_),128+100*math.sin(2*math.pi*(k+.5)/F_),0) for k in range(F_)]; m2=thin(s,mp,[(~cu,pw,480),(cu,pc,200)]); print('behind',old,'->',len(s.t)); data("crowd_t",s.bytes()); m2=np.concatenate([m2,m2[27:28],m2[27:28],m2[:1],m2[:1]])|0x8000; data("crowd_m",words(m2)); at_=1+len(s.t)
    cl,=cut.draw([cut.scene(2,300,1<<29,w=512,h=224,win=W)],sets=REF); f_=(ph+t0*.12)%1; k_=[]; prof=[cl[...,:3][on&(cl[...,3]>200)&(np.abs((f_-(q_+.5)/24+.5)%1-.5)<.03)&(np.arange(224)[:,None]<150)].mean(0) for q_ in range(24)]; print('folds',[int(v[0]) for v in prof])
    for k in range(60): 
        for f in range(F_): g_=((f+.5)/F_+k/60)%1*24-.5; i_=int(math.floor(g_)); v=prof[i_%24]*(1-g_+i_)+prof[(i_+1)%24]*(g_-i_); m_=np.mean(prof,0); k_.append(word(np.clip(m_+(v-m_)*1.35,0,255)*np.array([1.3,.8,1.1])))
    data("folds",words(k_))
    # ---- in front: the cats from behind, on a plane whose lines move by themselves
    cats,eyes=cut.draw([cut.scene(2,120,16,w=512,h=276,win=(-192,0,1024,592),noshadow=1),cut.scene(2,560,1<<20,w=512,h=276,win=(-192,0,1024,592),noshadow=1)],sets=REF+[("wide",1),("ink",1.035)]); cats=solid_(cats,100); eyes=solid_(eyes,90); T0=136; R_=13; cats=cats[T0:T0+R_*8].astype(float); g_=cats[...,:3].mean(2,keepdims=True); from PIL import ImageFilter as F2; sm=np.array(I_.fromarray(g_[...,0].astype(np.uint8)).filter(F2.GaussianBlur(7))).astype(float)[...,None]; cats[...,:3]=np.clip(cats[...,:3]*np.array([1.35,1.28,1.1]),0,255); cats=cats.astype(np.uint8); eyes=eyes[T0:T0+R_*8]; c2=cats.copy(); c2[eyes[...,3]>0]=eyes[eyes[...,3]>0]
    pa=Pal([hx(c) for c in ('FFFFDB','240024','924924','6D2400','492424')]); pa.fill([cats[8:]]); s=Squares(at_); a,b=s.map(index(cats,pa,dith=14),2),None; n0=len(s.t); a,=fewer(s,[a],530,pa); n1=len(s.t); i2=index(c2,pa,dith=14); i1=index(cats,pa,dith=14); b=a.copy(); extra=[]
    for y in range(R_):
        for x in range(64):
            c=(slice(y*8,y*8+8),slice(x*8,x*8+8))
            if (i1[c]!=i2[c]).any(): s.t.append(i2[c].astype(np.uint8)); b[y,x]=(at_+len(s.t)-1)|2<<13
    print('cats',n0,'->',n1,'with eyes',len(s.t)-n1); s2=Squares(at_+n1); s2.t=s.t[n1:]; q=np.where(b!=a,b,at_+n1|2<<13); 
    if len(s2.t)>140: q2,=fewer(s2,[np.where(b!=a,b,(at_+n1)|2<<13)],140,pa); b=np.where(b!=a,q2,b)
    s.t=s.t[:n1]+s2.t; data("cats_t",s.bytes()); H.append(f"#define CATS_AT {at_}\n#define CATS_ROWS {R_}\n#define CATS_LINE {T0}"); data("cats_m",words(np.where(a>0,a|0x8000,0))); data("cats_m2",words(np.where(b>0,b|0x8000,0))); at_+=len(s.t); print('next',at_)
    # how far each line of them goes aside when the camera is quite on one side: from the place whose head's top is there
    zs=np.arange(-9,9.9,.02); Y=np.array([pr(ref,0,.35,z)[1] for z in zs]); sh=[]; far_=cut.draw([cut.view(2,250)])[0]; sf=math.sin(250/60*.06*2*math.pi)
    for y in range(T0-16,240): z=zs[int(np.argmin(abs(Y-y)))]; e=(pr(far_,0,.35,z)[0]-pr(ref,0,.35,z)[0])/sf; sh.append(round(e*64))
    arr("cats_side","s16",sh); arr("cats_up","s8",[round(pr(c,0,.35,2.)[1]-pr(ref,0,.35,2.)[1]) for c in cam]); arr("wall_up","s8",[round(pr(c,0,3,9.)[1]-pr(ref,0,3,9.)[1]) for c in cam]); arr("wall_side","s8",[round(pr(c,0,3,9.)[0]-pr(ref,0,3,9.)[0]) for c in cam]); print('side',min(sh)/64,max(sh)/64)
    # ---- figures
    cp=Pal([hx(c) for c in ('FFDB49','241220','FFFFDB')]); cs=[min(600,k*8+4) for k in range(76)]; ms=[min(600,k*3+1) for k in range(201)]; ls=[min(600,180+k*5+2) for k in range(85)]
    co=[solid_(p,100) for p in cut.draw([cut.scene(2,v,4,noshadow=1) for v in cs])]; mi=[solid_(p,100) for p in cut.draw([cut.scene(2,v,1<<31,noshadow=1) for v in ms])]; la=[solid_(p,100) for p in cut.draw([cut.scene(2,v,8,noshadow=1) for v in ls])]
    for q in co+mi+la: q[...,:3]=np.clip(q[...,:3]*1.25,0,255)
    cp.fill([co[5],mi[50],mi[20],la[30],la[60]],10); cp.c+=[[255,255,255]]*2; tot=0
    def film_(nm,ss,P_,where,**k):
        nonlocal at_,tot
        for i,(v,p) in enumerate(zip(ss,P_)): X,Y=pr(cam[v],*where(v/60))[:2]; q_=index(p,cp,0,13,dith=8); q_[223,319]=q_[223,319] if q_.any() else 13; thing(f'{nm}{i}',q_,round(X),round(Y),**k)
        table(nm+'_',[f'{nm}{i}' for i in range(len(P_))]); m=max(IM[f'{nm}{i}'][1] for i in range(len(P_))); H.append(f"#define {nm.upper()}_AT {at_}\n#define {nm.upper()}_MOST {m}\n#define {nm.upper()}_N {len(P_)}"); at_+=2*m; tot+=sum(IM[f'{nm}{i}'][1] for i in range(len(P_)))*32; print(nm,m,'pieces',max(IM[f'{nm}{i}'][0] for i in range(len(P_))))
    low_=at_; at_=1664
    film_('stand',cs,co,lambda T:(sin1(T*.21)*.3,2.2+.1*sin1(T),7.6),tight=.4,each=5,fit=3)
    assert at_<=1792; at_=low_
    film_('voice',ms,mi,lambda T:(sin1(T*.21)*.3,2.2+.1*sin1(T),7.6),tight=.4,each=5,fit=3)
    film_('laugh',ls,la,lambda T:(15-min(1,max(0,(T-3)/5))*7.4,1.3,5.4),tight=.4,each=5,fit=3)
    v=[]
    for s_ in range(N): T=s_/60; v+=[round(sin1(T*.21)*.3*64),round((2.2+.1*sin1(T))*64),round((15-min(1,max(0,(T-3)/5))*7.4)*64)]
    data("crowd_at",shorts(v))
    # ---- light that lies over everything: one colour of these makes what is behind it brighter
    y,x=np.mgrid[0:16,0:24]; th=np.tile(BAY+.5,(4,6)); ray=np.where((np.sin((x+.5)/24*np.pi)*.22>th),14,0); thing('ray0',ray,0,0,tight=9)
    for i,(a_,b_) in enumerate(((5,.0),(4,1.7))): y,x=np.mgrid[0:16,0:64]; c_=7.5+a_*.8*np.sin(x/64*2*np.pi+b_); f=np.clip(1-abs(y-c_)/8.,0,1)*np.sin((x+.5)/64*np.pi)*.42; thing(f'wisp{i}',np.where(f>.26,14,0),32,8,tight=9)
    table("light_",['ray0','wisp0','wisp1']); H.append(f"#define LIGHT_AT {at_}"); at_+=sum(IM[k][1] for k in ('ray0','wisp0','wisp1'))
    e,=cut.draw([cut.fig(2,'little',w=16,h=16,zoom=30,cam=(0,0,-5))]); e=solid_(e,90); print('little',(e[...,3]>0).sum()); thing('fly0',index(e,cp,0,13),8,8,tight=.5) if (e[...,3]>0).any() else thing('fly0',np.pad(np.array([[0,3,3,3,3,0],[3,3,2,2,3,3],[0,3,3,3,3,0]]),((3,2),(1,1))),4,4); table("fly_",['fly0']); H.append(f"#define FLY_AT {at_}"); at_+=IM['fly0'][1]
    fl=[]; S_=[s_ for s_ in range(N) if 3.3<s_/60<5 or s_/60>9.2]
    for s_ in S_:
        T=s_/60
        for i in range(14): t=(T*.5+i/14)%1; X,Y,_=pr(cam[s_],7.6-t*9+sin1(i*.37)*3,4.6+t*5+sin1(i*.7+T*.2),5-t*4); fl+=[round(X),round(Y)] if t<.85 else [-99,0]
    data("flying",shorts(fl)); H.append(f"#define FLY_A {S_[0]}\n#define FLY_B {[s_ for s_ in S_ if s_<400][-1]}\n#define FLY_C {[s_ for s_ in S_ if s_>400][0]}"); assert at_<=1536; print('crowd ends',at_,'film bytes',tot)
    p1=Pal(); p1.c=[hx('920024')]*10; pals("pal_crowd",[pw,p1,pa,cp])
