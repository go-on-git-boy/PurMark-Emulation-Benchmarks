-- title: TIC-80 Engine Benchmark
-- author: benchmark project
-- desc: four scenes of fixed steps, the same on every run
-- script: lua
-- license: PolyForm Noncommercial 1.0.0
W,H=240,136 fl=math.floor
sc,st,seed,ha=0,0,4711,2166136261
-- sine of an angle 0..1, made of plain sums so that every computer gets the same
function sn(a) a=(a%1)*2-1 local p=4*a*(1-(a<0 and -a or a)) return -(.225*(p*(p<0 and -p or p)-p)+p) end
function cs(a) return sn(a+.25) end
function rn(n) seed=(seed*1103515245+12345)&0x7fffffff return (seed>>12)%n end
function mark(v) ha=((ha~(fl(v)&0xffffffff))*16777619)&0xffffffff ha=ha~(ha>>13) end
function txt(s,y,c,k) k=k or 1 local w=print(s,0,-20,0,true,k) print(s,(W-w)//2+1,y+1,1,true,k) print(s,(W-w)//2,y,c,true,k) end
-- a figure from the sheet, w by h points large, feet at x,y
function fig(f,x,y,h,z,flip)
 local u,v,uw,vh=f[1],f[2],f[3],f[4] local w=h*uw/vh local x0,x1,y0,y1=x-w/2,x+w/2,y-h,y
 if x1<0 or x0>W or y1<0 or y0>H or h>400 then return end
 local a,b=u,u+uw if flip then a,b=b,a end
 if z then ttri(x0,y0,x1,y0,x0,y1,a,v,b,v,a,v+vh,0,0,z,z,z) ttri(x1,y0,x1,y1,x0,y1,b,v,b,v+vh,a,v+vh,0,0,z,z,z)
 else ttri(x0,y0,x1,y0,x0,y1,a,v,b,v,a,v+vh,0,0) ttri(x1,y0,x1,y1,x0,y1,b,v,b,v+vh,a,v+vh,0,0) end
end
WR,WB,BE,RO={},{},{},{}
for i=0,3 do WR[i]={i*24,128,24,32} WB[i]={i*24,160,24,32} end
for i=0,1 do BE[i]={i*32,192,32,24} RO[i]={i*24,216,24,32} end
CAR={64,192,40,24} TREE={48,216,32,40} SHIP={80,216,48,28} SAUC={96,128,32,18} FALL={96,148,32,16} LAMP={104,164,10,28} SHOT={96,64,16,16} GUN={0,88,32,40}
BL={} for i=0,3 do BL[i]={i*24,64,24,24} end
T,S={},{}
function far(a,b) return a.z>b.z or (a.z==b.z and a.n<b.n) end
function skyd() for y=0,H-1,4 do rect(0,y,W,4,({9,9,9,10,10,10,11,11,11,11,12,12})[1+y*12//H]) end end

-- FLIGHT: a land of slopes in 3D
function hgt(i,j) i=i%32 j=j%32 return LAND[j*32+i+1] end
function flight0() T={} for i=1,56 do T[i]={x=rn(5000)-2500,y=rn(5000)+300,h=rn(340)+120,a=rn(1000)/1000,k=i%3,hot=0,n=i} end end
function flight()
 local yaw=sn(st/630)*.06 local cx,cy=st*3,st*9 local c,s=cs(yaw),sn(yaw) local CH,F,hor=430+60*sn(st/300),150,50+6*sn(st/210) local G=160
 cls(9) for y=0,fl(hor)+20,3 do rect(0,y,W,3,y<hor*.4 and 9 or y<hor*.8 and 10 or 11) end
 local i0,j0=fl(cx/G),fl(cy/G) local P={}
 for j=0,33 do local r={} P[j]=r for i=-20,21 do local x,y=(i0+i)*G-cx,(j0+j)*G-cy local z=x*s+y*c local X=x*c-y*s local h=hgt(i0+i,j0+j) if z<60 then z=60 end local k=F/z r[i]={W/2+X*k,hor+(CH-h)*k,z,h} end end
 for j=32,0,-1 do local a,b=P[j],P[j+1] for i=-20,20 do local p,q,r,t=a[i],a[i+1],b[i],b[i+1] local xm=p[1]<q[1] and p[1] or q[1] if b[i+1][3]>90 and p[1]<W+40 and q[1]>-40 then
  local function tr(u,v,w) local h=u[4]+v[4]+w[4] local l=(v[4]-u[4])+(w[4]-u[4]) local col if h<=6 then col=((i0+i+j0+j)%2==0) and 9 or 10 elseif h<60 then col=4 elseif h>520 then col=l>0 and 12 or 13 elseif h>400 then col=l>0 and 14 or 15 else col=l>20 and 5 or l<-20 and 7 or 6 end tri(u[1],u[2],v[1],v[2],w[1],w[2],col) end
  tr(p,q,t) tr(p,t,r) if (i0+i)*7%5==1 and (j0+j)*3%4==1 and p[4]>20 and p[4]<130 and p[3]>90 then fig(TREE,p[1],p[2]+2,130*F/p[3]) end end end end
 local D={}
 for i,t in ipairs(T) do t.a=t.a+(t.k==0 and .008 or -.006) t.y=t.y-6 if t.hot>0 then t.hot=t.hot-1 end if t.y<200 or t.hot==1 then t.y=5200 t.x=rn(5000)-2500 t.hot=0 end
  local x,y=t.x+300*cs(t.a),t.y+240*sn(t.a) mark(x) mark(y) if y>150 then D[#D+1]={x=W/2+x*F/y,y=hor+(CH-t.h-150)*F/y,h=(t.k==0 and 70 or 110)*F/y,z=y,f=t.hot>0 and BL[(20-t.hot)//5] or t.k==0 and SAUC or SHIP,n=i,l=sn(t.a)>0} end
  if rn(80)==0 then S[#S+1]={x=x,y=y,h=t.h,u=rn(24)-12,v=t.k==0 and -30 or 34,t=50} end end
 for i=#S,1,-1 do local q=S[i] q.x=q.x+q.u q.y=q.y+q.v q.t=q.t-1 local hit=q.t<1 or q.y<120 for _,t in ipairs(T) do local X,Y=t.x+300*cs(t.a),t.y+240*sn(t.a) if t.hot==0 and q.t<40 and X-q.x<70 and q.x-X<70 and Y-q.y<70 and q.y-Y<70 then t.hot=20 hit=true end end
  if hit then table.remove(S,i) else D[#D+1]={x=W/2+q.x*F/q.y,y=hor+(CH-q.h-170)*F/q.y,h=36*F/q.y+2,z=q.y,f=SHOT,n=100+i} end end
 table.sort(D,far) for _,d in ipairs(D) do fig(d.f,d.x,d.y,d.h,nil,d.l) end
end

-- RACE: a road, line by line, with a textured surface
function bend(d) return sn(d/9000)*2.2+sn(d/3700)*1.4 end
function hill(d) return sn(d/7000)*260+sn(d/2900)*110 end
function race0() T={} for i=1,48 do T[i]={y=300+i*150,x=(i*97%5-2)*46,v=17+i%7*1.4,a=rn(1000)/1000,n=i,k=i%4} end end
function race()
 cls(0) local pos=st*30 skyd() local X,Y,Z,V={}, {}, {}, {} local x,dx=0,0 local cam=40*sn(st/190) local h0=hill(pos)+150 local L=60 local o=pos%L local i0=pos//L
 for i=0,320 do local m=i*.75+bend(pos/6)*60 local y=54-(sn(m/170)*9+sn(m/61)*6+sn(m/23)*2) line(i,y-4,i,80,sn((m+2)/61)>sn(m/61) and 14 or 15) m=i*1.1+bend(pos/6)*110 y=60-(sn(m/90+.2)*7+sn(m/37)*4+sn(m/13)*2) line(i,y-2,i,80,sn((m+2)/37)>sn(m/37) and 7 or 8) end
 for i=0,150 do local z=i*L-o+40 if z<40 then z=40 end x=x+dx dx=dx+bend((pos+i*L)/6)*.55 local k=150/z X[i]=W/2+(x-cam)*k Y[i]=52+(h0-hill(pos+i*L))*k Z[i]=k V[i]=H end
 local low=H for i=0,150 do V[i]=low if Y[i]<low then low=Y[i] end end
 for i=149,0,-1 do local y1,y0=Y[i],Y[i+1] if y1>y0 then local w=(i0+i)%6<3 local a,b=X[i],X[i+1] local p,q=170*Z[i],170*Z[i+1] rect(0,y0,W,y1-y0+1,w and 6 or 5)
   tri(a-p*1.14,y1,b-q*1.14,y0,a+p*1.14,y1,w and 2 or 12) tri(b-q*1.14,y0,b+q*1.14,y0,a+p*1.14,y1,w and 2 or 12)
   if i<40 then tri(a-p,y1+1,b-q,y0-1,a+p,y1+1,15) tri(b-q,y0-1,b+q,y0-1,a+p,y1+1,15) local v=32+(i0+i)%2*16 ttri(a-p,y1,b-q,y0,a+p,y1,64,64-0,64,48,96,64,0,-1,1/Z[i],1/Z[i+1],1/Z[i]) ttri(b-q,y0,b+q,y0,a+p,y1,64,48,96,48,96,64,0,-1,1/Z[i+1],1/Z[i+1],1/Z[i])
   else local c=w and 14 or 15 tri(a-p,y1,b-q,y0,a+p,y1,c) tri(b-q,y0,b+q,y0,a+p,y1,c) end
   if w then tri(a-p*.03,y1,b-q*.03,y0,a+p*.03,y1,12) tri(b-q*.03,y0,b+q*.03,y0,a+p*.03,y1,12) end end
  local n=i0+i if n%2==0 and i>0 then for s=-1,1,2 do local f=(n//2*7+s*3)%5==0 and LAMP or TREE local k=Z[i] clip(0,0,W,fl(V[i])+1) fig(f,X[i]+s*(260+(n*13+s)%5*30)*k,Y[i]+1,(f==LAMP and 130 or 190)*k) end end
  for _,t in ipairs(T) do if fl((t.y-40+o)/L)==i and i>0 then clip(0,0,W,fl(V[i])+1) fig(CAR,X[i]+(t.x+20*sn(st*t.v/9000+t.a))*Z[i]*2.4,Y[i]+1,62*Z[i]) end end clip() end
 for _,t in ipairs(T) do t.y=t.y+t.v-30 if t.y<100 then t.y=t.y+24*300 end mark(t.y*8+t.x) end
end

-- CROWD: a wide square from above, full of figures
function crowd0() T={} for i=1,400 do T[i]={x=rn(520)+60,y=rn(420)+50,a=rn(8)/8,v=.5+rn(8)/10,t=rn(240),hot=0,n=i,k=i%4} end end
function crowd()
 local cx,cy=fl(200+180*sn(st/520)),fl(200+170*sn(st/410+.2)) cls(0) map(cx//8,cy//8,31,18,-(cx%8),-(cy%8)) local D={}
 for i,t in ipairs(T) do if t.hot>0 then t.hot=t.hot-1 if t.hot==0 then t.x=rn(2)*570+34 t.y=rn(400)+60 end else t.x=t.x+cs(t.a)*t.v t.y=t.y+sn(t.a)*t.v if t.x<30 or t.x>610 or t.y<40 or t.y>500 then t.a=(t.a+.5)%1 t.x=t.x<30 and 32 or t.x>610 and 608 or t.x t.y=t.y<40 and 42 or t.y>500 and 498 or t.y end t.t=t.t-1
   if t.t<0 then t.t=70+rn(200) t.a=rn(16)/16 S[#S+1]={x=t.x,y=t.y,u=cs(t.a)*4,v=sn(t.a)*4,t=50,h=0} end end
  mark(t.x*16) mark(t.y*16) local x,y=t.x-cx,t.y-cy if x>-20 and x<W+20 and y>-4 and y<H+36 then D[#D+1]={z=-y,x=x,y=y,n=i,f=t.hot>0 and FALL or t.k==3 and BE[(st+i*3)//8%2] or t.k==1 and WB[(st+i*3)//7%4] or WR[(st+i*3)//7%4],h=t.hot>0 and 16 or t.k==3 and 24 or 32,l=cs(t.a)<0} end end
 for i=#S,1,-1 do local q=S[i] q.x=q.x+q.u q.y=q.y+q.v q.t=q.t-1 local hit=q.t<1 if q.t<46 then for _,t in ipairs(T) do if t.hot==0 and t.x-q.x<11 and q.x-t.x<11 and t.y-q.y<12 and q.y-t.y<12 then t.hot=50 hit=true D[#D+1]={z=-9999,x=t.x-cx,y=t.y-cy,h=36,f=BL[1],n=500+i} break end end end if hit then table.remove(S,i) else D[#D+1]={z=-(q.y-cy),x=q.x-cx,y=q.y-cy-8,h=12,f=SHOT,n=300+i} end end
 table.sort(D,far) for _,d in ipairs(D) do if d.f~=SHOT and d.f~=BL[1] then elli(d.x,d.y,9,3,15) end fig(d.f,d.x,d.y,d.h,nil,d.l) end
end

-- BATTLE: a maze in 3D with textured walls
function wall(x,y) return MAZE[fl(y)*MN+fl(x)+1] or 1 end
function battle0() T={} for i=1,#BOTS//2 do T[i]={x=BOTS[i*2-1]+.5,y=BOTS[i*2]+.5,a=rn(1000)/1000,t=40+rn(90),hot=0,n=i,k=i%3} end yaw=nil end
function battle()
 local s=st*(#WAY//2-2.1)/630 local i=fl(s) local f=s-i local function at(q) local i=fl(q) local f=q-i i=i*2+1 if i>#WAY-3 then i=#WAY-3 f=1 end return WAY[i]*(1-f)+WAY[i+2]*f+.5,WAY[i+1]*(1-f)+WAY[i+3]*f+.5 end
 local cx,cy=at(s) local tx,ty=at(s+.9) tx=tx-cx ty=ty-cy if not yaw then yaw=ty>0 and .25 or 0 end
 local cr,dt=cs(yaw)*ty-sn(yaw)*tx,cs(yaw)*tx+sn(yaw)*ty yaw=yaw+(dt<0 and (cr>0 and .011 or -.011) or cr*.014)
 local c,sy=cs(yaw),sn(yaw) local F=120 local hor=68+1.5*sn(st/24) cls(0)
 for y=0,67,4 do rect(0,hor-68+y,W,4,y<36 and 15 or y<56 and 1 or 0) rect(0,hor+64-y,W,4,y<30 and 14 or y<52 and 15 or 1) end
 for i=0,35 do local e=5+i*2 local z=F*.5/e local a,b=z*32,z*32*W/2/F local u,v=cx*32+c*a,cy*32+sy*a local ux,uy=sy*b,-c*b
  for k=0,1 do local y0=k==0 and hor+e or hor-e-2 local o=k==0 and 256 or 1248 local u0,v0,u1,v1=u+ux+o,v+uy+192,u-ux+o,v-uy+192 ttri(0,y0,W,y0,0,y0+2,u0,v0,u1,v1,u0,v0,1) ttri(W,y0,W,y0+2,0,y0+2,u1,v1,u1,v1,u0,v0,1) end end
 local function pr(x,y) x=x-cx y=y-cy return x*c+y*sy,y*c-x*sy end
 local function face(x0,y0,x1,y1,t) local z0,X0=pr(x0,y0) local z1,X1=pr(x1,y1) local u0,u1=0,32 if z0<.08 and z1<.08 then return end if z0<.08 then local k=(.08-z0)/(z1-z0) X0=X0+(X1-X0)*k u0=32*k z0=.08 elseif z1<.08 then local k=(.08-z1)/(z0-z1) X1=X1+(X0-X1)*k u1=32-32*k z1=.08 end
  local a,b=F/z0,F/z1 local xa,xb=W/2+X0*a,W/2+X1*b if (xa<0 and xb<0) or (xa>W and xb>W) then return end local U=(t-1)*32 u0=U+u0 u1=U+u1-.01 a=a*.5 b=b*.5
  ttri(xa,hor-a,xb,hor-b,xa,hor+a,u0,0,u1,0,u0,31.99,0,-1,z0,z1,z0) ttri(xb,hor-b,xb,hor+b,xa,hor+a,u1,0,u1,31.99,u0,31.99,0,-1,z1,z1,z0) end
 local ix,iy=fl(cx),fl(cy) local R=7
 for y=iy-R,iy+R do for x=ix-R,ix+R do if x>=0 and y>=0 and x<MN and y<MN then local t=wall(x,y) if t>0 then local z=pr(x+.5,y+.5) if z>-.8 then
  if cy<y and wall(x,y-1)==0 then face(x,y,x+1,y,t) end if cy>y+1 and wall(x,y+1)==0 then face(x+1,y+1,x,y+1,t) end if cx<x and wall(x-1,y)==0 then face(x,y+1,x,y,t) end if cx>x+1 and wall(x+1,y)==0 then face(x+1,y,x+1,y+1,t) end end end end end end
 local function bb(f,x,y,h,e) local z,X=pr(x,y) if z>.25 then local k=F/z fig(f,W/2+X*k,hor+e*k,h*k,z) end end
 for i,t in ipairs(T) do if t.hot>0 then t.hot=t.hot-1 else t.a=t.a+.005 end local x,y=t.x+.2*cs(t.a),t.y+.2*sn(t.a) mark(x*256+y*8192) local dx,dy=cx-x,cy-y local d=(dx<0 and -dx or dx)+(dy<0 and -dy or dy)
  if d<5 and t.hot==0 then t.t=t.t-1 if t.t<0 then t.t=45+rn(80) S[#S+1]={x=x,y=y,u=dx/d*.09,v=dy/d*.09,t=70} end end if d<8 then bb(t.hot>38 and BL[(50-t.hot)//4] or t.hot>0 and FALL or t.k==0 and WR[(st+i)//8%4] or RO[(st+i)//12%2],x,y,t.hot>0 and t.hot<39 and .35 or .78,.5) end end
 if st%16==0 then S[#S+1]={x=cx,y=cy,u=c*.16,v=sy*.16,t=60,own=true} end
 for i=#S,1,-1 do local q=S[i] q.x=q.x+q.u q.y=q.y+q.v q.t=q.t-1 mark(q.x*256) local hit=q.t<1 or wall(q.x,q.y)>0 if q.own then for _,t in ipairs(T) do if t.hot==0 and t.x-q.x<.3 and q.x-t.x<.3 and t.y-q.y<.3 and q.y-t.y<.3 then t.hot=50 hit=true end end end if hit then bb(BL[2],q.x-q.u,q.y-q.v,.5,.25) table.remove(S,i) else bb(SHOT,q.x,q.y,.14,.12) end end
 fig(GUN,150+3*sn(st/60),H+4+(st%16<4 and 4 or 0),60)
end

function tune() local q=st+sc*630 if q%7>0 then return end local n=q//7 local b=n//16%8 local r=({33,33,29,31,33,36,29,31})[(b+sc)%8+1]
 if n%2==0 then sfx(0,r-12+(n%8==6 and 12 or 0),12,0,11) end sfx(1,r+12+({0,7,12,15,12,7,3,7})[(n+b)%8+1],6,1,6) if n%16==0 or n%16==6 or n%16==10 then sfx(2,r+24+({0,7,12,15,12,7,3,7})[(n*3+b)%8+1],24,2,9) end if n%4==0 then sfx(3,n%8==0 and 24 or 60,8,3,n%8==0 and 13 or 8) end end
GO={flight,race,crowd,battle} BEG={flight0,race0,crowd0,battle0} NAME={"FLIGHT","RACE","CROWD","BATTLE"}
function back() for y=0,4 do for x=0,7 do spr(8,x*32,y*32,-1,1,0,0,4,4) end end rect(10,6,220,124,1) rectb(10,6,220,124,15) end
function TIC()
 if sc==0 then if st==0 then back() txt("TIC-80 ENGINE BENCHMARK",14,4) txt("FOUR SCENES OF ABOUT 10 SECONDS",30,12) txt("IT PLAYS BY ITSELF, NOTHING TO PRESS",40,12) txt("TAKE THE TIME WITH A WATCH FROM THE",56,4) txt("FIRST SCENE (FLIGHT) TO THE RESULTS",66,4) txt("VERSION 2",80,12) fig(WR[0],40,126,32) fig(BE[0],90,126,24) fig(CAR,145,126,24) fig(RO[0],200,126,32) end st=st+1 if st>=(MEASURE and 4 or 240) then sc=MEASURE or 1 st=0 end return end
 if sc<5 then if st==0 then S={} BEG[sc]() end GO[sc]() for i=st%37,W*H-1,997 do mark(pix(i%W,i//W)) end if st<150 then rect(60,2,120,11,1) txt("SCENE "..sc.." OF 4: "..NAME[sc],5,12) end tune() st=st+1 if st>=630 then sc=sc+1 st=0 end return end
 if st==0 then st=1 back() txt("TIC-80 ENGINE BENCHMARK",16,4) txt("AT FULL SPEED THE FOUR SCENES LAST",36,12) txt("42.0 SECONDS",46,12) txt("YOUR SPEED IN PER CENT =",62,4) txt("4200 / YOUR SECONDS BY WATCH",72,4) txt("SAME RUN CHECK "..string.format("%08X",ha),92,12) txt(ha==CHECK and "AS IT SHOULD BE" or "NOT AS IT SHOULD BE",102,4) txt("VERSION 2",116,12) end
end
