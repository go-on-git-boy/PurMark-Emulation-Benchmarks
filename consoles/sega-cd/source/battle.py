# ==== BATTLE: the band plays at its own funeral. What hangs on the strings of the guitar was somebody
def battle():
    N=601; W=(-192,0,1024,480); REF=[("noroll",2),("wide",1)]; cam=cut.draw([cut.view(3,s_) for s_ in range(N)],sets=[("noroll",1)]); put_camera("battle_cam",[c[:12] for c in cam]); ref=cut.draw([cut.view(3,0)],sets=REF)[0]
    def pr(c,x,y,z): d=c[8]*x+c[9]*y+c[10]*z+c[11]; return (c[0]*x+c[1]*y+c[2]*z+c[3])/d/2,(c[4]*x+c[5]*y+c[6]*z+c[7])/d*224/480,d
    bits=lambda *a: sum(1<<v for v in a)
    B=bits(1,2,6,27,17,18,21,23,24); FN=8; ES=list(range(0,600,6)); full=cut.draw([cut.scene(3,300+k*4,B|1<<20,w=512,h=224,win=W) for k in range(FN)],sets=REF)
    lit=cut.draw([cut.scene(3,v,B|1<<20,w=512,h=224,win=W) for v in (60,180,420,540)]+[cut.scene(3,v,B|1<<20|1<<22,w=512,h=224,win=W) for v in (60,180,420,540)],sets=REF); glow=np.mean([np.clip(lit[i+4][...,:3].astype(float)-lit[i][...,:3],0,255) for i in range(4)],0)*.55; glow*=np.clip((np.arange(224)[:,None,None]-50)/30,0,1)
    def lay(p): q=np.clip((p[...,:3].astype(float)+glow)*1.12,0,255); q[:,:96]=np.where(p[:,:96,3:]>128,q[:,:96],q[0,100]); q[:,416:]=np.where(p[:,416:,3:]>128,q[:,416:],q[0,100]); return q
    full=[lay(p) for p in full]; base=full[0]
    # the four screens, all the pictures of them, and the two fires: squares of their own
    EY=(9,14,23,41); FY=(14,20,22,42) # rows, columns
    eyes=[lay(p)[EY[0]*8:EY[1]*8,EY[2]*8:EY[3]*8] for p in cut.draw([cut.scene(3,v,B|1<<20,w=512,h=224,win=W) for v in ES],sets=REF)]
    dark=base.max(2)<999; p0=Pal([hx(v) for v in ('000000','240024','242424','492424','492449','6D2449','6D4949','924924','922449','B66D6D','B69292','FFDBB6','924949','929292')],n=14); p1=Pal(n=14); y_,x_=np.mgrid[0:224,0:512]; stage=np.concatenate([base[36:166,68:172].reshape(-1,3),base[160:224,60:460].reshape(-1,3),base[36:166,340:440].reshape(-1,3)]); hot=np.concatenate([eyes[0].reshape(-1,3),base[104:160,176:336].reshape(-1,3),base[104:160,176:336].reshape(-1,3),base[40:100,240:270].reshape(-1,3)])
    p1.fill([hot[None]]); blue=hx('246DDB'); yell=hx('DBDB49'); red_=hx('FF2449'); viol=hx('9249FF')
    P2={0:(p0,0,14),1:(p1,0,14)}; idx,pm=many(base,P2,18); s=Squares(1); m=np.array([[s.one(idx[y*8:y*8+8,x*8:x*8+8])|int(pm[y,x])<<13 for x in range(64)] for y in range(28)]); n_=len(s.t)
    own=np.zeros((28,64),bool); own[EY[0]:EY[1],EY[2]:EY[3]]=True; own[FY[0]:FY[1],FY[2]:FY[3]]=True
    m=thin(s,np.where(own,1,m),[((pm==0)&~own,p0,600),((pm==1)&~own,p1,90)]); at=1+len(s.t); data("battle_t",s.bytes())
    e_at=at; w_=EY[3]-EY[2]; seq=[]; pics=[]; E_=[]
    for k,e in enumerate(eyes): # only what changed is a new picture
        i=near_(e,p1,10); 
        if not pics or np.abs(e-was).mean()>10: pics.append(i); was=e
        seq.append(len(pics)-1)
    sq=lambda i: b"".join(pack(i[y:y+8,x:x+8].astype(np.uint8)) for y in range(0,i.shape[0],8) for x in range(0,i.shape[1],8))
    data("screens",b"".join(sq(i) for i in pics)); arr("screen_at","u8",seq); H.append(f"#define SCREEN_AT {e_at}\n#define SCREEN_BYTES {len(sq(pics[0]))}")
    for y in range(EY[0],EY[1]):
        for x in range(w_): m[y,EY[2]+x]=at|1<<13; at+=1
    f_at=at; fi=[many(p[FY[0]*8:FY[1]*8,FY[2]*8:FY[3]*8],{1:(p1,0,14)},14)[0] for p in full]; data("fires",b"".join(sq(i) for i in fi)); H.append(f"#define FIRE_AT {f_at}\n#define FIRE_BYTES {len(sq(fi[0]))}\n#define FIRES {FN}")
    for y in range(FY[0],FY[1]):
        for x in range(FY[3]-FY[2]): m[y,FY[2]+x]=at|1<<13; at+=1
    m=np.concatenate([m,m[27:28],m[27:28],m[:1],m[:1]]); data("battle_m",words(m)); print('stage',n_,'eyes',len(pics),'next',at)
    # the frame above, on the plane in front; its columns lean
    tr,=cut.draw([cut.scene(3,240,8,w=512,h=224,win=W,noshadow=1)],sets=REF); tr=solid_(tr,90); tr[168:]=0; tr[...,:3]=np.clip(tr[...,:3]*1.15,0,255)
    for i in range(12): X,Y,_=pr(ref,i*2.6-14.3,13.4,6.8); yy,xx=np.mgrid[0:224,0:512]; o_=np.hypot(xx-X-96,yy-Y)<2.6; tr[o_]=(255,225,190,255)
    s=Squares(at); tm=s.map(index(tr,p0,0,14,dith=6),0); tm,=fewer(s,[tm],64,p0) if len(s.t)>64 else (tm,); data("frame_t",s.bytes()); H.append(f"#define FRAME_AT {at}"); at+=len(s.t); print('frame',len(s.t)); zero=np.array(s.t).reshape(len(s.t),-1).any(1)
    tm=np.array([[v if zero[(v&0x7FF)-s.b] else 0 for v in r] for r in tm])
    # the audience, two rows of it
    TOP=196; au,=cut.draw([cut.scene(3,240,1<<7,w=512,h=248,win=(-192,0,1024,248*480/224),noshadow=1)],sets=REF); au=solid_(au,100)[TOP:TOP+40]; from PIL import Image as I_,ImageFilter as F2; au=au.astype(float); g_=au[...,:3].mean(2,keepdims=True); sm=np.array(I_.fromarray(g_[...,0].astype(np.uint8)).filter(F2.GaussianBlur(8))).astype(float)[...,None]; au[...,:3]=np.clip(au[...,:3]*1.12,0,255); au=au.astype(np.uint8)
    ks=[cut.scene(3,v,1<<5,noshadow=1) for v in range(25,601,50)]; kp=[cut.draw(ks,sets=[("noroll",1),("solo",i)]) for i in range(7)]; kp=[[solid_(p,100) for p in q] for q in kp]
    for q in kp:
        for p in q: p[...,:3]=np.clip(p[...,:3]*1.15,0,255)
    p2=Pal(n=14); p2.fill([au[:36]]+[q[5] for q in kp]+[q[1] for q in kp]); s=Squares(at); am=s.map(index(au,p2,0,14,dith=12),2); an=len(s.t); am,=fewer(s,[am],232,p2) if an>232 else (am,); data("pit_t",s.bytes()); H.append(f"#define PIT_AT {at}\n#define PIT_TOP {TOP}"); at+=len(s.t); print('audience',an,len(s.t))
    zero=np.array(s.t).reshape(len(s.t),-1).any(1); am=np.array([[v|0x8000 if zero[(v&0x7FF)-s.b] else 0 for v in r] for r in am]); mA=np.zeros((32,64),int); mA[:24]=tm[:24]; mA[24:29]=am; mA=np.roll(mA,-12,1); data("frame_m",words(mA)); H.append("#define PIT_ROW 24")
    # the cats on the strings
    fk=[]
    kt=lambda i,T,g: (lambda s_,e: (s_*3.05+g[i]*.8,3.75+e[i]+sin1(T*.3+i*.29)*.7,2.2+(i&1)*1.6))(i-3,(1.6,3.2,1.2,4.6,1.4,3,1.9))
    def hang(i,s_):
        T=s_/60; g=cam[s_][20:44] if len(cam[s_])>=44 else np.zeros(24); x,y,z=kt(i,T,g); l=T-1.2*i-1
        if l>0: y+=l*.12; z-=l*.12
        return x,y,z
    kat=[]
    for i in range(7):
        for k in range(12): X,Y=pr(cam[25+k*50],*hang(i,25+k*50))[:2]; thing(f'kit{i}_{k}',index(kp[i][k],p2,0,14,dith=8),round(X),round(Y),tight=.3,each=6,fit=4)
        table(f'kit{i}_',[f'kit{i}_{k}' for k in range(12)]); kat.append(max(IM[f'kit{i}_{k}'][1] for k in range(12)))
    print('cats',kat,'pieces',[max(IM[f'kit{i}_{k}'][0] for k in range(12)) for i in range(7)])
    pos=[]; rope=[]; G_=[c_[20:44] for c_ in cam]
    for s_ in range(N):
        for i in range(7): x,y,z=hang(i,s_); X,Y,_=pr(cam[s_],x,y,z); pos+=[round(X),round(Y)]
    for s_ in range(0,N,2): # the strings: from the guitar over the air to the cat
        for i in range(7): x,y,z=hang(i,s_); q_=i-3; tw=sin1(s_/60*5+i*.2)*.12; rope+=[round(v) for p_ in ((q_*.13,3.2+i*.12,10.4),(q_*2.2+tw,y+4.2+tw,6.4),(x,y+1.4,z)) for v in pr(cam[s_],*p_)[:2]]
    data("hang",shorts(pos)); data("rope",shorts(rope))
    # the players: what they do comes again after 30 steps
    pl=[cut.draw([cut.scene(3,300+k*3,1<<28,noshadow=1) for k in range(10)],sets=REF+[("solo",i)]) for i in range(4)]; pl=[[solid_(p,100) for p in q] for q in pl]
    for q in pl:
        for p in q: p[...,:3]=np.clip(p[...,:3]*1.2,0,255)
    p3=Pal(WIRE+[hx('241220')],n=13); p3.fill([pl[0][0],pl[1][0],pl[1][5],pl[2][0],pl[3][0]]); pp=((-7.4,7.6),(-4.4,5.4),(4.4,5.4),(7.4,7.6)); lat=[]
    for i in range(4):
        for k in range(10): X,Y=pr(ref,pp[i][0],0,pp[i][1])[:2]; thing(f'man{i}_{k}',index(pl[i][k],p3,0,13,dith=6),round(X),round(Y),tight=.3,each=6,fit=4)
        lat.append(max(IM[f'man{i}_{k}'][1] for k in range(10)))
    table("man_",[f'man{i}_{k}' for i in range(4) for k in range(10)]); print('players',lat,'pieces',[max(IM[f'man{i}_{k}'][0] for k in range(10)) for i in range(4)])
    H.append("static const s16 man_at[4][2]={%s};"%",".join("{%d,%d}"%(round(a*64),round(b*64)) for a,b in pp))
    # the lights: a beam of one colour in five slants. The colour is the last one of the four lists
    BL=8; ba=[]
    for k in range(5):
        y,x=np.mgrid[0:104,0:88]; c_=6+k*.16*y; h_=2+y*.055; th=np.tile(BAY+.5,(26,22)); d=np.clip(1-np.abs(x-c_)/h_,0,1); q=np.where(d*(.8-y/104*.42)>th,15,0); thing(f'beam{k}',q,6,0,tight=.6,each=4,fit=1); ba.append(IM[f'beam{k}'][:2])
    table("beam_",[f'beam{k}' for k in range(5)]); print('beams',ba)
    free=[[at,1536],[1664,1792],[1920,1984]]
    def place(n):
        for f in sorted(free,key=lambda f:f[1]-f[0]):
            if f[1]-f[0]>=n: f[0]+=n; return f[0]-n
        raise Exception('no room for %d: %s'%(n,free))
    big=sorted([(n,'k',i) for i,n in enumerate(kat)]+[(n,'m',i) for i,n in enumerate(lat)]+[(ba[k][1],'b',k) for k in range(5)],reverse=True); where={}; where['w']=place(150)
    for n,a,i in big: where[a,i]=place(n)
    arr("kit_at","u16",[where['k',i] for i in range(7)]); arr("man_sq","u16",[where['m',i] for i in range(4)]); arr("beam_at","u16",[where['b',i] for i in range(5)]); H.append(f"#define BATTLE_AT {where['w']}"); print('free',free)
    p0.c+=[red_]; p1.c+=[yell]; p2.c+=[blue]
    while len(p3.c)<14: p3.c.append([0,0,0])
    p3.c+=[viol]
    pals("pal_battle",[p0,p1,p2,p3])
    # how far each line of the stage goes aside, and the height of everything
    zs=np.arange(2.6,11,.02); Y=np.array([pr(ref,0,0,z)[1] for z in zs]); S_=max(range(N),key=lambda v:cam[v][3] if 0 else math.sin(v/60*.08*2*math.pi)); sf=math.sin(S_/60*.08*2*math.pi); sh=[]
    ax=lambda x,y,z:(pr(cam[S_],x,y,z)[0]-pr(ref,x,y,z)[0])/sf*64
    y0=float(Y.min()); fr=pr(ref,0,0,2.6)[1]
    for y in range(224):
        if y<y0: v=ax(0,6,11)
        elif y<164: v=ax(0,6,11)+(ax(0,0,3.0)-ax(0,6,11))*(y-y0)/(164-y0)
        elif y<fr: v=ax(0,0,3.0)
        else: v=ax(0,-1,2.6)
        sh.append(round(v))
    arr("stage_side","s16",sh); H.append(f"#define FRAME_SIDE {round(ax(0,13,7))}\n#define PIT_SIDE {round(ax(0,-1,-4))}")
    arr("stage_up","s8",[round(pr(c,0,4,9)[1]-pr(ref,0,4,9)[1]) for c in cam]); arr("frame_up","s8",[round(pr(c,0,13,7)[1]-pr(ref,0,13,7)[1]) for c in cam]); arr("pit_up","s8",[round(pr(c,0,-1,-4)[1]-pr(ref,0,-1,-4)[1]) for c in cam])
    c=cam[S_]; H.append(f"#define FRAME_LEAN {round((pr(c,8,13,7)[1]-pr(c,-8,13,7)[1])/(pr(c,8,13,7)[0]-pr(c,-8,13,7)[0])/sf*4096)}"); print('battle done')
