# ==== FLIGHT: the master's view of the land, in rows of squares that are renewed one after the other; the chain of cats as a film of things in front
def flight():
    N=600; base=2+8+(1<<18)+(1<<20)
    sk=cut.draw([cut.scene(0,300,(1<<24)+(1<<18),over=4)],sets=[("noroll",1)])[0][...,:3].astype(float); W_=128
    sky=sk[:192,96:96+W_].copy()
    for k in range(24): t=k/24; sky[:,k]=sky[:,k]*t+sk[:192,96+W_+k-0]*(1-t) if 96+W_+k<320 else sky[:,k] # its ends meet
    F_Y,F_H=128,8 # the film: 8 rows of squares
    steps=list(range(0,N,10)); near=17.
    film=cut.draw([cut.scene(0,min(N-1,s+r),4+base) for s in steps for r in range(8)],sets=[("near",near)])
    p1=Pal([hx(c) for c in ('492449','6D2449','924949','B64949','92496D')]); band=np.concatenate([film[i][F_Y:F_Y+64] for i in range(0,len(film),67)]); p1.fill([sky,sky[60:],band[...,:3].astype(float),band[...,:3].astype(float)])
    D=20; s=Squares(1); m=np.zeros((32,64),int); t5=Pal(); t5.c=p1.c[:5]; SK=near_(sky,t5,0); si=np.tile(SK[:F_Y],(1,4)); m[:16]=s.map(si,1); SKY=len(s.t)
    FT=s.b+len(s.t)
    for y in range(8):
        for x in range(40): m[16+y,x]=FT+y*40+x|1<<13
        for x in range(40,64): m[16+y,x]=m[16+y,x-40]
    rows=bytearray(); order=[]
    for i,s_ in enumerate(steps):
        for r in range(8):
            p=film[i*8+r]; bg=np.tile(sky,(1,3,1))[:,:320]; c=p[...,3:].astype(float)/255; q=p[...,:3]*c+bg_at(bg,p.shape)*(1-c); Y_=slice(F_Y+r*8,F_Y+r*8+8); idx=near_(q[Y_],p1,D); idx=np.where(p[Y_][...,3]>127,idx,np.tile(SK,(1,3))[Y_,:320]); rows+=pack(idx.reshape(8,40,8).transpose(1,0,2))
    # the land in front: one sheet, every line of the screen takes the line of it that lies there just now
    P_=6.6667; tex=tongue(); u=(np.arange(128*4)+.5)/512*2; v=(np.arange(64*4)+.5)/256; g=tex[(v[:,None]*256).astype(int)%256,(u[None]*256).astype(int)%256].reshape(64,4,128,4,3).mean((1,3)); want=np.concatenate([film[i][178:192,:,:3].reshape(-1,3) for i in range(0,len(film),40)]).astype(float); want=want[(want.sum(1)>300)]; g=(g-g.mean((0,1)))*1.1+want.mean(0)
    yy,xx=np.mgrid[0:64,0:128]; lo=sum(np.sin(2*np.pi*(a*xx/128+b*yy/64+c)) for a,b,c in ((1,2,.1),(3,1,.4),(2,-3,.7),(5,2,.2),(4,-1,.9))); g=np.where((lo<-1.9)[...,None],want.mean(0)*.82,np.where((lo>2.4)[...,None],want.mean(0)*1.14,want.mean(0))) # clean: its own colour with few large spots
    li=near_(g,p1,D); s2=Squares(FT+320); m[24:32]=np.tile(s2.map(li,1),(1,4)); data("flight_t",s.bytes()); data("flight_land",s2.bytes()); data("flight_m",words(m)); data("flight_film",rows); H.append(f"#define FILM {FT}\n#define LAND {FT+320}"); at=FT+320+len(s2.t); print('flight: sky',SKY,'land',len(s2.t),'film',len(rows))
    arr("land_at","u16",[int(((172.7*7.6/max(1,(y-150)))-17)*64/P_*16)%1024 for y in range(192,224)])
    # the strings from the people up to the sky: they stand on the other plane
    po=cut.draw([cut.view(0,300)])[0]; vp=po[:12]; q=lambda x,y,z:((vp[0]*x+vp[1]*y+vp[2]*z+vp[3])/(vp[8]*x+vp[9]*y+vp[10]*z+vp[11])/2,(vp[4]*x+vp[5]*y+vp[6]*z+vp[7])/(vp[8]*x+vp[9]*y+vp[10]*z+vp[11])*224/480); sv=np.zeros((160,512),int)
    for i in (0,1,2,3,5,6):
        x=(i-3)*21.; A=(x,8+i,105.); B=(x*.6,50.,70.); C=(x*.1,100.,18.); last=None
        for t in np.linspace(0,1,900):
            o=1-t; X,Y=q(*[a*o*o+2*b*o*t+c*t*t for a,b,c in zip(A,B,C)]); X=round(X); Y=round(Y)
            if 0<=Y<144 and -96<X<416: sv[Y,X%512]=13+(Y>>1&1)
    s3=Squares(at); mv=s3.map(sv,3); data("sky_t",s3.bytes()); data("sky_m",words(mv)); H.append(f"#define SKY_AT {at}"); at+=len(s3.t); H.append(f"#define FLIGHT_AT {at}"); print('strings',len(s3.t),'next',at)
    # the chain: a picture for every CH steps
    CH=10; fr=[min(N-1,s+CH//2) for s in range(0,N,CH)]; ch=[solid_(p) for p in cut.draw([cut.scene(0,s,32) for s in fr],sets=[("nowhisk",1),("mask",2)])]; cat=Pal(); cat.fill([ch[0],ch[20],ch[35],ch[45],ch[-3]]); big=0; tot=0; most=0
    for i,p in enumerate(ch): n=thing(f'chain{i}',index(p,cat,dith=14),160,0); big=max(big,n); tot+=n; most=max(most,IM[f'chain{i}'][0])
    table("chain_",[f'chain{i}' for i in range(len(ch))]); H.append(f"#define CHAINS {len(ch)}\n#define CHAIN_STEPS {CH}\n#define CHAIN_MOST {big}"); print('chain',len(ch),'most squares',big,'pieces',most,'bytes',tot*32)
    # where the heads stand, for their whiskers: middle and how one unit of their own x, y, z lies on the screen
    ps=[p.reshape(256,14) for p in cut.draw([cut.poses(0,s) for s in range(N+1)])]; hd=[]; 
    for p in ps:
        L=[r for r in p if r[12] in (1,2)][:3]
        for r in L:
            lp=r[:12]; w=lp[11]; X=lp[3]/w; Y=lp[7]/w; hd+=[round(X/2*16),round(Y*224/480*16)]+[round((lp[k]-X*lp[8+k])/w/2*16) for k in range(3)]+[round((lp[4+k]-Y*lp[8+k])/w*224/480*16) for k in range(3)]
    data("heads_at",shorts(hd)); wh=[]
    for i in range(7):
        s_=-1 if i<4 else 1; k=i if i<4 else i-4+.5; y=-.12-k*.12; wh+=[round(v*128) for a in ((s_*.35,-.25,-1.02),(s_*1.0,y+.02,-1.0),(s_*1.75,y+.18-k*.17,-.75)) for v in a]
    arr("whisker","s16",wh)
    # the camera of every step: 64ths of a point, and depth
    cam=[p[:12] for p in cut.draw([cut.view(0,s) for s in range(N+1)])]; put_camera("flight_cam",cam)
    # the loudspeakers: where they stand and how large they are
    hash_=lambda x,y:cut_hash(x,y); tb=[]
    for k in range(12):
        for i in range(13):
            x=(i-6)*8.5+(hash_(i,k)-.5)*7; wz=k*6.+hash_(i+30,k)*4-10; s_=3+hash_(i+60,k)*2.6; hh=s_*(.85+hash_(i+7,k)*.5); y=2.6*sin1(x*.0143+.159)*cos1(wz*.0127)+1.2*sin1(x*.0334+wz*.0207)-.3; tb+=[round(x*64),round(y*64),round(wz*64),round(hh*172.7)*(1 if hash_(i,k+50)>.5 else -1)]
    data("speakers",shorts(tb)); SZ=(18,23,29,36,45,57); p2=Pal([hx(c) for c in ('240024','241224','492449','492424','6D4949','6D496D','926D92','B692B6')]); A=[]
    for h_ in SZ:
        for yw in (.1,): z=20*h_/1.0; A.append(cut.fig(0,'amp',a=yw,b=.25,c=1,w=96,h=96,zoom=z,cam=(0,5.2,-19.3),pitch=.04,over=4))
    A=[solid_(a) for a in cut.draw(A)]
    for a in A: a[...,:3]=np.clip(a[...,:3]*1.3,0,255); ey=[]
    for b,c in ((0,1.55),(.13,1.55),(-.13,1.55),(0,3.),(0,8.)): ey.append(cut.fig(0,'eye',a=.05,b=b,c=c,w=40,h=40,zoom=9*185/51*20,cam=(0,0,-20)))
    ey=[solid_(e) for e in cut.draw(ey)]; p2.fill([ey[0],ey[0],ey[1]]); names=[]
    for i,a in enumerate(A): x0,y0,x1,y1=cap(a); thing(f'speak{i}',index(a[y0:y1,x0:x1],p2,0,8,dith=18),(x1-x0)//2,y1-y0); names.append((f'speak{i}',y1-y0))
    table("speak_",[n for n,_ in names]); k=lambda h_:min((abs(hh-h_),i) for i,(n,hh) in enumerate(names) )[1]; arr("speak_size","u8",[k(max(h_,16)) for h_ in range(128)]); print('speakers',[IM[n][1] for n,_ in names],[h_ for _,h_ in names],'sum',sum(IM[n][1] for n,_ in names))
    for i,e in enumerate(ey): x0,y0,x1,y1=cap(e); thing(f'feye{i}',index(e[y0:y1,x0:x1],p2,dith=8),(x1-x0)//2,(y1-y0)//2)
    table("feye_",[f'feye{i}' for i in range(5)]); print('eye',[IM[f'feye{i}'][1] for i in range(5)])
    # where everything lies in the picture memory
    q=[IM[f'speak{i}'][1] for i in range(6)]; e=25; A0=at+90; main=A0+2*big; free={0:[main,1536],1:[1664,1792],2:[1920,1984]}; pos={}
    for n_,c in sorted([(f's{i}',q[i]) for i in range(6)]+[('eye',e)],key=lambda a:-a[1]):
        f=min((v[1]-v[0]-c,k) for k,v in free.items() if v[1]-v[0]>=c)[1]; pos[n_]=free[f][0]; free[f][0]+=c
    arr("speak_at","u16",[pos[f's{i}'] for i in range(6)]); H.append(f"#define SPARK_AT 2012\n#define FLIGHT_CHAIN {A0}\n#define FLIGHT_EYE {pos['eye']}"); print('places',pos,free)
    p3=Pal(WIRE); p3.c+=[LV[snap(hx(c))].tolist() for c in ('FFDB49','241220','FFB692','FFDBB6','B66D6D','6D3650','6D2449','6D4949')]
    d=np.hypot(*(np.mgrid[0:8,0:8]-3.5)); thing('spark0',np.where(d<1.3,10,np.where(d<2.3,9,0)),4,4); thing('spark1',np.where(d<1.,9,0),4,4); table("spark_",['spark0','spark1']); pals("pal_flight",[cat,p1,p2,p3])
