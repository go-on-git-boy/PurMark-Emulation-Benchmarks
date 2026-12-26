# scenes2.py : part of pack.py: CROWD, BATTLE, title, result page
# CROWD: the audience hops while it laughs and looks back at the end
hop=[(195+i*4,i%2+1) for i in range(10)]+[(235,0),(474,3)]+[(550+i*4,4-i%2) for i in range(12)]
def grid(m,x0,y0,w=8,h=16,sx=2,sy=2):
    o=np.zeros((h,w),np.uint8)
    for j in range(h):
        for i in range(w):
            q=m[max(0,y0+j*sy):max(0,y0+j*sy+sy),max(0,x0+i*sx):max(0,x0+i*sx+sx)]; o[j,i]=q.size>0 and q.mean()>=.5
    return o
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','a78')); from figs78 import marks
def track(P,Xf,Yf): # a place for each fourth step; P[t] None or (x,y)
    w=[]
    for t in range(0,605,4):
        p=P[min(599,t)]; w.append(0 if p is None else (max(1,min(167,int(round(p[0]))+8))<<8|max(0,min(104,int(round(p[1]))+8))))
    return out(['\tdw '+','.join('$%X'%v for v in w[i:i+16]) for i in range(0,len(w),16)]),Xf,Yf
def tracks(L): # [(number,track,attribute)]
    return [out(['\tdw %d,%s,$%X,$%X,$%X'%(n,t[0],t[1],t[2],a) for n,t,a in L]+['\tdw -1'])]
sc=Scene('crowd'); b,fill,fs=common(sc,'crowd',[(0,0),(1,0),(2,0),(0,1),(1,1)],lambda n:hop,[R['crowd',t] for t in mt],6,4,[],(),0)
M2=marks(2); wslot=60; assert max(sc.slot0)<wslot,max(sc.slot0)
def walkpic(t):
    big=shot(2,t,160,96,B(3),**A); c=big[...,3]>127; v=M2[t][('l',0,0)]; ax,ay=int(round(v[0])),int(round(v[1]*96/224)); y,x=np.where(c); y1=y.max()+1; cx=(x.min()+x.max()+1)//2; lum=big[...,:3].mean(2)
    x0,y0=cx-8,y1-32; return grid(c&(lum>45),x0,y0),grid(c&(lum<=45),x0,y0),x0-ax,y0-ay
WP={}; wt=[None]*600; lastk=None
for t in range(600):
    v=M2[t][('l',0,0)]
    if v[0]>150: continue
    kk=(0,int((t*1.6/60*8)%8)//2) if t<480 else (1,int(t*2.3/60*2*4)%4)
    if kk not in WP: WP[kk]=walkpic(t)
    p=WP[kk]; wt[t]=(int(round(v[0]))+p[2],int(round(v[1]*96/224))+p[3])
    if kk!=lastk:
        u=t
        while u in sc.ev and (sc.ev[u].get('mob') or len(sc.ev[u].get('card',[]))>18): u+=1
        sc.add(u,card=[(wslot+a*2+h,pb(p[a][h*8:h*8+8])) for a in (0,1) for h in (0,1)]); lastk=kk
f1=next(t for t in range(600) if wt[t]); 
for t in range(f1): # walks in from the side
    x=wt[f1][0]+(f1-t)*.45
    if x<158: wt[t]=(x,wt[f1][1])
sc.slot0.update({wslot+a*2+h:pb(WP[next(iter(WP))][a][h*8:h*8+8]) for a in (0,1) for h in (0,1)})
tr=track(wt,0x600,0x280); S.append(sc.write(b,tracks([(5,tr,0x1800|wslot<<3|(OR&7)),(4,tr,0x0800|(wslot+2)<<3|K)])))
# BATTLE
sc=Scene('battle'); base,fill,fs=common(sc,'battle',[((0,0,0,0),(0,0,0,0),f) for f in range(3)],lambda n:list(range(8,600,8)),[({},[])],10,0,[(32+i*24,32) for i in range(4)],(130,370),0)
cc,m=R['stage',0]; P=sorted({x[0] for x in cc.values()}-{BLANK,FULL}); exact(*P); sl={p:fs[i] for i,p in enumerate(P)}; rest=[s for s in fs if s not in sl.values()]
def v_(q,sl): p,f,b=q; return val(0,0,b) if p==BLANK else val(0,0,f) if p==FULL else val(sl[p],f,b)
for i,q in cc.items(): base[i]=v_(q,sl)
for p,s_ in sl.items(): sc.slot0[s_]=p
ks=next(q for q in rest if q%2==0 and q+1 in rest); kslot=[ks,ks+1]; pslot=[q for q in rest if q not in kslot]; print('battle stage',len(P),'players have',len(pslot))
poses=[R['players',t][0] for t in (60,75,90,105)]; pv=[]; allc=set().union(*[set(p) for p in poses])
for p in poses:
    Q=sorted({x[0] for x in p.values()}-{BLANK,FULL}); assert len(Q)<=len(pslot),(len(Q),len(pslot)); s2={q:pslot[i] for i,q in enumerate(Q)}; pv.append(([(s_,q) for q,s_ in s2.items()],{i:v_(p[i],s2) if i in p else base[i] for i in allc}))
for s_,q in pv[0][0]: sc.slot0[s_]=q
for i,v in pv[0][1].items(): base[i]=v
for e in sc.ev.values(): # the guitar hides a part of the eyes
    if e.get('cell'): e['cell']={i:v for i,v in e['cell'].items() if i not in cc}
for n in range(1,40):
    t=n*15+2; a,c=pv[n%4]; o_=pv[(n-1)%4][1]
    h=len(a)//2
    while (t in sc.ev and len(sc.ev[t].get('card',[]))+h>22) or (t+1 in sc.ev and (sc.ev[t+1].get('cell') or len(sc.ev[t+1].get('card',[]))+len(a)-h>22)): t+=1
    if t<599: sc.add(t,card=a[:h]); sc.add(t+1,card=a[h:],cell={i:v for i,v in c.items() if v!=o_[i]})
# the kittens that are the strings: two poses of one drawing, each in the colour and at the place it has on the Dreamcast
KIT=["..#..#.. ..####.. ..#..#.. ..####.. ##.##.## .######. ..####.. ..####.. ..####.. .##..##. ##....## ........ ........ ........ ........ ........",
     "..#..#.. ..####.. #.#..#.# ########  ..####.. ..####.. ..####.. ..####.. ..####.. ..#..#.. .##..##. ........ ........ ........ ........ ........"]
KP=[[pb(art(' '.join(k.split()[:8]),1,0)),pb(art(' '.join(k.split()[8:]),1,0))] for k in KIT]; exact(*KP[0],*KP[1])
M3=marks(3); L=[]
for h in (0,1): sc.slot0[kslot[h]]=KP[0][h]
for n in range(1,20):
    u=n*30+4
    while u in sc.ev and len(sc.ev[u].get('card',[]))>20: u+=1
    if u<600: sc.add(u,card=[(kslot[h],KP[n%2][h]) for h in (0,1)])
z={i:np.mean([M3[t][('t',i,0)][2] for t in range(600)]) for i in range(7)}
for n,i in enumerate(sorted(range(7),key=lambda i:-z[i])):
    a=shot(3,60,160,96,B(5),KIT=i,**A); rgb=a[...,:3][(a[...,3]>127)&(a[...,:3].mean(2)>40)].mean(0); s_=rgb.max()-rgb.min(); col=OR if s_>45 else WH if rgb.mean()>115 else GR; y,x=np.where(a[...,3]>127); v=M3[60][('t',i,0)]; ox,oy=(x.min()+x.max())/2-v[0]-8,(y.min()+y.max())/2-v[1]*96/224-6
    print('kitten',i,rgb.round(),col); P=[(M3[t][('t',i,0)][0]+ox,M3[t][('t',i,0)][1]*96/224+oy) for t in range(600)]
    L.append((n,track(P,0x600,0x180|(0x400 if n%2 else 0)),0x800|kslot[0]<<3|(col&7)|(0x1000 if col&8 else 0)))
S.append(sc.write(base,tracks(L)))
# title
def glyph(c): return pb(np.unpackbits(np.array(FONT[ord(c)-32],np.uint8)).reshape(8,8))
# the mascot on the console's own squares: black lines and edges are signs on orange, inner ears and eyes are figures that shine through behind the black
CAT={3:[(6,'####.### ####..## ####...# ####.... ####.... ####.... ###..... ###.....'),(13,None)],
     4:[(6,'###..... ###..... ###..... ##...... ##...... ##...... #....... #.......'),(7,'######## ######## .####### ...##### ......## ........ ........ ........'),(8,'######## ######## ######## ######## ######## ........ ........ ........'),(9,1),(10,1),(11,1),(12,'######## ######## #######. #####... ##...... ........ ........ ........'),(13,None)],
     6:[(6,'##...... #....... #....... #....... ........ ........ ........ ........'),(7,'........ ..###### .####### #......# ......## ......## #....### .#######'),(8,'........ ###..... ####.... ....#... ##....#. ##....#. ###..#.. #####...'),(9,'.')
        ,(10,'.'),(11,(6,7)),(12,(6,8)),(13,None)],
     7:[(6,'.'),(7,'.'),(8,'.'),(9,'RD .....### ....#### ....#### .....### ......## ........ ........ ........'),(10,'RD ###..... ####.... ####.... ###..... ##...... ........ ........ ........'),(11,'.'),(12,'.'),(13,'.')],
     8:[(6,'........ #....... #....... ##...... ###..... ####.... ######.. ########'),(7,'.'),(8,'........ ........ ........ #......# ##....## .##..##. ..####.. ...##...'),(9,(8,8)),(10,(8,8)),(11,(8,8)),(12,'.'),(13,None)]}
def flip(v): return ' '.join(r[::-1] for r in v.split())
sc=Scene('title'); sc.slot0={0:BLANK}; base=[val(0,0,K)]*200+[val(0,0,PU)]*40; sl={}; n=1
def slot_(p):
    global n
    if p==BLANK: return 0
    if p not in sl: sl[p]=n; sc.slot0[n]=p; exact(p); n+=1
    return sl[p]
for r_,L_ in CAT.items():
    D={x:v for x,v in L_}
    for x,v in L_:
        while not isinstance(v,str): v=flip(D[6]) if v is None else D[8] if v==1 else CAT[v[0]][{6:0,7:1,8:2}[v[1]]][1]
        if v=='.': base[r_*20+x]=val(0,0,OR); continue
        f_=RD if v.startswith('RD') else K; base[r_*20+x]=val(slot_(pb(art(v.replace('RD ',''),1,0))),f_,OR)
for x in range(5,15): base[100+x]=val(slot_(pb(art('######## ######## ######## ######## .####### .####### .###.### ........',1,0))),YE,K)
def say(t,row,col,f,b_):
    for i,c in enumerate(t):
        if c!=' ': base[row*20+col+i]=val(slot_(glyph(c)),f,b_)
say('EMULATION BENCHMARKS',2,0,WH,K); say('INTELLIVISION',9,3,WH,K); say('YOU ARE BEING',10,3,YE,PU); say('MEASURED',11,6,YE,PU); say('V3',11,0,WH,PU)
g=shot(4,120,160,96)[...,:3].astype(int); lg=(g[2:16,48:112].max(2)>150)&(g[2:16,48:112,0]>g[2:16,48:112,2]+60); q=np.zeros((16,64),np.uint8); q[1:15]=lg
for y in (0,1):
    for x in range(8): base[y*20+6+x]=val(slot_(pb(q[y*8:y*8+8,x*8:x*8+8])),YE,K)
print('title signs',n); f0=(n+1)//2*2
EAR=art('........ .....#.. ....##.. ...###.. ..####.. ..#####. .######. .######. .####### ........ ........ ........ ........ ........ ........ ........',1,0); lw=np.zeros((16,8),np.uint8)
IRIS=art('........ ........ ........ .######. .######. .######. ..####.. ........ ........ ........ ........ ........ ........ ........ ........ ........',1,0)
for x in range(8):
    for y0,dy in ((1,.5),(8,-.1),(14,-.7)): lw[int(np.clip(round(y0+dy*x),0,15)),x]=1
for i,g_ in enumerate((EAR,IRIS,lw)): sc.slot0[f0+2*i]=pb(g_[:8]); sc.slot0[f0+2*i+1]=pb(g_[8:])
assert f0+6<=64,f0; FL=[(51,24,1,1,0,RD,1),(101,24,1,1,0,RD,0),(55,48,2,1,1,GN,0),(87,48,2,1,1,GN,0),(26,48,2,1,2,GR,0),(118,48,2,1,2,GR,1)]
mm=out(['\tdw '+','.join('$%X'%v for v in a) for a in ([x+8|0x200|(0x400 if w==2 else 0) for x,y,w,h,q,c,m in FL],[y+8|0x80|0x100|(0x400 if m else 0) for x,y,w,h,q,c,m in FL],[0x2800|(f0+2*q)<<3|(c&7)|(0x1000 if c&8 else 0) for x,y,w,h,q,c,m in FL])]); sc.nm=len(FL)
sc.add(0,mob=mm); S.append(sc.write(base))
# result page
sc=Scene('res'); sc.slot0={0:BLANK}; base=[val(0,0,RD)]*240; sl={}; n=1
tooth=pb(art('#......# #......# #......# #......# #......# #......# #......# .######.',1,0))
def line(t,row,col,f,l=None,w=None):
    for i in range(w or len(t)): base[row*20+(col if l is None else l)+i]=val(0,0,K)
    say(t,row,col,f,K)
w22=np.zeros((8,160),np.uint8)
for i,ch in enumerate('YOU HAVE BEEN MEASURED'):
    gl=np.unpackbits(np.array(FONT[ord(ch)-32],np.uint8)).reshape(8,8); w22[:,3+i*7:3+i*7+7]|=gl[:,:7]
for i in range(20): base[i]=val(slot_(pb(w22[:,i*8:i*8+8])),YE,K)
line('SCENE   FPS  LOWEST',1,1,WH,0,20)
for k_,t in enumerate(('FLIGHT','RACE','CROWD','BATTLE')): line(t,2+k_,1,WH,0,20)
for c_ in range(20): base[6*20+c_]=val(slot_(tooth),RD,WH)
line('SPEED = 4193/SECONDS',7,0,YE); line('THAT IS ALL OF YOU.',8,1,RD,0,20); line('SAME RUN CHECK',9,3,WH,1,18); line(' '*10,10,5,WH); line('AS IT SHOULD BE',11,2,WH,1,17)
for c_ in '0123456789ABCDEF.NOT': slot_(glyph(c_))
print('result signs',n); assert n<=64; DIG=[sl[glyph(c)] for c in '0123456789ABCDEF.']; WHv=lambda s_: val(s_,WH,K)
NOTL=cells({220+i:WHv(sl[glyph(c)]) if c!=' ' else val(0,0,K) for i,c in enumerate('NOT AS IT SHOULD BE ')})
S.append(sc.write(base))
