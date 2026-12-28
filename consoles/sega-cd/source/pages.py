# ==== the title and the page with the results
def pages():
    a,b=cut.draw([cut.scene(4,120,0xffffffff)],sets=[("notext",1)])[0],cut.draw([cut.scene(4,120,0xffffffff)])[0]; p=a[...,:3].copy(); p[:33]=b[:33,:,:3]
    y_=np.arange(224)[:,None]; bg=a[:,2:3,:3].astype(int); back=(abs(p.astype(int)-bg).sum(2)<7)&(p.astype(int).sum(2)>=20-20) # behind the cat: three flat colours, between them a few lines take turns
    step_=lambda c:(y_>=c+9)|(y_>=c)&(y_<c+2)|(y_>=c+4)&(y_<c+7); lv=np.array([[0,0,0],[36.4,0,36.4],[72.9,0,36.4]])[step_(24).astype(int)+step_(150)]; p=np.where(back[...,None],np.broadcast_to(lv,p.shape),p).astype(np.uint8)
    lg=Pal([hx(c) for c in ('9280B6','240024','000000')]); lg.fill([b[4:32,90:225,:3],b[4:32,90:225,:3],p[:32]],chroma=.7); ct=Pal([hx('000000'),hx('240024'),hx('490024')]); ct.fill([p[70:200,90:230],p[60:200,40:280],p[32:]])
    idx=np.zeros((224,512),int); idx[:32,:320]=near_(p[:32],lg,0); idx[32:,:320]=near_(p[32:],ct,0); idx[:,320:]=idx[:,:1]; pl=np.zeros((28,64),int); pl[:4]=1; s=Squares(1); m=s.map(idx,pl); data("title_t",s.bytes()); data("title_m",words(m)); print('title',len(s.t))
    ink='240024'; pals("pal_title",[ct,lg,Pal([hx('FFFFDB'),hx(ink)]),Pal([hx('FF6D92'),hx(ink)])])
    j=cut.draw([cut.scene(5,300,0xffffffff)],sets=[("ink",1.04)])[0][...,:3].copy(); dark=(j.sum(2)<20)&(np.mgrid[0:224,0:320][0]>175)&(abs(np.mgrid[0:224,0:320][1]-160)<96); dark=np.stack([np.maximum.accumulate(dark[:,x]) for x in range(320)],1) if 1 else dark; j[dark]=(182,60,68) # the tongue below: the drawing program leaves it black, the console shows it red
    g=Pal([hx(c) for c in ('B6A4C8','000000','240024','FF6D92')]); g.fill([j]); s=Squares(360); idx=near(j,g.c[4:],0)+5; q=np.zeros((224,512),int); q[:,:320]=idx; m=s.map(q); data("jaw_t",s.bytes()); data("jaw_m",words(m)); print('mouth',len(s.t))
    pals("pal_result",[g]+[Pal([hx(c),hx('000000'),hx('240024')]) for c in ('FFDB24','FFFFDB','49DB92')])
