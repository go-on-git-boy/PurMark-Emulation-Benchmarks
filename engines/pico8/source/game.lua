-- pico-8 benchmark, version 2
-- four scenes of fixed steps, the same on every run. nothing to press
-- everything that counts for the check number is a whole number below 32768
hx="0123456789abcdef"
function val(s,i) -- two signs of a table as a number
 local a,b=sub(s,i*2+1,i*2+1),sub(s,i*2+2,i*2+2)
 return dig[a]*16+dig[b]
end
dig={}
for i=1,16 do dig[sub(hx,i,i)]=i-1 end
sn={} -- 256 steps a turn, -127 to 127
for i=0,255 do sn[i]=val(sine,i)-128 end
maze={}
for i=0,255 do maze[i]=dig[sub(mazes,i+1,i+1)] end
free={}
for i=0,47 do free[i]=val(frees,i) end
way={}
for i=0,#ways/2-1 do way[i]=val(ways,i) end
land={}
for y=0,127 do for x=0,127 do
 local h=sn[x*6%256]+sn[y*6%256]+sn[(x*2+y*6+40)%256]+flr(sn[(x*22+y*10)%256]/3)
 h=flr(h/4)+34
 if h>100 then h=100 end
 if h<8 then h=8 end
 land[y*128+x]=h
end end
function hue(h,o)
 if h<=8 then return 12-o*11*0 end
 if h<16 then return 15 end
 if h<46 then return 11-o*8 end
 if h<72 then return 4+o end
 return 6+o
end
shade={[12]=1,[1]=1,[15]=9,[11]=10,[3]=1,[4]=2,[5]=1,[6]=13,[7]=6}
hues={}
for h=0,140 do hues[h]=hue(h,0) hues[h+200]=hue(h,1) end
c0,c1,c2,c3=0,0,0,0
function mark(v)
 c0=(c0+v)%256 c1=(c1+c0)%256 c2=(c2+c1)%256 c3=(c3+c2)%256
end
seed=77
function rn(n) -- 0 to n-1, n up to 127
 seed=(seed*85+41)%256
 sed2=(sed2*37+seed)%251
 return flr((sed2*2+seed%2)%(n*4)/4)
end
sed2=5
function drop(t,i) -- takes one out of a list, the rest moves up
 local n=#t
 while i<n do t[i]=t[i+1] i=i+1 end
 t[n]=nil
end
fnt="0123456789"
function txt(s,y,c)
 local x=64-#s*2
 print(s,x+1,y+1,1) print(s,x,y,c)
end
function num(n) -- without a point, whatever the emulator thinks
 local s=""
 repeat
  local d=n%10
  s=sub(fnt,d+1,d+1)..s n=(n-d)/10
 until n<1
 return s
end
function fig(f,x,y,h) -- feet at x,y
 h=flr(h)
 if h<2 or h>150 then return end
 local w=flr(h*f[3]/f[4]) x=flr(x-w/2)
 if w<1 or x>127 or x+w<0 then return end
 sspr(f[1],f[2],f[3],f[4],x,flr(y)-h+1,w,h)
end
function sorted(d) -- farthest first
 for i=2,#d do
  local o=d[i] local j=i-1
  while j>0 and d[j].z<o.z do d[j+1]=d[j] j=j-1 end
  d[j+1]=o
 end
end

-- flight: land of columns, seen from a glider
function flight0()
 cx=0 cz=0 us={} sh={}
 for i=1,28 do us[i]={x=rn(100)*4-200,z=60+i*30,h=60+rn(40),a=i*37%256,k=i%2,hot=0} end
end
function flight()
 cx=flr(sn[st%256]/4)+sn[flr(st/3)%256] cz=cz+3
 for i=1,#us do
  local u=us[i]
  u.a=(u.a+3)%256
  if u.k==0 then u.z=u.z-4 else u.z=u.z-2 end
  if u.hot>0 then u.hot=u.hot-1 end
  if u.z<14 or u.hot==1 then u.z=880+rn(40) u.x=rn(100)*4-200 u.hot=0 end
  mark(u.x+sn[u.a]) mark(u.z)
 end
 if st%6==0 then
  local b=1
  for i=2,#us do if us[i].hot==0 and us[i].z>60 and us[i].z<us[b].z then b=i end end
  add(sh,{x=0,z=16,u=us[b],n=0})
 end
 for i=#sh,1,-1 do
  local s=sh[i] local u=s.u local tx=u.x+flr(sn[u.a]/4)
  s.z=s.z+14 s.n=s.n+1
  s.x=s.x+flr((tx-s.x)/5)
  mark(s.x) mark(s.z)
  if s.z>=u.z then
   if u.hot==0 and u.z<880 then u.hot=16 hits=hits+1 sfx(9,3) end
   drop(sh,i)
  elseif s.n>40 then drop(sh,i) end
 end
end
function flightd()
 local hor=42+flr(sn[flr(st/2)%256]/16)
 rectfill(0,0,127,hor+20,12) rectfill(0,flr(hor/3),127,hor+20,12)
 rectfill(0,flr(hor*2/3),127,hor+24,6) rectfill(0,hor-4,127,hor+30,7)
 circfill(96,14,9,10) circfill(96,14,6,7)
 local yb={} for i=0,127 do yb[i]=128 end
 local z=14 local d=3
 local bank=sn[(flr(st/3)+64)%256]/900
 while z<920 do
  local k=78/z local wz=flr((cz+z)/8)
  local row=wz%128*128
  local sx=z/88/16 local wx=(cx-z*.72)/8 local o=200
  for i=0,127 do
   local q=flr(wx)%128
   local h=land[row+q]
   local y=flr(hor+(128-h)*k+(i-64)*bank*.5)
   if y<yb[i] then
    if y<0 then y=0 end
    rectfill(i,y,i,yb[i]-1,hues[h+(q+wz)%2*o])
    if z>100 and h>8 then rectfill(i,y,i,y,shade[hues[h]]) end
    yb[i]=y
   end
   wx=wx+sx
  end
  z=z+d d=d*1.06
 end
 local l={}
 for i=1,#us do local u=us[i] local k=88/u.z
  add(l,{z=u.z,x=64+(u.x+sn[u.a]/4-cx*0)*k,y=hor+(100-u.h)*k,h=(u.k==0 and 18 or 22)*k,f=u.hot>0 and blast[4-flr((u.hot-1)/4)] or u.k==0 and saucer or ship}) end
 for i=1,#sh do local s=sh[i] add(l,{z=s.z,x=64+s.x*88/s.z,y=hor+66*78/s.z*(s.u.z-s.z)/(s.u.z+1)+(100-s.u.h)*88/s.z*s.z/(s.u.z+1),h=7*88/s.z,f=shot}) end
 sorted(l)
 for i=1,#l do local o=l[i] fig(o.f,o.x,o.y,o.h) end
 fig(glider,64+flr(sn[flr(st*3)%256]/20),124+flr(sn[st*5%256]/60),26)
end

-- race: road with bends and hills
function bend(n) return sn[n*3%256]+flr(sn[n*7%256]/2) end
function hill(n) return sn[n*4%256]*3+sn[n*11%256] end
function race0()
 pos=0 us={} px=0
 for i=1,28 do us[i]={z=i*90,x=(i%3-1)*60,v=9+i%5*2,k=i%2} end
end
function race()
 pos=pos+22
 if pos>=32000 then pos=pos-32000 end
 px=flr(sn[flr(st*1.5)%256]/3)
 for i=1,#us do local u=us[i]
  u.z=u.z+u.v-22
  if u.z<20 then u.z=u.z+2520 u.x=(rn(3)-1)*60 hits=hits+1 end
  mark(u.z) mark(u.x)
 end
 mark(px) mark(bend(flr(pos/32)))
end
function raced()
 local s0=flr(pos/32) local o=pos%32
 rectfill(0,0,127,90,12) rectfill(0,30,127,90,6) rectfill(0,46,127,90,7)
 local hxx=flr(pos/90+bend(s0)/20)
 for i=0,127 do local a=(i*2+hxx*2)%256
  local y=50-flr(sn[a]/14+sn[a*3%256]/24)
  rectfill(i,y,i,90,13)
  y=60-flr(sn[(a*2+90)%256]/20+sn[a*5%256]/34)
  rectfill(i,y,i,90,3)
 end
 local h0=hill(s0)*(32-o)/32+hill(s0+1)*o/32+150
 local xs,ys,ks,cl={},{},{},{}
 local x,dx=0,0 local n=92
 for i=0,n do
  local z=i*32-o+18 if z<14 then z=14 end
  local k=84/z
  xs[i]=64+(x-px)*k ys[i]=56+(h0-hill(s0+i))*k*.5 ks[i]=k
  dx=dx+bend(s0+i)/70 x=x+dx
 end
 local top=128
 for i=0,n do cl[i]=top if ys[i]<top then top=ys[i] end end
 for i=n-1,0,-1 do
  local y1,y0=flr(ys[i]),flr(ys[i+1])
  local w=(s0+i)%4<2
  if y0<y1 then
   if y0<0 then y0=0 end
   if y1>127 then y1=127 end
   local g=w and 3 or 11
   local dd=ys[i]-ys[i+1]
   for y=y0,y1 do
    local t=(ys[i]-y)/dd if t<0 then t=0 end if t>1 then t=1 end
    local c=xs[i]+(xs[i+1]-xs[i])*t local r=(ks[i]+(ks[i+1]-ks[i])*t)*110
    local e=r*1.12
    rectfill(0,y,127,y,g)
    local a local q=r*.45
    if q>2 then for l=flr(-c/q/2)*2,flr((128-c)/q),2 do -- strips of darker grass
     a=flr(c+l*q) if a<128 and a+q>0 then rectfill(a,y,a+q/2,y,14-g) end
    end end
    a=flr(c-e) local b=flr(c+e) if a<0 then a=0 end if b>127 then b=127 end
    if b>=a then rectfill(a,y,b,y,w and 8 or 7) end
    a=flr(c-r) b=flr(c+r) if a<0 then a=0 end if b>127 then b=127 end
    if b>=a then rectfill(a,y,b,y,w and 5 or 13) end
    if w then for l=-1,1,2 do a=flr(c+l*r/3) b=flr(a+r/40) if a>=0 and b<128 then rectfill(a,y,b,y,7) end end end
   end
  end
  local c=flr(cl[i])+1 if c>128 then c=128 end
  if i>0 and c>0 then
   clip(0,0,128,c)
   if (s0+i)%3==0 then
    local f=(s0+i)%4==0 and lamp or tree
    local h=(f==lamp and 110 or 130)*ks[i]
    fig(f,xs[i]-ks[i]*165,ys[i],h) fig(f,xs[i]+ks[i]*165,ys[i],h)
   end
   for j=1,#us do local u=us[j]
    if flr((u.z-18+o)/32)==i then fig(u.k==0 and car or car2,xs[i]+u.x*ks[i],ys[i],44*ks[i]) end
   end
   clip(0,0,128,128)
  end
 end
 fig(me,64+flr(px/6),125+st%2,28)
end

-- crowd: a square from above
function crowd0()
 us={} sh={}
 for i=1,240 do us[i]={x=20+rn(110)*3,y=30+rn(80)*2,a=rn(8)*32,t=rn(120),k=i%3,hot=0,z=0} end
end
function crowd()
 cx=128+flr(sn[st%256]*3/4) cy=50+flr(sn[(st*2+30)%256]/3)
 for i=1,#us do local u=us[i]
  if u.hot>0 then
   u.hot=u.hot-1
   if u.hot==0 then u.x=10+rn(116)*3 u.y=30+rn(80)*2 end
  else
   u.x=u.x+flr((sn[(u.a+64)%256]+64)/85) u.y=u.y+flr((sn[u.a]+64)/85)
   if u.x<8 or u.x>360 or u.y<22 or u.y>200 then
    u.a=(u.a+128)%256 u.x=mid(8,u.x,360) u.y=mid(22,u.y,200)
   end
   u.t=u.t-1
   if u.t<0 then u.t=30+rn(100) u.a=rn(8)*32
    if #sh<64 then add(sh,{x=u.x,y=u.y,a=u.a,t=34}) end
   end
  end
  mark(u.x) mark(u.y)
 end
 for i=#sh,1,-1 do local s=sh[i]
  s.x=s.x+flr(sn[(s.a+64)%256]/30) s.y=s.y+flr(sn[s.a]/30) s.t=s.t-1
  local out=s.t<1
  if s.t<30 then for j=1,#us do local u=us[j]
   if u.hot==0 and abs(u.x-s.x)<8 and abs(u.y-s.y)<8 then u.hot=24 out=true hits=hits+1 sfx(9,3) break end
  end end
  mark(s.x)
  if out then drop(sh,i) end
 end
end
function crowdd()
 local x,y=flr(cx),flr(cy)
 rectfill(0,0,127,127,6)
 camera(x%16,y%16)
 map(0,0,0,0,18,18)
 camera(0,0)
 local l={}
 for i=1,#us do local u=us[i] local a,b=u.x-x,u.y-y
  if a>-10 and a<138 and b>0 and b<146 then
   add(l,{z=-b,x=a,y=b,u=u,i=i}) end
 end
 for i=1,#sh do local s=sh[i] add(l,{z=-(s.y-y),x=s.x-x,y=s.y-y}) end
 sorted(l)
 for i=1,#l do local o=l[i]
  if o.u then
   if o.u.hot>0 then
    local b=blast[flr((24-o.u.hot)/6)+1] sspr(b[1],b[2],16,16,o.x-8,o.y-15,16,16)
   else
    rectfill(o.x-5,o.y-2,o.x+4,o.y+1,1) rectfill(o.x-7,o.y-1,o.x+6,o.y,1)
    spr(192+o.u.k*8+flr((st+o.i*3)/4)%4*2,o.x-8,o.y-15,2,2)
   end
  else circfill(o.x,o.y-6,2,10) circfill(o.x,o.y-6,1,7) end
 end
end

-- battle: a maze, one ray for every point
function battle0()
 us={} sh={} wi=0 px=(way[0]%16)*64+32 py=flr(way[0]/16)*64+32 pa=way[1]>way[0]+8 and 64 or 0
 for i=1,36 do local f=free[i] us[i]={x=f%16*64+32,y=flr(f/16)*64+32,hot=0,k=i%2,a=i*20} end
end
function battle()
 local g=way[wi+1] local tx,ty=g%16*64+32,flr(g/16)*64+32
 local dx,dy=tx-px,ty-py
 local want=abs(dx)>=abs(dy) and (dx>=0 and 0 or 128) or (dy>=0 and 64 or 192)
 local t=(want-pa+384)%256-128
 if t>6 then t=6 end if t<-6 then t=-6 end pa=(pa+t+256)%256
 if abs(t)<6 then
  if dx>0 then px=px+min(8,dx) end if dx<0 then px=px-min(8,-dx) end
  if dy>0 then py=py+min(8,dy) end if dy<0 then py=py-min(8,-dy) end
 end
 if px==tx and py==ty then wi=wi+1 if way[wi+1]==nil then wi=0 end end
 mark(px) mark(py) mark(pa)
 for i=1,#us do local u=us[i]
  if u.hot>0 then u.hot=u.hot-1 if u.hot==0 then local f=free[rn(48)] u.x=f%16*64+32 u.y=flr(f/16)*64+32 end end
  u.a=(u.a+5)%256
 end
 if st%8==0 then add(sh,{x=px,y=py,a=pa,t=40}) end
 for i=#sh,1,-1 do local s=sh[i]
  s.x=s.x+flr(sn[(s.a+64)%256]/6) s.y=s.y+flr(sn[s.a]/6) s.t=s.t-1
  local out=s.t<1 or maze[flr(s.y/64)%16*16+flr(s.x/64)%16]>0
  for j=1,#us do local u=us[j]
   if u.hot==0 and abs(u.x-s.x)<26 and abs(u.y-s.y)<26 then u.hot=16 out=true hits=hits+1 sfx(9,3) end
  end
  mark(s.x) mark(s.y)
  if out then drop(sh,i) end
 end
end
function battled()
 local ca,sa=sn[(pa+64)%256]/127,sn[pa]/127
 rectfill(0,0,127,127,1) rectfill(0,60,126,67,0)
 local zb,hh={},{} local ox,oy=px/64,py/64
 for c=0,127 do
  local k=(c-63.5)/80 local rx,ry=ca-sa*k,sa+ca*k
  local mx,my=flr(ox),flr(oy)
  local ax,ay=rx,ry if ax<0 then ax=-ax end if ay<0 then ay=-ay end
  if ax<.01 then ax=.01 end if ay<.01 then ay=.01 end
  ax=1/ax ay=1/ay
  local qx,qy=1,1 local lx,ly
  if rx<0 then qx=-1 lx=(ox-mx)*ax else lx=(mx+1-ox)*ax end
  if ry<0 then qy=-1 ly=(oy-my)*ay else ly=(my+1-oy)*ay end
  local w,s=0,0 local z=0
  while w==0 do
   if lx<ly then z=lx lx=lx+ax mx=mx+qx s=0 else z=ly ly=ly+ay my=my+qy s=1 end
   w=maze[my*16+mx]
  end
  zb[c]=z
  local u if s==0 then u=oy+z*ry else u=ox+z*rx end
  u=flr((u-flr(u))*16)
  if z<.12 then z=.12 end
  local h=flr(80/z) local y=64-flr(h/2) hh[c]=flr(h/2)
  sspr((w-1)*16+u+s*64,0,1,16,c,y,1,h)
 end
 for y=2,63 do -- floor and ceiling of tiles, every point
  local z=40/y local f=y<8 and 0 or y<18 and 2 or 4
  local wx,wy=ox+z*(ca+sa*.7875),oy+z*(sa-ca*.7875) local vx,vy=-sa*z*.0125,ca*z*.0125
  local e,g=f==4 and 2 or 1,f==4 and 13 or f
  for c=0,127 do
   if y>=hh[c] then
    if (flr(wx*4)+flr(wy*4))%2==0 then pset(c,64+y,f) pset(c,63-y,1) else pset(c,64+y,e) pset(c,63-y,g) end
   end
   wx=wx+vx wy=wy+vy
  end
 end
 local l={}
 local function see(x,y,e) local a,b=(x-px)/64,(y-py)/64 local z=a*ca+b*sa if z>.3 then e.z=z e.x=64+(b*ca-a*sa)*80/z add(l,e) end end
 for i=1,#us do local u=us[i] see(u.x,u.y,{f=u.hot>0 and blast[4-flr((u.hot-1)/4)] or u.k==0 and robot[flr(st/5)%2+1] or walker,h=56,b=40}) end
 for i=1,#sh do see(sh[i].x,sh[i].y,{f=shot,h=10,b=14}) end
 sorted(l)
 for i=1,#l do local o=l[i]
  local h=flr(o.h/o.z) local w=flr(h*o.f[3]/o.f[4]) local x=flr(o.x-w/2) local y=64+flr(o.b/o.z)-h
  if h<150 and w>0 then for c=0,w-1 do local q=x+c
   if q>=0 and q<128 and zb[q]>o.z then
    sspr(o.f[1]+flr(c*o.f[3]/w),o.f[2],1,o.f[4],q,y,1,h) end
  end end
 end
 fig(gun,64+flr(sn[st*4%256]/40),128+(st%8<2 and 3 or 0),44)
end

sc=0 st=0 hits=0 drawn=0 got={0,0,0,0}
run={flight,race,crowd,battle} beg={flight0,race0,crowd0,battle0} pic={flightd,raced,crowdd,battled}
nam={"flight","race","crowd","battle"}
function _init() music(0) palt(0,true) end
function _update()
 if sc==0 then
  st=st+1 if st>=120 then sc=1 st=0 hits=0 drawn=0 beg[1]() end
 elseif sc<5 then
  if st>=315 then
   got[sc]=drawn mark(hits) st=0 hits=0 drawn=0 sc=sc+1
   if sc<5 then beg[sc]() else music(-1) return end
  end
  run[sc]() st=st+1
 end
end
function back()
 for y=0,7 do for x=0,7 do spr(4,x*16,y*16,2,2) end end
 rectfill(4,4,123,123,1) rect(4,4,123,123,6)
end
function _draw()
 if sc==0 then
  back()
  txt("pico-8 benchmark",12,10)
  txt("four scenes, 42 seconds",26,7)
  txt("plays by itself",36,7)
  txt("take the time with a watch",50,12)
  txt("from flight to the results",60,12)
  fig(robot[1],28,104,28) fig(car,64,104,22) fig(walker,100,104,28)
  txt("version 2",111,6)
 elseif sc<5 then
  if st>0 then drawn=drawn+1 pic[sc]() end
  if st<75 then rectfill(24,3,103,13,1) txt("scene "..num(sc).." of 4: "..nam[sc],6,10) end
 else
  back()
  txt("pico-8 benchmark",10,10)
  txt("pictures drawn of 315",24,7)
  for i=1,4 do print(nam[i],36,25+i*9,12) local s=num(got[i]) print(s,92-#s*4,25+i*9,7) end
  local v={c0,c1,c2,c3} local s=""
  for i=1,4 do local h,l=flr(v[i]/16),v[i]%16 s=s..sub(hx,h+1,h+1)..sub(hx,l+1,l+1) end
  txt("same run check "..s,74,10)
  txt(s==right and "as it should be" or "not as it should be",84,s==right and 11 or 8)
  txt("speed in per cent:",98,7) txt("4200 / seconds by watch",107,7)
 end
end
