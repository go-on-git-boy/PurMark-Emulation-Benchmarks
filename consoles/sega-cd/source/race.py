# ==== RACE: a road made of tongue between teeth; every car is driven by a smaller car
def race():
    N=601; cx=lambda z:7*np.sin(z*.00557*2*math.pi)+z*z*.0011; cy=lambda z:1.4*np.sin(z*.0119*2*math.pi); ZX,ZY=192.,384*224/480; tp=math.tan(.017*2*math.pi); CX=float(cx(-12.))
    # the road straightened: which place lies on which line, and how wide it is there. The bend is put back by the game, line by line
    zs=np.arange(-13.4,30,.01); D=(zs+13.5)*math.cos(.017*2*math.pi)-math.sin(.017*2*math.pi)*(cy(zs)+1.2-5.4); Yv=math.cos(.017*2*math.pi)*(cy(zs)+1.2-5.4)+math.sin(.017*2*math.pi)*(zs+13.5); sy=112-Yv/D*ZY; F=int(np.ceil(sy.min())); FIRST=F//8*8; print('road from line',F,FIRST)
    top=int(np.argmin(sy)); line=[]; 
    for y in range(FIRST,224): k=int(np.argmin(np.abs(sy[:top]-(y+.5)))) if y>=F else top; line.append((zs[k],D[k]))
    H_=224-FIRST; W2=256; im=[np.zeros((H_,W2,4)) for v_ in range(2)]; n_=np.zeros((2,H_)); fr=list(range(60,121)) # the master's own road, seen from the middle. Every line is taken from the steps in which a ridge lies there, and from those in which a dent does
    for s_,p in zip(fr,cut.draw([cut.scene(1,s_,2,noshadow=1) for s_ in fr],sets=[("noroll",2)])):
        p=p.astype(float); t_=s_*22/60
        for i,(z,d) in enumerate(line):
            c=math.cos(2*math.pi*(z+14+t_)/2.8)
            if abs(c)<.8: continue
            m_=160+(float(cx(z))-CX)*ZX/d; x_=np.clip(np.round(m_)+np.arange(-W2//2,W2//2),-1,320).astype(int); q=np.zeros((W2,4)); ok=(x_>=0)&(x_<320); q[ok]=p[FIRST+i,x_[ok]]; w_=(q[:,3]>127)[:,None]; im[c<0][i]+=np.concatenate([q[:,:3]*w_,w_],1); n_[int(c<0),i]+=1
    for v_ in range(2):
        q=im[v_]; e=q[...,3]>n_[v_][:,None]*.4; q[...,:3]/=np.maximum(q[...,3:],1); q[...,3]=e*255
    ro=Pal(); 
    # the sky
    sk=cut.draw([cut.scene(1,300,1<<24)],sets=[("noroll",2)])[0][...,:3].astype(float); W_=64; sky=sk[:,100:100+W_].copy()
    for k in range(16): t=k/16; sky[:,k]=sky[:,k]*t+sk[:,100+W_+k]*(1-t)
    rd=Pal([hx(c) for c in ('240024','490024','6D2449','922449','924949','B64949','240000','490000','6D2424')]); s=Squares(1); m=s.map(near_(sky,rd,30),1); m,=fewer(s,[m],84,rd); m=np.tile(m,(1,8)); m=np.concatenate([m,m[-4:]]); data("race_t",s.bytes()); data("race_m",words(m)); n0=len(s.t)
    # teeth beside the road, as large as they are at these distances
    DT=[7.8,9.7,12.2,15.4]; O=[]
    for d in DT: z=d-13.5; O+=cut.seen_from(1,'tooth',(-8.6,float(cy(z)),z),(0,5.4,-13.5),0,.017,384,160,160,n=1,a=.5,b=.12)
    tt=[solid_(p) for p in cut.draw(O,1)]; O=[]
    for d in DT: z=d-16.; O+=cut.seen_from(1,'tooth',(-8.6+float(cx(z)-cx(z+2.5)),float(cy(z)),z),(0,5.4,-13.5),0,.017,384,320,320,n=0,a=.5,b=.12)
    pj=lambda x,y,z:(lambda D_:(x/D_*192,-(math.cos(.017*2*math.pi)*(y-5.4)+math.sin(.017*2*math.pi)*(z+13.5))/D_*179.2))(-math.sin(.017*2*math.pi)*(y-5.4)+math.cos(.017*2*math.pi)*(z+13.5))
    for d,t_,q in zip(DT,tt,cut.draw(O,1)): # what the next nearer one hides is left out
        z=d-13.5; a_=pj(-8.6,float(cy(z)),z); b_=pj(-8.6+float(cx(z-2.5)-cx(z)),float(cy(z-2.5)),z-2.5); h_=np.zeros((160,160),bool); dx,dy=round(b_[0]-a_[0])+80-160,round(b_[1]-a_[1])+80-160
        yy,xx=np.mgrid[0:160,0:160]; Y_,X_=yy-dy,xx-dx; ok=(Y_>=0)&(Y_<320)&(X_>=0)&(X_<320); h_[ok]=q[Y_[ok],X_[ok],3]>128
        for k in range(1): h_[1:-1,1:-1]&=h_[2:,1:-1]&h_[:-2,1:-1]&h_[1:-1,2:]&h_[1:-1,:-2]
        t_=t_.astype(float); tt[DT.index(d)]=t_; t_[h_]=0; o_=t_[...,3]>128; hi=(t_[...,0]>150)&o_; m_=t_[hi][:,:3].mean(0); t_[hi,:3]=np.clip(m_*1.02+(t_[hi,:3]-m_)*1.35,0,255); e_=o_&hi; e_[:,1:]&=~o_[:,:-1]; e_|=o_&hi&~np.roll(o_,-1,1); t_[e_,:3]*=.72
    from PIL import Image as I_; w_=I_.new('RGB',(800,160),(0,90,90))
    for k,t_ in enumerate(tt): w_.paste(I_.fromarray(t_.astype(np.uint8)[...,:3]),(k*160,0),I_.fromarray((t_[...,3]>128).astype(np.uint8)*255))
    w_.save('/tmp/teeth.png')
    ro.fill([im[0],im[1],im[1],tt[1],tt[2]],chroma=2.); s=Squares(1+n0); mm=[]
    for q in im: idx=index(q,ro,dith=20); mm.append(s.map(idx,0))
    mm=fewer(s,mm,290,ro); ROW=(224-FIRST+7)//8; full=[]
    for a in mm: b=np.zeros((ROW,64),int); hh=a.shape[0]; b[:hh,16:48]=a; full.append(b)
    data("road_t",s.bytes()); data("road_m",words(np.concatenate(full))); at=1+n0+len(s.t); print('sky',n0,'road',len(s.t),'next',at)
    sway=[]; stripe_=[]
    for k in range(33): sway+=[v for z,d in line for v in (round((float(cx(z))-CX)*ZX/d-96-(k-16)/16*1.2*ZX/d)&0xFFFF,0)]
    for k in range(51): stripe_+=[(0 if math.cos(2*math.pi*((z+14)/2.8+k/51))>0 else 256-FIRST) for z,d in line]
    data("road_sway",words(sway)); data("road_stripe",words(stripe_)); H.append(f"#define ROAD_AT {1+n0}\n#define ROAD_ROWS {ROW}\n#define FIRST {FIRST}\n#define TOOTH_KINDS {len(DT)}\n#define ROAD_LINES {H_}")
    # what of a tooth can ever be seen beside the next one, which stands 2.5 nearer: the rest isn't drawn (a line has room for 320 points of things)
    kind=lambda d:max([k for k,e in enumerate(DT) if d<=0 or e<=d*1.12] or [0]); S_=[p[...,3]>127 for p in tt]; seen=[np.zeros((160,160),bool) for _ in tt]
    for ca in (-1.2,-.6,0,.6,1.2):
        for z in np.arange(-10.5,4.2,.05):
            def spot(z): d=z+13.5; X=160+(float(cx(z))-8.6-CX-ca)*ZX/d; Y=112-(float(cy(z))-5.4+.017*2*math.pi*d)*ZY/d; return kind(d),int(round(X)),int(round(Y))
            k,X,Y=spot(z); k2,X2,Y2=spot(z-2.5); v=S_[k].copy(); hid=S_[k2] if z-2.5>-12 else None
            if hid is not None:
                hid=hid[1:-1,1:-1]&hid[:-2,1:-1]&hid[2:,1:-1]&hid[1:-1,:-2]&hid[1:-1,2:]; hid=np.pad(hid,1); ys,xs=np.where(v); y_=ys+Y-Y2; x_=xs+X-X2; ok=(y_>=0)&(y_<160)&(x_>=0)&(x_<160); h_=np.zeros(len(ys),bool); h_[ok]=hid[y_[ok],x_[ok]]; v[ys[h_],xs[h_]]=False
            ys,xs=np.where(v); on=(xs-80+X>=0)&(xs-80+X<320)&(ys-80+Y>=0)&(ys-80+Y<224); seen[k][ys[on],xs[on]]=True
    print('teeth seen',[round(float((s_&q).sum()/q.sum()),2) for s_,q in zip(seen,S_)])
    for p,q in zip(tt,seen): p[~q]=0
    for i,p in enumerate(tt): thing(f'tooth{i}',index(p,ro,dith=10),80,80,tight=.1,each=9,fit=24)
    table("tooth_",[f'tooth{i}' for i in range(len(DT))]); arr("tooth_size","u8",[max([k for k,d in enumerate(DT) if d<=v/4*1.12] or [0]) for v in range(96)]); print('teeth',[IM[f'tooth{i}'][:2] for i in range(len(DT))]); tat=[]
    for i in range(len(DT)): tat.append(at); at+=IM[f'tooth{i}'][1]
    arr("tooth_at","u16",tat); arr("road_x","s16",[round(float(cx(z/8-14))*64) for z in range(0,400)]); arr("road_y","s16",[round((float(cy(z/8-14)))*64) for z in range(0,400)])
    # the far teeth and the finish line, a film; two rounds of the teeth are 41 steps
    far=[solid_(p,100) for p in cut.draw([cut.scene(1,s_,4) for s_ in range(41)],sets=[("noroll",2),("near",3.6),("mask",2)])]
    for i,p in enumerate(far): thing(f'far{i}',index(p,ro,dith=10),160,0,tight=.2,each=7,fit=3)
    table("far_",[f'far{i}' for i in range(41)]); fm=max(IM[f'far{i}'][1] for i in range(41)); H.append(f"#define FAR_AT {at}\n#define FAR_MOST {fm}"); at+=2*fm; print('far teeth',fm,'pieces',max(IM[f'far{i}'][0] for i in range(41)))
    # the towers of cars and the finish line: films, each held at the place where it stands
    cam=[p for p in cut.draw([cut.view(1,s_) for s_ in range(N)],sets=[("noroll",1)])]; put_camera("race_cam",[p[:12] for p in cam]); G=[p[20:44] for p in cam]
    pr=lambda s_,x,y,z:((lambda v,d:((v[0]*x+v[1]*y+v[2]*z+v[3])/d/2,(v[4]*x+v[5]*y+v[6]*z+v[7])/d*224/480))(cam[s_],cam[s_][8]*x+cam[s_][9]*y+cam[s_][10]*z+cam[s_][11]))
    z0=(-4.6,1,9,19,31,44); EV=(6,7,9,12,18,20); cp=Pal([hx('DB6D92')]); place=[]; raw=[]
    for i in range(6):
        fr=[min(600,s_+EV[i]//2) for s_ in range(0,601,EV[i])]; P_=[solid_(p,100) for p in cut.draw([cut.scene(1,s_,1<<(25+i)) for s_ in fr],sets=[("noroll",1)])]; raw.append((fr,P_))
    fi=[solid_(p,100) for p in cut.draw([cut.scene(1,s_,16) for s_ in range(5,601,10)],sets=[("noroll",1)])]; ey=[]
    for b,c in ((0,1.55),(.13,1.55),(-.13,1.55),(0,3.),(0,8.)): ey+=cut.seen_from(1,'eye',(float(cx(60.))-15,float(cy(60.))+19,60),(CX,5.4,-13.5),0,.017,384*11,48,48,b=b/1,c=c) if False else [cut.fig(1,'eye',a=-.02,b=b,c=c,w=40,h=40,zoom=11*ZX/73.5*20,cam=(0,0,-20))]
    ey=[solid_(e) for e in cut.draw(ey)]; cp.fill([raw[0][1][10],raw[1][1][30],raw[2][1][20],raw[0][1][60],fi[5],ey[0]])
    for s_ in range(N):
        T=s_/60
        for i in range(6): z=z0[i]+sin1(T*.07+i*.23)*2; l=(2.6 if i&1 else -2.6)+float(G[s_][i])*.45; place+=[round((float(cx(z))+l)*64),round((float(cy(z))+1.15-l*l*.022)*64),round(z*64)]
    data("towers",shorts(place)); H.append("static const u8 tower_steps[6]={%s};"%",".join(map(str,EV))); q=[]
    for i,(fr,P_) in enumerate(raw):
        for k,(s_,p) in enumerate(zip(fr,P_)):
            j=(min(s_,600)*6+i)*3; X,Y=pr(min(s_,600),*[place[j+a]/64 for a in range(3)]); thing(f't{i}_{k}',index(p,cp,dith=8),round(X),round(Y),tight=.3,each=6,fit=2)
        table(f'tower{i}_',[f't{i}_{k}' for k in range(len(P_))]); mx=max(IM[f't{i}_{k}'][1] for k in range(len(P_)))
        if i==3: low_=at; at=1724
        q.append((at,mx,max(IM[f't{i}_{k}'][0] for k in range(len(P_))))); at+=2*mx
    assert at<=1792; at=low_; H.append('#define TOWERS_N {%s}'%','.join(str(len(P_)) for fr,P_ in raw)); H.append("static const u16 tower_place[6][2]={%s};"%",".join("{%d,%d}"%v[:2] for v in q)); print('towers',q,'bytes',sum(IM[f't{i}_{k}'][1]*32 for i,(fr,P_) in enumerate(raw) for k in range(len(P_)))); fz=[]
    for s_ in range(N): d=s_/60*.09; d-=int(d); z=48-d*16+((d-.8)*80 if d>.8 else 0); fz+=[round(float(cx(z))*64),round((float(cy(z))+1)*64),round(z*64)]
    data("finish",shorts(fz))
    for k,p in enumerate(fi): s_=5+k*10; X,Y=pr(s_,*[fz[s_*3+a]/64 for a in range(3)]); thing(f'fin{k}',index(p,cp,dith=6),round(X),round(Y),tight=.3,each=5,fit=3)
    table("fin_",[f'fin{k}' for k in range(len(fi))]); fm=max(IM[f'fin{k}'][1] for k in range(len(fi))); H.append(f"#define FIN_AT {at}\n#define FIN_MOST {fm}"); at+=2*fm; print('finish',fm)
    for i,e in enumerate(ey): x0,y0,x1,y1=cap(e); thing(f'reye{i}',index(e[y0:y1,x0:x1],cp,dith=8),(x1-x0)//2,(y1-y0)//2)
    table("reye_",[f'reye{i}' for i in range(5)]); H.append(f"#define RACE_EYE 1920"); print("eye",max(IM[f'reye{i}'][1] for i in range(5))); assert at<=1536; arr("eye_xyz","s16",[round((float(cx(60.))-15)*64),round((float(cy(60.))+19)*64),60*64]); print('race ends',at)
    p3=Pal([hx('240024')]*6); p3.c+=[LV[snap(hx(c))].tolist() for c in ('FFDB49','241220','FFB6B6','DB9292')]; pals("pal_race",[ro,rd,cp,p3])
