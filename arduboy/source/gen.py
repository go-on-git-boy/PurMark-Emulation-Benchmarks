# gen.py > assets.h : everything the game shows, made here. No pictures from anywhere else
import math,random,re
L={}; exec(re.search(r"L=\{.*?\n\}|L=\{.*?\}\n(?=def)",open('letters.py').read(),re.S).group(0))
out=[]
def arr(n,v,t='u8'): out.append("static const %s %s[%d] PROGMEM={%s};"%(t,n,len(v),",".join(map(str,v))))
f=[]
for c in range(64):
    r=[int(h,16) for h in L[chr(32+c)].split()]
    for x in range(5): f.append(sum(((r[y]>>(4-x))&1)<<y for y in range(7)))
arr('FONT',f)
arr('SINE',[round(127*math.sin(i*math.pi/128)) for i in range(256)],'s8')
R=random.Random(7)
# heights of the land, 32 by 32, fits together at its edges
g=[[R.random() for _ in range(8)] for _ in range(8)]
def h(x,y,n,g):
    x*=n/32;y*=n/32;i=int(x);j=int(y);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
    a=lambda p,q:g[q%n][p%n]
    return (a(i,j)*(1-u)+a(i+1,j)*u)*(1-v)+(a(i,j+1)*(1-u)+a(i+1,j+1)*u)*v
g2=[[R.random() for _ in range(16)] for _ in range(16)]
arr('LANDH',[int(min(255,max(0,(h(x,y,8,g)*.75+h(x,y,16,g2)*.25-.25)*420))) for y in range(32) for x in range(32)])
# pictures: '#' light, '.' dark, ' ' see-through. Columns of bytes, first the light, then the solid ones
def pic(name,rows):
    H=len(rows);W=max(map(len,rows)); rows=[r.ljust(W) for r in rows]; assert H%8==0
    a=[];m=[]
    for p in range(H//8):
        for x in range(W):
            a.append(sum((rows[p*8+y][x]=='#')<<y for y in range(8))); m.append(sum((rows[p*8+y][x]!=' ')<<y for y in range(8)))
    return a+m
def critter(k):
    o=[[' ']*16 for _ in range(16)]
    for y in range(14):
        for x in range(16):
            d=math.hypot((x-7.5)/7.4,(y-6.5)/6.4)
            if d<=1: o[y][x]='.' if d>.82 else '#'
    for ex in (4,10):
        for y in range(3,8):
            for x in range(ex-1,ex+3):
                if math.hypot(x-ex-.5,(y-5)*.8)<1.9: o[y][x]='.'
        if k!=3: o[4][ex+1]='#'
    for x in range(5,11): o[9+(k==1)*(4<x<11)][x]='.'
    legs=[(3,11),(4,10),(5,9),(4,10)][k]
    for l in legs:
        for x in range(l,l+3): o[14][x]='#';o[15][x]='.'
    return ["".join(r) for r in o]
arr('CRITTER',sum([pic('',critter(k)) for k in range(4)],[]))
car=["                ","    ........    ","   .########.   ","  .#......##.   ","  .#......###.  "," .##########.#. "," .############. ",".##.######.####.",".##.######.####.",".##############.",".#.#.#.#.#.#.##.",".##############.","................"," ....      .... "," ....      .... ","  ..        ..  "]
car=[r[:16] for r in car]
tree=[]
for y in range(16):
    r=''
    for x in range(16):
        d=min(math.hypot(x-7.5,y-5)/5.2,math.hypot(x-4.5,y-7)/3.8,math.hypot(x-11,y-7)/3.8)
        c=' '
        if y>9 and 6<=x<=9: c='#' if x in(7,) else '.'
        if d<=1: c='.' if d>.8 or (x*3+y*5)%7==0 else '#'
        r+=c
    tree.append(r)
bot=[]
for y in range(16):
    r=''
    for x in range(16):
        c=' '
        if y<7 and math.hypot(x-7.5,y-3.5)<4: c='#'
        if y<7 and 3.0<math.hypot(x-7.5,y-3.5)<4: c='.'
        if y==3 and 5<=x<=10: c='.'
        if 7<=y<13 and 2<=x<=13: c='.' if x in(2,13,4,11) or y in(7,12) else '#'
        if y>=13 and x in(4,5,6,9,10,11): c='.' if x in(4,6,9,11) else '#'
        r+=c
    bot.append(r)
boom=[]
for y in range(16):
    r=''
    for x in range(16):
        a=math.atan2(y-7.5,x-7.5); d=math.hypot(x-7.5,y-7.5)/(6+1.7*math.sin(a*7+1))
        r+=' ' if d>1 else '.' if .55<d<.7 or d>.9 else '#'
    boom.append(r)
arr('PICS',pic('',car)+pic('',tree)+pic('',bot)+pic('',boom))
M=["################","#..#.....#.....#","#..#.###.#.###.#","#......#.....#.#","##.###.#.###.#.#","#..#.....#.....#","#.##.#.#...###.#","#....#.###.#...#","#.##.#.....#.#.#","#.#....###...#.#","#.#.##.#.#.###.#","#......#.......#","###.##...##.##.#","#....#.#..#..#.#","#.##...#.......#","################"]
arr('MAZE',[int(c=='#') for r in M for c in r])
bank=[0]*64
c=0
arr('CURVE',[round(60*math.sin(i*math.pi/32)+45*math.sin(i*math.pi/16+1)) for i in range(64)],'s8')
def nn(n): return round(16000000/64/2/(440*2**((n-69)/12)))-1
T=[72,0,75,79,0,75,72,0,70,0,74,77,0,74,70,0,68,0,72,75,0,72,68,0,67,71,74,79,0,77,74,71]
B=[36,36,48,36,41,41,53,41,34,34,46,34,43,43,55,43]
arr('TUNE',[nn(n) if n else 0 for n in T],'u16'); arr('BASS',[nn(n+12) for n in B],'u16')
print("/* made by gen.py */\n"+"\n".join(out))
