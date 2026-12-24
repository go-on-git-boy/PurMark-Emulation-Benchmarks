"""map.py: the one level of the Doom benchmark, four places in it. gives lumps and the way through it"""
import numpy as np, struct, random
from math import sin,cos,pi,hypot,atan2
from art import noise
V,Vi=[],{}; P=[]; T=[]; EDGE={}; BX=[]; WP=((5,5),(9,9))
def vert(x,y):
    k=(int(round(x)),int(round(y)))
    if k not in Vi: Vi[k]=len(V); V.append(k)
    return Vi[k]
def poly(pts,fh,ch,ff,cf='F_SKY1',light=208,spec=0,tag=0,wall='ROCK',top=None):
    """corners clockwise"""
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    if a>0: pts=pts[::-1]
    P.append(([vert(*p) for p in pts],(int(fh),int(ch),ff,cf,light,spec,tag),wall,top or wall))
def thing(x,y,ang,t,fl=7): T.append((int(x),int(y),int(ang),t,fl))
def line(a,b,spec,tag=0): u,v=vert(*a),vert(*b); EDGE[u,v]=EDGE[v,u]=(spec,tag)
def square(x,y,s,*a,**k): poly([(x,y),(x,y+s),(x+s,y+s),(x+s,y)],*a,**k)
rnd=random.Random(5)
# ---- FLIGHT: a ridge over a wide land, ships in the air
def flight(ox,oy):
    S=192; nx,ny=23,19; n=noise(nx,ny,8,21,3); f=noise(nx,ny,4,33,2); row=[9+int(round(2.4*sin(min(i,nx-5)*.3))) for i in range(nx)]; path=set()
    for i in range(nx):
        path.add((i,row[i]))
        if i: 
            for j in range(min(row[i-1],row[i]),max(row[i-1],row[i])+1): path.add((i,j))
    for j in range(ny):
        for i in range(nx):
            d=min(abs(j-q[1])+abs(i-q[0]) for q in path); h=int((n[j,i]*1.5-.2)*(330+8*d))//8*8; e=min(i,j,nx-1-i,ny-1-j); k=dict(wall='ROCK')
            if (i,j) in path: h=256; fl='SLAB'; k['wall']='STONE'
            elif h<72: h=40; fl='FWATER1'
            elif h>300: fl='SNOW'
            else: fl='GRASS' if f[j,i]>.45 else 'DIRT'
            if e==0 and (i,j) not in path: h=max(h,320); fl='SNOW'
            sec=9 if (i,j) in path and i%5==3 and j==row[i] else 0
            square(ox+i*S,oy+j*S,S,h,1200 if e else max(h+16,440),fl,light=176+int(f[j,i]*64)//8*8,spec=sec,**k)
            if (i,j) not in path and fl in('GRASS','DIRT') and rnd.random()<.24: thing(ox+(i+.5)*S,oy+(j+.5)*S,0,rnd.choice((43,54)))
    row_=row; c=lambda i:(ox+(i+.5)*S,oy+(row[i]+.5)*S); w=[]
    for i in range(nx):
        if i and row[i]!=row[i-1]: w.append((ox+(i+.5)*S,oy+(row[i-1]+.5)*S))
        w.append(c(i))
    for k,(x,y) in enumerate(w): 
        if k%2: thing(x,y,0,2014)
    for k in range(62):
        i=3+k*(nx-5)/62; a=rnd.random()*6.28; d=300+rnd.random()*900; x=ox+(i+.5)*S+cos(a)*200; y=oy+(9.5+2.4*sin(i*.3))*S+(d if k&1 else -d); y=min(max(y,oy+S*1.5),oy+S*(ny-1.5)); thing(x,y,180,3005 if k%3 else 3006)
    thing(*c(0),0,1); thing(w[0][0]+60,w[0][1],0,5); thing(w[0][0]+90,w[0][1],0,2004); thing(w[0][0]+120,w[0][1],0,17); return w
# ---- RACE: a road with bends and hills, cars that come towards you
def race(ox,oy,tag):
    n=60; L=96; a=0; x,y=ox,oy; C=[]
    for i in range(n+1):
        C.append((x,y,a)); a=.75*sin(i*.17)+.35*sin(i*.41); x+=L*cos(a); y+=L*sin(a)
    off=[-1000,-620,-330,-232,-200,-8,8,200,232,330,620,1000]; w=[]; hill=[int(26*sin(i*.2)+10*sin(i*.45+1))//4*4 for i in range(n+1)]; g=noise(n+1,12,6,8,3); X=[[(c[0]-o*sin(c[2]),c[1]+o*cos(c[2])) for o in off] for c in C]; BX.extend(X)
    for i in range(n):
        for k in range(11):
            h=hill[i]; side=abs(k-5)
            if k==5: f='LINEW' if i%2 else 'ROAD'
            elif side<=1: f='ROAD'
            elif side==2: f='KERBR' if i&1 else 'KERBW'; h+=4
            elif side==3: f='GRASS'; h+=8
            elif side==4: f='GRASS'; h+=16+int(g[k,i]*40)//8*8
            else: f='DIRT'; h+=48+int(g[k,i]*110)//8*8
            poly([X[i][k],X[i][k+1],X[i+1][k+1],X[i+1][k]],h,1100 if 0<k<10 else h+200,f,light=200+((i+k)&1)*8,spec=9 if k==5 and i%12==7 else 0,tag=tag if i<2 and k==5 else 0,wall='ROCK' if side>3 else 'STONE')
        cx,cy,ca=C[i]; w.append((cx,cy))
        if i%2==0:
            for s in(-1,1): 
                if rnd.random()<.8: o=s*(430+rnd.random()*120); thing(cx-o*sin(ca)+L/2*cos(ca),cy+o*cos(ca)+L/2*sin(ca),0,rnd.choice((43,54,43,2028)))
        if i>7 and i%2==1 and i<n-9: o=(-120,0,118)[(i//2)%3]; thing(cx-o*sin(ca)+48*cos(ca),cy+o*cos(ca)+48*sin(ca),(180+ca*180/pi)%360,16)
        if i%3==1: thing(cx-60*sin(ca),cy+60*cos(ca),0,2015)
    thing(C[0][0]+50,C[0][1],0,14); thing(C[0][0]+80,C[0][1],0,6); return w
# ---- CROWD: a square full of figures that fight each other
def crowd(ox,oy,tag):
    S=128; n=24; m=(n-1)/2
    for j in range(n):
        for i in range(n):
            d=max(abs(i-m),abs(j-m)); x,y=ox+i*S,oy+j*S; k=dict(light=224,wall='MARBLE'); h,c,f,cf=0,900,'SLAB','F_SKY1'
            if d>=n/2-1: h,c,f,cf=0,176,'WOODF','TECHC'; k['light']=160+((i+j)&1)*32
            elif d<1: h,f=96,'LAVA1'
            elif d<2: h,f=64,'SLAB'; k['light']=240
            elif d<3: h=32
            elif i in(5,18) and j in(5,18): h,f=200,'ROOF'; k['wall']='BRICK'
            elif i in(3,4,19,20) and 9<=j<=14: h,f=-24,'FWATER1'
            else: f='SLAB' if (i//2+j//2)&1 else 'GRASS'
            square(x,y,S,h,c,f,cf=cf,tag=tag if (i,j)==(1,12) else 0,spec=9 if (i,j) in((11,4),(18,11),(12,19)) else 0,**k)
            if d>=n/2-1 and (i+j)%3==0: thing(x+64,y+64,0,2028)
    k=0
    while k<150:
        a=rnd.random()*6.28; r=430+rnd.random()*880; x,y=ox+12*S+r*cos(a),oy+12*S+r*sin(a); i,j=int((x-ox)//S),int((y-oy)//S)
        if i in(5,18) and j in(5,18) or i<3 and abs(j-12)<3: continue
        if abs(r-780)<95 and a!=pi: continue
        if any(hypot(x-t[0],y-t[1])<72 for t in T[-200:]) or x-ox<200 or y-oy<200 or ox+n*S-x<200 or oy+n*S-y<200: continue
        thing(x,y,rnd.randrange(8)*45,(3001,3004,3003,3002,3001,3004)[k%6]); k+=1
    w=[(ox+1.5*S,oy+12.5*S)]+[(ox+12*S+780*cos(pi-t*2*pi*.8),oy+12*S+780*sin(pi-t*2*pi*.8)) for t in np.linspace(.03,1,24)]; thing(*w[0],0,14); thing(w[0][0]+48,w[0][1],0,13)
    for q in w[1::2]: thing(*q,0,2007)
    return w
# ---- BATTLE: a maze with robots
def battle(ox,oy,tag):
    n=19; S=160; g=[[1]*n for _ in range(n)]; st=[(1,1)]; g[1][1]=0
    while st:
        x,y=st[-1]; q=[(dx,dy) for dx,dy in((2,0),(-2,0),(0,2),(0,-2)) if 0<x+dx<n and 0<y+dy<n and g[y+dy][x+dx]]
        if not q: st.pop(); continue
        dx,dy=rnd.choice(q); g[y+dy//2][x+dx//2]=g[y+dy][x+dx]=0; st.append((x+dx,y+dy))
    for _ in range(46):
        x,y=rnd.randrange(1,n-1),rnd.randrange(1,n-1)
        if (x+y)&1: g[y][x]=0
    for (a,b) in((5,5),(13,5),(5,13),(13,13),(9,9)):
        for j in(-1,0,1):
            for i in(-1,0,1): g[b+j][a+i]=0
    walls=['BRICK','STONE','TECH','METAL','WOOD']; lamp=0
    for y in range(n):
        for x in range(n):
            if g[y][x]: continue
            z=(x//4+y//4*2)%5; room=any(max(abs(x-a),abs(y-b))<=1 for a,b in((5,5),(13,5),(5,13),(13,13),(9,9))); h=0 if not room else -16; f=['SLAB','DIRT','METALF','METALF','WOODF'][z]
            if room and (x,y) in((5,5),(13,5),(5,13),(13,13)): f='LAVA1' if x==5 else 'FWATER1'
            lit=(x*7+y*3)%5==0; square(ox+x*S,oy+y*S,S,h+((x*3+y*5)%3)*8,184 if room else 136+((x+y)%3)*8,f,'TECHC' if lit else ('METALF' if z in(2,3) else 'WOODF'),light=232 if lit else 128+((x*5+y*11)%4)*16,spec=(9 if (x+y)%9==4 and g[y][x]==0 and lamp%7==0 else [0,1,8,0,17,0,2][(x*3+y)%7]),tag=tag if (x,y)==(1,1) else 0,wall=walls[z]); lamp+=1
    # the way: the longest trip through the rooms
    from collections import deque
    def go(a,b):
        q=deque([a]); pr={a:None}
        while q:
            c=q.popleft()
            if c==b: break
            for dx,dy in((1,0),(0,1),(-1,0),(0,-1)):
                e=(c[0]+dx,c[1]+dy)
                if not g[e[1]][e[0]] and e not in pr: pr[e]=c; q.append(e)
        o=[]
        while c: o.append(c); c=pr[c]
        return o[::-1]
    way=[(1,1)]
    for t in WP+((n-2,n-2),): way+=go(way[-1],t)[1:]
    way=way[:25]
    near=set(way[:4]); k=0
    for y in range(n):
        for x in range(n):
            if g[y][x] or (x,y) in near or (x,y)==(n-2,n-2): continue
            if (x*7+y*13)%5<3 and (x,y) not in way: thing(ox+(x+.5)*S,oy+(y+.5)*S,rnd.randrange(8)*45,(9,9,3001,9)[k%4]); k+=1
            elif (x*3+y*5)%11==0 and (x,y) not in way: thing(ox+(x+.3)*S,oy+(y+.3)*S,0,2035)
    c=lambda q:(ox+(q[0]+.5)*S,oy+(q[1]+.5)*S); w=[c(q) for q in way]; a=atan2(w[1][1]-w[0][1],w[1][0]-w[0][0]); thing(*w[0],a*180/pi,14); thing(w[0][0]+20*cos(a),w[0][1]+20*sin(a),0,40)
    for q in w[1::4]: thing(*q,0,2008)
    ex,ey=way[-1]; return w,(ox+ex*S,oy+ey*S,S),way[-2]
A=flight(-15000,6000); B=race(-3000,2000,2); C=crowd(-12000,-4000,3); D,E,prev=battle(0,-9000,4)
# lines the player crosses: to the next place (39), and out at the end (52)
i=int((A[-1][0]+15000)//192); j=int((A[-1][1]-6000)//192); line((-15000+i*192,6000+j*192),(-15000+i*192,6192+j*192),39,2)
for k in range(11): line(BX[58][k],BX[58][k+1],39,3)
ci,cj=int((C[-1][0]+12000)//128),int((C[-1][1]+4000)//128); C.append((ci*128+64-12000,cj*128+64-4000))
for k in(-1,0,1):
    X,Y=ci*128-12000,cj*128-4000; Z=k*128
    line((X+Z,Y-128),(X+Z+128,Y-128),39,4); line((X+Z,Y+256),(X+Z+128,Y+256),39,4); line((X-128,Y+Z),(X-128,Y+Z+128),39,4); line((X+256,Y+Z),(X+256,Y+Z+128),39,4)
x,y,s=E; px,py=prev[0]*160,prev[1]*160-9000
if py==y: q=x if px<x else x+s; line((q,y),(q,y+s),52)
else: q=y if py<y else y+s; line((x,q),(x+s,q),52)
def build(tex=lambda p:p):
    edges={}
    for pi_,(vs,s,wl,tp) in enumerate(P):
        for a,b in zip(vs,vs[1:]+vs[:1]):
            if a!=b: edges.setdefault((min(a,b),max(a,b)),[]).append((pi_,a,b))
    par=list(range(len(P)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for k,e in edges.items():
        if len(e)==2 and P[e[0][0]][1]==P[e[1][0]][1] and P[e[0][0]][1][5]==0: par[f(e[0][0])]=f(e[1][0])
    sid={}; secs=[]
    for i in range(len(P)):
        r=f(i)
        if r not in sid: sid[r]=len(secs); secs.append(P[r][1])
    sides=[]; lines=[]
    def side(s,up,lo,mid): sides.append(struct.pack('<hh8s8s8sh',0,0,up.encode(),lo.encode(),mid.encode(),s)); return len(sides)-1
    for (a,b),e in edges.items():
        sp,tg=EDGE.get((a,b),(0,0))
        if sp==39 and len(e)==2:
            # figures only pass from the front side: the front is where the player comes from
            w={2:A,3:B,4:C}[tg][-1 if tg!=3 else 58]; z=lambda q:sum((sum(V[i][m] for i in P[q[0]][0])/len(P[q[0]][0])-w[m])**2 for m in(0,1))
            if z(e[0])<z(e[1]): e=e[::-1]
        p,u,v=e[0]; s0=sid[f(p)]
        if len(e)==1: lines.append(struct.pack('<hhhhhhh',u,v,1,0,0,side(s0,'-','-',P[p][2]),-1)); continue
        assert len(e)==2,(V[a],V[b]); q=e[1][0]; s1=sid[f(q)]
        if s0==s1 and not sp: continue
        w0,w1=P[p],P[q]; lo0=w1[2] if w1[1][0]>w0[1][0] else '-'; lo1=w0[2] if w0[1][0]>w1[1][0] else '-'; up0=w0[3] if w1[1][1]<w0[1][1] else '-'; up1=w1[3] if w0[1][1]<w1[1][1] else '-'
        lines.append(struct.pack('<hhhhhhh',u,v,6 if sp==39 else 4,sp,tg,side(s0,up0,lo0,'-'),side(s1,up1,lo1,'-')))
    kinds={}
    for t in T: kinds[t[3]]=kinds.get(t[3],0)+1
    return {'THINGS':b''.join(struct.pack('<hhhhh',*t) for t in T),'LINEDEFS':b''.join(lines),'SIDEDEFS':b''.join(sides),'VERTEXES':b''.join(struct.pack('<hh',*v) for v in V),'SECTORS':b''.join(struct.pack('<hh8s8shhh',s[0],s[1],s[2].encode(),s[3].encode(),s[4],s[5],s[6]) for s in secs)},kinds
