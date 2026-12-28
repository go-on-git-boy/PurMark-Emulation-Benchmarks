# gen.py OUT.bin OUT.h : everything the game shows, calculated here. No pictures from anywhere else
import math,random,struct,sys
random.seed(7); out=bytearray(); names=[]
def put(name,b,al=16):
    while len(out)%al: out.append(0)
    names.append((name,len(out),len(b))); out.extend(b)
def W(l): return struct.pack('>%dH'%len(l),*[v&0xffff for v in l])
def L(l): return struct.pack('>%dI'%len(l),*[v&0xffffffff for v in l])
# colour: the console's 16-bit format has a 16 by 16 square of colours and 8 bits of brightness
def square(c,r):
    st=17+2.15*min(c,15-c); a=max(0,255-34*(15-c)); b=max(0,255-34*c)
    return min(255,34*c,a+(15-r)*st),min(255,r*st),min(255,34*(15-c),b+(15-r)*st)
SQ=[(square(c,r),c<<4|r) for c in range(16) for r in range(16)]; memo={}
def cry(r,g,b):
    r,g,b=[max(0,min(255,int(v))) for v in (r,g,b)]; m=max(r,g,b)
    if m<3: return 0x8801
    k=(r*31//m,g*31//m,b*31//m)
    if k not in memo:
        t=[v*255/31 for v in k]; best=1e9
        for q,i in SQ:
            f=max(q); e=sum((x*255/f-y)**2 for x,y in zip(q,t)) if f else 1e9
            if e<best: best=e; memo[k]=(i,f)
    i,f=memo[k]; return i<<8|min(255,max(1,int(m*255/f)))
def h2(x,y): v=(x*374761393+y*668265263)&0xffffffff; v=((v^v>>13)*1274126177)&0xffffffff; return ((v^v>>16)&0xffff)/65536
def noise(x,y,m):
    i,j=math.floor(x),math.floor(y); a,b=x-i,y-j; a=a*a*(3-2*a); b=b*b*(3-2*b); f=lambda p,q:h2(p%m,q%m)
    return (f(i,j)*(1-a)+f(i+1,j)*a)*(1-b)+(f(i,j+1)*(1-a)+f(i+1,j+1)*a)*b
def fbm(x,y,m): return .5*noise(x,y,m)+.3*noise(2*x,2*y,2*m)+.2*noise(4*x,4*y,4*m)
mix=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
# ---- ground for the race: 512 by 512
N=512; way=[]
for i in range(256):
    a=i/256*2*math.pi; r=165+38*math.sin(2*a+1)+26*math.sin(3*a)+12*math.sin(5*a+2); way.append((256+r*math.cos(a),256+r*math.sin(a)))
G=[0]*(N*N)
for y in range(N):
    for x in range(N):
        n=noise(x/9,y/9,57); t=h2(x,y); G[y*N+x]=cry(*mix((40,120,40),(90,165,60),n*.7+t*.3)) if (x>>5^y>>5)&1 else cry(*mix((30,100,36),(70,145,50),n*.7+t*.3))
tar=[cry(*(70+q*4,)*3) for q in range(8)]; red=cry(220,40,30); wht=cry(235,235,235); yel=cry(240,200,60)
fine=[]
for i in range(256):
    a,b=way[i],way[(i+1)%256]
    for k in range(8): fine.append((a[0]+(b[0]-a[0])*k/8,a[1]+(b[1]-a[1])*k/8))
for rad,kind in((24,0),(20,1)):
    for i,(cx,cy) in enumerate(fine):
        for y in range(int(cy-rad),int(cy+rad)+1):
            w=math.sqrt(max(0,rad*rad-(y-cy)**2))
            for x in range(int(cx-w),int(cx+w)+1):
                G[y%N*N+x%N]=(red if i>>4&1 else wht) if kind==0 else tar[int(h2(x,y)*8)]
for i,(cx,cy) in enumerate(fine):
    if i>>5&1:
        for y in(0,1):
            for x in(0,1): G[(int(cy)+y)%N*N+(int(cx)+x)%N]=yel
for q in range(-20,21):
    a,b=way[0],way[1]; d=math.hypot(b[0]-a[0],b[1]-a[1]); nx,ny=-(b[1]-a[1])/d,(b[0]-a[0])/d
    for k in range(8): G[int(a[1]+ny*q-nx*k)%N*N+int(a[0]+nx*q+ny*k)%N]=wht if (q>>1^k>>1)&1 else cry(20,20,20)
put('MAP',W(G)); put('WAY',W([int(v*16) for p in way for v in p]))
# ---- colour table for the pictures with 4 and 8 bits: 0 is see-through
pal=[(0,0,0)]*256
for k,c in enumerate([(235,80,60),(80,190,90),(90,140,250),(240,190,60)]):
    for i in range(1,16): pal[16+k*16+i]=(255,255,255) if i==15 else (12,12,20) if i==1 else mix((30,20,40),tuple(min(255,v*1.15) for v in c),i/13)
for i in range(16): pal[80+i]=mix((20,60,90),(200,255,255),i/15)
for i in range(32): pal[96+i]=mix((60,90,170),(230,200,190),i/31)      # sky
for i in range(32): pal[128+i]=mix((40,50,100),(130,140,190),i/31)     # far hills
for i in range(48): pal[160+i]=mix((16,40,30),(110,170,70),i/47)       # near hills, leaves
for i in range(48): pal[208+i]=mix((40,24,16),(210,160,100),i/47)      # earth, wood
put('CLUT',W([cry(*c) if any(c) else 0 for c in pal]))
B=bytearray(512*240)
for x in range(512):
    r=lambda f:sum(math.sin((x*f*q+f*40)/512*2*math.pi)/q for q in (1,2,3,5))
    h1=120-18*r(1)-10*r(3)-22*noise(x/16,1,32)
    for y in range(240):
        if y<h1:
            c=(y/200*24)+fbm(x/64,y/26,8)*14; B[y*512+x]=96+min(31,max(0,int(c+h2(x,y))))
        else: B[y*512+x]=128+min(31,max(0,int(26-(y-h1)/6+8*noise(x/8,y/14,64)-(noise(x/20+y/30,3,51)*8)+h2(x,y))))
put('SKY',bytes(B))
B=bytearray(512*128)
for x in range(512):
    h=56-26*math.sin(x/512*4*math.pi)-12*math.sin(x/512*10*math.pi+1)
    for y in range(128):
        if y>=h: B[y*512+x]=160+min(47,max(1,int(40-(y-h)/3+10*noise(x/7,y/7,73)-6*(noise(x/3,y/3,170)>.6)+h2(x,y))))
for t in range(22):
    cx,cy=random.randrange(512),0; cy=int(56-26*math.sin(cx/512*4*math.pi)-12*math.sin(cx/512*10*math.pi+1)); hh=random.randrange(20,36)
    for y in range(-hh,4):
        for x in range(-12,13):
            yy=cy+y
            if not 0<=yy<128: continue
            if y>-10 and abs(x)<2: B[yy*512+(cx+x)%512]=216+x*4
            q=(y+hh)/(hh-6)
            if y<-5 and abs(x)<=11*q*(.6+.4*((y+hh)%8)/8): B[yy*512+(cx+x)%512]=160+int(24+10*h2(cx+x,yy)-x)
put('HILLS',bytes(B))
B=bytearray(512*64)
for x in range(512):
    gap=(x>>6)%4==2
    for y in range(64):
        if gap: continue
        if y<10: B[y*512+x]=160+int(28+14*h2(x,y)-y) if y>3*noise(x/3,0,170) else 0
        else: B[y*512+x]=208+int(12+22*noise(x/9,y/9,57)+8*h2(x,y)-10*((x%32<2) or ((y+(x>>5)*7)%16<2)))
put('EARTH',bytes(B))
def four(px): return bytes(px[i]<<4|px[i+1] for i in range(0,len(px),2))
P=[]
for f in range(8):       # a round creature that hops and blinks
    s=math.sin(f/8*2*math.pi); px=[0]*1024
    for y in range(32):
        for x in range(32):
            a,b=(x-15.5)/(13+1.6*s),(y-17+3*s)/(12-1.6*s); d=a*a+b*b
            if d<1:
                z=math.sqrt(1-d); l=max(0,-.5*a-.6*b+.6*z); c=2+int(11*l+.5*h2(x,y))
                for e in(-5,5):
                    u,v=x-15.5-e-1,y-13+3*s; q=u*u+(v*v*(1 if f!=6 else 12))
                    if q<11: c=15
                    if q<3.5: c=1
                if 19<y+3*s<21.5 and abs(x-16)<5: c=1
                px[y*32+x]=min(15,c) if d<.86 else 1
            foot=3*math.cos(f/8*2*math.pi)
            for e in(-6,6):
                if (x-15.5-e-foot*(1 if e>0 else -1))**2/16+(y-29)**2/5<1: px[y*32+x]=5
    P+=px
put('CRITTER',four(P))
P=[]
for f in range(4):       # turning gem, 8 bits
    for y in range(32):
        for x in range(32):
            w=abs(math.cos(f/4*math.pi))*11+3; a=(x-15.5)/w; b=(y-15.5)/15; d=abs(a)+abs(b)
            P.append(0 if d>=1 else 80+min(15,int(3+6*(a<0)+4*(b<0)+3*(d<.55)+2*h2(x,y))))
put('GEM',bytes(P))
P=[]
for y in range(32):      # a glow that is added to what is there
    for x in range(32): d=math.hypot(x-15.5,y-15.5)/15.5; P.append(int(110*(1-d)**1.5) if d<1 else 0)
put('GLOW',W(P))
def pic(fn): return W([ (lambda c:0 if c is None else cry(*c))(fn(x,y)) for y in range(64) for x in range(64)])
def car(col):
    def f(x,y):
        a=abs(x-31.5)
        if 46<=y<62 and 17<a<28: return (18,18,20) if (y+x)%5 else (50,50,54)
        if 34<=y<54 and a<27-(y<38)*(38-y)*1.5:
            if 40<=y<46 and 16<a<25: return (255,70,40) if y<44 else (150,20,20)
            if 42<=y<50 and a<9: return (225,225,215) if (x*3+y)%7 else (30,30,40)
            if y>50: return (40,40,46)
            l=.55+.45*(1-(y-34)/20)+(-.1 if x>40 else 0); return tuple(v*l for v in col)
        if 16<=y<34 and a<12+(y-16)*.55:
            if 20<=y<31 and a<8+(y-16)*.5: return mix((150,200,235),(30,50,90),(y-20)/11+(x-32)/90)
            l=1 if y<20 else .7; return tuple(v*l for v in col)
        return None
    return f
put('CAR0',pic(car((235,60,50)))); put('CAR1',pic(car((60,110,240)))); put('CAR2',pic(car((240,190,40))))
bl=[(random.uniform(-15,15),random.uniform(-14,14),random.uniform(7,12)) for _ in range(12)]
def tree(x,y):
    b=None; zz=-99
    for u,v,r in bl:
        p,q=(x-31.5-u)/r,(y-23-v)/r; d=p*p+q*q
        if d<1:
            z=math.sqrt(1-d)*r
            if z>zz: zz=z; l=.35+.65*max(0,-.5*p-.6*q+.5*z/r)+.2*(h2(x,y)-.5); b=(60*l+20,180*l+10,50*l+10)
    if b: return b
    if y>=36 and abs(x-31.5)<4+max(0,y-58): return (110-3*(x-28),74-2*(x-28),40)
put('TREE',pic(tree))
def blast(x,y):
    a,b=(x-31.5)/32,(y-31.5)/32; d=math.hypot(a,b); an=math.atan2(b,a); r=.62+.34*noise(an*2.2+9,3,99)*1.1; v=1-d/r+.35*(noise(x/6,y/6,99)-.5)
    return None if v<.04 else mix((190,40,10),(255,245,190),min(1,v*1.4))
put('BLAST',pic(blast))
# ---- bodies. x right, y down, z forward; the visible side is clockwise on the screen
def mesh(name,vs,ts,flat=None):
    nor=[[0,0,0] for _ in vs]; mid=[sum(v[k] for v in vs)/len(vs) for k in range(3)]; T=[]
    for a,b,c,col in ts:
        A,B_,C=vs[a],vs[b],vs[c]; u=[B_[k]-A[k] for k in range(3)]; v=[C[k]-A[k] for k in range(3)]
        n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        o=(0,-1,0) if flat else [(A[k]+B_[k]+C[k])/3-mid[k] for k in range(3)]
        if sum(p*q for p,q in zip(n,o))>0: b,c=c,b; n=[-q for q in n]
        for i in(a,b,c):
            for k in range(3): nor[i][k]-=n[k]
        T+=[(a*8)<<16|b*8,(c*8)<<16|cry(*col)&0xff00]
    V=[]
    for v,n in zip(vs,nor):
        l=math.sqrt(sum(q*q for q in n)) or 1; n=[int(q/l*16383) for q in n]; v=[int(q) for q in v]
        V+=[(v[0]&0xffff)<<16|v[1]&0xffff,(v[2]&0xffff)<<16|n[0]&0xffff,(n[1]&0xffff)<<16|n[2]&0xffff]
    assert len(vs)<=64,(name,len(vs)); return V,T
def body(name,vs,ts):
    V,T=mesh(name,vs,ts); put(name,L([len(vs),len(ts)]+V+T),16)
vs=[];ts=[]; ring=[(-420,60),(-300,120),(0,140),(260,90),(520,12)]
for z,r in ring:
    for k in range(6): a=k/6*2*math.pi; vs.append((r*math.cos(a),r*.6*math.sin(a),z))
for i in range(4):
    for k in range(6):
        a,b=i*6+k,i*6+(k+1)%6; col=(60,120,220) if k in(3,4) and i==2 else (200,205,215) if i<3 else (230,90,50); ts+=[(a,b,a+6,col),(b,b+6,a+6,col)]
for k in range(1,5): ts.append((0,k,k+1,(255,150,60)))
for s in(-1,1):
    b=len(vs); vs+=[(s*90,0,150),(s*90,24,-260),(s*560,40,-330),(s*560,30,-200),(s*90,-26,-200)]
    ts+=[(b,b+3,b+4,(220,70,50)),(b+4,b+3,b+2,(190,60,50)),(b,b+1,b+3,(120,40,40)),(b+1,b+2,b+3,(120,40,40)),(b+1,b+4,b+2,(150,50,50))]
body('SHIP',vs,ts)
p=(1+5**.5)/2; ic=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)]
fc=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
vs=[tuple(q/math.sqrt(1+p*p) for q in v) for v in ic]; ed={}
def half(a,b):
    k=(min(a,b),max(a,b))
    if k not in ed: m=[(vs[a][i]+vs[b][i])/2 for i in range(3)]; l=math.sqrt(sum(q*q for q in m)); vs.append(tuple(q/l for q in m)); ed[k]=len(vs)-1
    return ed[k]
ts=[]
for n,(a,b,c) in enumerate(fc):
    x,y,z=half(a,b),half(b,c),half(c,a)
    for q in((a,x,z),(x,b,y),(z,y,c),(x,y,z)): g=130+60*h2(n,len(ts)); ts.append(q+((g,g*.85,g*.7),))
vs=[tuple(q*300*(.75+.5*h2(i,5)) for q in v) for i,v in enumerate(vs)]
body('ROCK',vs,ts)
vs=[];ts=[]
for y,r in((0,300),(-500,230),(-1300,190),(-1500,330),(-1800,330),(-2300,20)):
    for k in range(8): a=k/8*2*math.pi; vs.append((r*math.cos(a),y,r*math.sin(a)))
for i in range(5):
    for k in range(8):
        a,b=i*8+k,i*8+(k+1)%8; col=[(150,140,130),(190,180,160),(120,110,120),(230,200,120),(200,70,60)][i]; ts+=[(a,b,a+8,col),(b,b+8,a+8,col)]
body('TOWER',vs,ts)
# ---- land: 10 by 10 pieces of 7 by 7 fields, 512 units a field
M=70
def hgt(i,j):
    i%=M; j%=M; h=fbm(i/M*8,j/M*8,8); r=math.hypot(i-35,j-35)/35; return max(0,(h-.36)*5200*(.5+.9*r))
H=[[hgt(i,j) for i in range(M+1)] for j in range(M+1)]
put('LANDH',W([int(H[j][i]) for j in range(M+1) for i in range(M+1)]))
at=[]
for pj in range(10):
    for pi in range(10):
        vs=[((i-3.5)*512,-H[pj*7+j][pi*7+i],(j-3.5)*512) for j in range(8) for i in range(8)]; ts=[]
        for j in range(7):
            for i in range(7):
                q=j*8+i; 
                for t in((q,q+1,q+8),(q+1,q+9,q+8)):
                    hs=[-vs[k][1] for k in t]; h=sum(hs)/3; sl=max(hs)-min(hs); n=h2(pi*7+i,pj*7+j)
                    col=(40,90,190) if max(hs)<1 else (210,190,120) if h<90 else (130,115,100) if sl>420 else (225,230,240) if h>1500 else mix((70,140,50),(120,170,70),n)
                    ts.append(t+(col,))
        V,T=mesh('LAND',vs,ts,1); at.append(L([64,98]+V+T))
put('LAND',b''.join(at)); names.append(('LANDSIZE',len(at[0]),0))
put('SINE',W([int(round(16384*math.sin(i/256*2*math.pi))) for i in range(320)]))
wv=[]
for i in range(128): a=i/128*2*math.pi; wv.append(int(9000*math.sin(a)+2500*math.sin(2*a)))
for i in range(128): a=i/128*2*math.pi; wv.append(int(sum(7000/k*math.sin(k*a) for k in range(1,9))))
for i in range(128): a=i/128*2*math.pi; wv.append(int(sum(7500/k*math.sin(k*a) for k in range(1,9,2))))
for i in range(128): a=i/128*2*math.pi; wv.append(int(6000*math.sin(a)+6000*math.sin(3*a)*math.cos(a)+2500*math.sin(7*a)))
for i in range(128): wv.append(random.randrange(-9000,9000))
put('WAVES',L(wv))
open(sys.argv[1],'wb').write(out)
C=lambda n,*c:f'#define C_{n} 0x{cry(*c):x}\n'
open(sys.argv[2],'w').write('/* made by gen.py */\n'+C('SKY',120,170,245)+C('HAZE',205,215,225)+C('WHITE',255,255,255)+C('GREY',165,170,180)+C('GOLD',255,205,80)+C('NIGHT',26,34,70)+C('GREEN',50,220,110)+C('ORANGE',245,140,40)+C('GRASS',70,140,50)+C('DARK',24,24,34)+''.join(f'#define A_{n} 0x{o:x}\n' for n,o,_ in names)+f'#define A_SIZE 0x{len(out):x}\n')
print(len(out),'bytes of pictures and bodies')
