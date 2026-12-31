"""art.py: the title, the four scenes with their four steps each and the result page for a screen of 64 by 42 points, black and white. Places from the Dreamcast version"""
import numpy as np
W,H=64,42
class Pic:
    def __init__(s): s.a=np.zeros((H,W),bool)
    def box(s,x0,y0,x1,y1,c=1): s.a[max(0,y0):y1+1,max(0,x0):x1+1]=c
    def frame(s,x0,y0,x1,y1,fill=0): s.box(x0,y0,x1,y1,1); s.box(x0+1,y0+1,x1-1,y1-1,fill)
    def dot(s,x,y,c=1):
        if 0<=x<W and 0<=y<H: s.a[y,x]=c
    def line(s,x0,y0,x1,y1,c=1):
        n=max(abs(x1-x0),abs(y1-y0),1)
        for i in range(n+1): s.dot(int(np.floor(x0+(x1-x0)*i/n+.5)),int(np.floor(y0+(y1-y0)*i/n+.5)),c)
    def disc(s,x,y,rx,ry,c=1):
        Y,X=np.mgrid[:H,:W]; s.a[((X-x)/rx)**2+((Y-y)/ry)**2<=1]=c
    def art(s,x,y,t,flip=False):
        """# white, . black, blank: what was there"""
        for j,r in enumerate(t.strip('\n').split('\n')):
            r=r[::-1] if flip else r
            for i,c in enumerate(r):
                if c in '#.': s.dot(x+i,y+j,c=='#')
HEAD='''
 .             .
.#.   ...   .#.
.##...###...##.
.#############.
.#############.
.##..#####..##.
.##..#####..##.
.######.######.
.#############.
 .###########.
  ...........
'''
def eye(p,x,y,w=9,h=8,look=0,shut=0):
    p.box(x-1,y-1,x+w,y+h,0); p.box(x,y,x+w-1,y+h-1); c=x+w//2; m=y+h//2
    if shut: p.line(x+1,m,x+w-2,m,0); return
    p.line(x+1,m,x+w//2-1,m-2,0); p.line(x+w//2,m-2,x+w-2,m,0); p.line(x+1,m,x+w//2-1,m+2,0); p.line(x+w//2,m+2,x+w-2,m,0); p.box(c+look-(w>7),m-1,c+look,m+1-(h<8),0)
def speaker(p,x,y,w,h,big):
    p.frame(x,y,x+w-1,y+h-1); c=x+w//2
    if h>=9: p.dot(c,y+2); r=1.6 if big else 1.; p.disc(c,y+h-4,r+.3,r+.3); p.dot(c,y+h-4,not big)
    else: p.disc(c,y+h//2,1.1,1.1); p.dot(c,y+h//2,not big)
def flight(k):
    p=Pic(); j=(0,1,2,1)[k]
    for x,y in ((6,5),(17,12),(38,16),(8,17)): p.dot(x,y)
    p.line(43,0,51,13); p.line(54,0,57,13) # the strings and the eye
    eye(p,48,14,12,9,look=(-2,0,2,0)[k])
    for i,(x,w,h) in enumerate(((0,9,11),(11,7,8),(40,7,8),(49,8,10),(58,8,8))): speaker(p,x,36-h,w,h,(k==2)^(i&1))
    p.disc(38,50,40,14.6); 
    # the chain: a dark cat below holds the grey one, that one the white one
    x=24
    p.box(21,25,31,38,0); p.box(22,24,30,41,1); p.disc(26,41,6,3) # neck of the grey cat, out of the sand
    p.box(x-1,-1,x+7,12,0); p.box(x,0,x+6,12,1)
    p.art(18,16,HEAD.replace('.##..#####..##.','.##..#####..##.')); p.box(x+0,14,x+6,17,1)
    p.box(x-1,13-j//2,x+7,13-j//2,0); 
    p.art(x-3,-2+j,'''
 ...........
.###########.
.##..###..##.
.##..###..##.
.###########.
.####...####.
.###########.
 .#########.
  .#######.
''')
    p.line(12,24,17,23); p.line(12,27,17,26); p.line(34,23,39,24); p.line(34,26,39,28)
    return p.a
CARB='''
  .........
 .#########.
 .#.......#.
.###########.
.###########.
.#..#####..#.
.###########.
.###########.
.##.......##.
.###########.
 .##.   .##.
'''
CARS='''
  .....
 .#####.
 .##.##.
.#######.
.#.###.#.
.#######.
 ##. .##
'''
def race(k):
    p=Pic()
    for x,y in ((5,4),(14,9),(50,6),(59,3)): p.dot(x,y)
    for i in range(17,42): # the walls
        l=33-(i-17)*33/24; r=45+(i-17)*24/24; h=.6+(i-17)*.36
        p.line(int(l),i,int(l-1.2*h),i); p.line(int(r+.5),i,int(r+1.1*h+.5),i)
    for x,y,h in ((22,24,2),(9,32,4),(55,24,2)): p.box(x,y,x+(h>2),y+h-1,0)
    for y,h,x in [((17,1,39),(20,1,39),(24,2,38),(31,4,37),(40,2,36)),((18,1,39),(21,2,39),(26,3,38),(34,5,36)),((19,1,39),(22,2,38),(28,3,37),(37,5,36))][k%3]: p.box(x,y,x+(y>21)+(y>30),min(41,y+h-1))
    p.line(35,11,35,17); p.line(45,11,45,17); p.box(35,9,45,12)
    for x in range(36,45): p.dot(x,10+(x&1),0)
    eye(p,25,5,8,7,look=(0,0,1,1)[k])
    p.art(28,17,CARS); p.art(42,19,CARS); p.art(21,26,CARB); return p.a
MIC='''
  ........
 .########.
.##.####.##.
.#.######.#.
.##########.
.##......##.
.##.####.##.
 .########.
  ...##...
    .##.
    .##.
.#. .##. .#.
.##......##.
.##########.
.#..####..#.
.##########.
.####..####.
 .########.
 .########.
 .########.
 .########.
 .###..###.
 .##.  .##.
'''
def crowd(k):
    p=Pic(); t=k<2
    for s in (0,1): # the curtains
        for x in (1,2,5,8,9,12,15,16): q=63-x if s else x; p.line(q,0,q-(1 if s else -1)*0,29)
    p.line(26,0,19,30); p.line(37,0,44,30) # the light
    p.disc(31.5,33,17,3.6); p.disc(31.5,32,14,2.2,0); p.disc(31.5,32,12,1.2)
    m=MIC
    if not t: m=m.replace('.##......##.\n.##.####.##.','.###....###.\n.##########.',1)
    p.art(26,7,m)
    x=39+(k==1); p.line(37,26,40,25); p.line(40,25,x+1,20) # the tail
    for i,x in enumerate(range(-3,64,10)): # the heads in front
        y=34+(k==2 and i in (1,5)); p.disc(x+4,y+5,5.6,4.6,0); p.disc(x+4,y+6,4.4,4.4); 
        for q in (x+1,x+7): p.box(q-1,y-1,q+1,y+3,0); p.dot(q,y); p.box(q-(q==x+1)*0,y+1,q+(q==x+1),y+2) if q==x+1 else p.box(q-1,y+1,q,y+2)
    return p.a
def cat(p,x,y,k,f=False): p.art(x,y,('''
.#...#.
.#####.
.#.#.#.
.######.
..#####.
 .#..#.
''','''
.#...#.
.#####.
.#.#.#.
.#######
..#####.
 #....#
''')[k&1],f)
MAN=('''
 .##.
.####.
.####.
 .##.
######.
.####..
 .##.
 #..#
''','''
......
 .##.
.####.
.####.
#####.
.####..
 .##.
 #..#
''')
def battle(k):
    p=Pic()
    p.line(0,2,63,2); p.line(0,5,63,5)
    for x in range(0,64,4): p.line(x,4,x+1,3)
    for s in (0,1):
        for i in range(2):
            for y in range(4): x=1+i*8+48*s; speaker(p,x,8+y*7,7,7,(i+y)&1)
    for i in range(4): eye(p,18+i*7,10,6,6,look=-(k==1))
    p.box(30,4,33,24,0); p.box(31,5,32,24) # the guitar
    p.art(26,20,'''
.#...##...#.
.##.####.##.
.##########.
 .###..###.
 .########.
 .###..###.
.##########.
.####..####.
.##.    .##.
''')
    p.art(18,24,MAN[0]); p.art(40,24,MAN[k==1],True)
    p.box(0,36,63,41,0); p.box(0,33,63,33); 
    for x in (12,21,41,50): p.box(x,30,x+1,32)
    for i,(x,y) in enumerate(((3,12),(17,17),(40,16),(53,14))): cat(p,x,y+(0,1,0)[(k+(i&1))%3],0,i>1)
    for i,x in enumerate(range(-2,64,9)): y=36; p.disc(x+4,y+5,4.2,4); p.box(x+1,y,x+2,y+2); p.box(x+6,y,x+7,y+2)
    return p.a
def title():
    p=Pic(); L={'P':'###|#.#|###|#..|#..','U':'...|#.#|#.#|#.#|###','R':'...|###|#..|#..|#..','M':'#...#|##.##|#.#.#|#...#|#...#','A':'...|###|#.#|###|#.#','K':'#.#|#.#|##.|#.#|#.#'}
    x=19
    for c in 'PURMARK': t=L[c].replace('|','\n'); p.art(x,1,t); x+=t.index('\n')+1
    p.art(19,9,'''
   #                    #
   ##                  ##
   ###     ######     ###
   ######################
  ########################
 #.#.#.#.#.#.#.#.#.#.#.#.##
 ##########################
 .........................
  ########################
  ####...########...####
  ###..##.######.##..####
  ###....#######.....####
  ########################
  ###########..###########
  ############################
   #####.#########.######
    #####.#..#.###.#####
     ######.##...######
       ##############
''')
    say(p,8,34,'STUDIO II V2')
    for y,x0,x1 in ((23,8,17),(25,6,17),(28,9,18)): p.line(x0,y+(y-25)//2,x1,y); p.line(66-x0,y+(y-25)//2,66-x1,y)
    return p.a
S=[flight,race,crowd,battle]
G={'0':'###|#.#|#.#|#.#|###','1':'.#.|##.|.#.|.#.|###','2':'###|..#|###|#..|###','4':'#.#|#.#|###|..#|..#','A':'###|#.#|###|#.#|#.#','B':'##.|#.#|##.|#.#|##.','C':'###|#..|#..|#..|###','D':'##.|#.#|#.#|#.#|##.','E':'###|#..|##.|#..|###','F':'###|#..|##.|#..|#..','G':'###|#..|#.#|#.#|###','H':'#.#|#.#|###|#.#|#.#','I':'###|.#.|.#.|.#.|###','K':'#.#|#.#|##.|#.#|#.#','L':'#..|#..|#..|#..|###','M':'#.#|###|###|#.#|#.#','N':'##.|#.#|#.#|#.#|#.#','O':'###|#.#|#.#|#.#|###','P':'###|#.#|###|#..|#..','R':'###|#.#|##.|#.#|#.#','S':'###|#..|###|..#|###','T':'###|.#.|.#.|.#.|.#.','U':'#.#|#.#|#.#|#.#|###','V':'#.#|#.#|#.#|#.#|.#.','W':'#.#|#.#|###|###|#.#','Y':'#.#|#.#|.#.|.#.|.#.',' ':'...|...|...|...|...'}
def say(p,x,y,t):
    for i,c in enumerate(t): p.art(x+i*4,y,G[c].replace('|','\n'))
NUMROW=20; BEAT=[5,0,5,5,0,5,0,3,6,0,5,5,0,5,3,3]
def result():
    a=[]
    for w in ('WRONG','RIGHT'):
        p=Pic(); say(p,12,8,'42 SECONDS'); say(p,22,30,w); a.append(p.a)
    return a
def runs(a,b):
    """what changes from one step to the next: columns of bytes: where from, how many, exclusive or"""
    d=(np.packbits(a,axis=1)^np.packbits(b,axis=1)); o=[]
    for x in range(8):
        y=0
        while y<H:
            if not d[y,x]: y+=1; continue
            e=y
            while e+1<H and (d[e+1,x] or e+2<H and d[e+2,x]): e+=1
            o.append((y*8+x,[int(v) for v in d[y:e+1,x]])); y=e+1
    return o
def lz(b):
    """tokens: 1 to 127 n plain bytes; 128+n, back: n bytes from there again. The shortest way"""
    n=len(b); INF=9**9; C=[INF]*(n+1); C[n]=0; T=[None]*n
    for i in range(n-1,-1,-1):
        for l in range(1,min(127,n-i)+1):
            if C[i+l]+1+l<C[i]: C[i]=C[i+l]+1+l; T[i]=(l,0)
        for o in range(1,min(i,255)+1):
            l=0
            while i+l<n and l<127 and b[i+l]==b[i+l-o]: l+=1
            for m in range(2,l+1):
                if C[i+m]+2<C[i]: C[i]=C[i+m]+2; T[i]=(m,o)
    r=[]; i=0
    while i<n: l,o=T[i]; r+=[128+l,o] if o else [l]+list(b[i:i+l]); i+=l
    return r
if __name__=='__main__':
    from PIL import Image
    r=lambda l:np.hstack([np.pad(x,1,constant_values=0) for x in l]); im=np.vstack([r([S[k](i) for k in range(4)]) for i in range(3)]+[r([title()]*4)]); Image.fromarray((im*255).astype(np.uint8)).resize((im.shape[1]*7,im.shape[0]*7),0).save('art.png'); tot=0
    for f in S:
        n=len(lz(np.packbits(f(0),axis=1).tobytes())); c=[sum(2+len(v) for _,v in runs(f(i),f((i+1)%3)))+1 for i in range(3)]; print(f.__name__,n,c); tot+=n+sum(c) if f is race else n+c[0]+c[1]
    print('title',len(lz(np.packbits(title(),axis=1).tobytes())),'scenes',tot)
