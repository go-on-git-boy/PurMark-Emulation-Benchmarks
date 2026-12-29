"""pages.py: the title and the result page as signs -> pages.pkl. dict: O 416 signs, P 27 colours (first*8+ground), fix, spr"""
from fit import *; import pickle,cells; from scipy import ndimage as nd
from signs import view3
W,Y,C,G,M,R,B,K=range(8)
SMALL=dict(P="#### #...# #...# ####. #.... #....".split())
BIG={'P':["####.","#...#","#...#","####.","#....","#...."],'u':[".....",".....","#..#.","#..#.","#..#.",".###."],'r':["....","....","#.##","##..","#...","#..."],'M':["#...#","##.##","#####","#.#.#","#...#","#...#"],'a':["....","....",".##.","...#",".###","####"],'k':["#...","#...","#..#","#.#.","##..","#.##"]}
code=lambda c:{' ':0,'.':0x34,',':0x35,':':0x3C}.get(c) if c in ' .,:' else (0x10+int(c) if c.isdigit() else 0x1A+ord(c)-65)
PC[0x3C]=bits(np.array([[0,0,0,8,0,0,0,8]],np.uint8))[0]
class Page:
    def __init__(s,fix,p): s.O=np.zeros(416,np.uint8); s.P=[p]*26; s.fix=fix
    def line(s,y,t,col,ground,second=False,x=1):
        """words: the first sign makes the row a row of letters"""
        s.P[y]=col*8+ground; s.O[y*16:y*16+16]=0; s.O[y*16]=0x40
        for i,c in enumerate(t): s.O[y*16+x+i]=code(c)
    def blocks(s,y,px,pal):
        """px: rows of 48 points of colours: 2 a sign row; pal: (first, ground) for each sign row"""
        f2,b2=s.fix
        for r,(f1,b1) in enumerate(pal):
            s.P[y+r]=f1*8+b1
            for x in range(16):
                q=px[2*r:2*r+2,3*x:3*x+3].ravel(); best=None
                for hi,(f,b) in enumerate(((f1,b1),(f2,b1),(f1,b2),(f2,b2))):
                    v=[0 if DM[c,b]<=DM[c,f] else 1 for c in q]; e=sum(min(DM[c,b],DM[c,f]) for c in q); n=sum(k<<i for i,k in zip((2,1,0,5,4,3),v)); 
                    if hi*64+n in (0x40,0xC0): e+=.0; 
                    if hi*64+n==0x40: n=0; hi=0 # an empty sign: only the ground counts
                    if hi*64+n==0xC0: n=0; hi=2
                    if best is None or e<best[0]: best=(e,hi*64+n)
                s.O[(y+r)*16+x]=best[1]
if __name__=='__main__':
    from PIL import Image
    t=Page((W,B),Y*8+B); px=np.full((8,48),B); x=6
    for c in "PurMark":
        g=BIG[c]
        for r,l in enumerate(g):
            for i,ch in enumerate(l):
                if ch=='#': px[2+r,x+i]=Y
        x+=len(g[0])+1
        if c=='r' and x<24: pass
        if c=='M': px[1,x-6]=px[1,x-2]=R
    print('width',x); t.blocks(0,px,[(Y,B)]*4)
    t.line(4,"  EMULATION",W,B); t.line(5,"  BENCHMARKS",W,B)
    a=np.array([[ {'.':B,'o':Y,'r':R,'w':W,'k':K,'b':B}[c] for c in l] for l in open('cat.txt').read().split()]) 
    t.blocks(7,a,[(Y,R)]*4+[(Y,K)]*2+[(Y,R)]*9)
    t.line(22,"  ARCADIA 2001",W,B); t.line(23,"  VERSION 2",W,B); t.line(24," YOU ARE BEING",M,B); t.line(25,"    MEASURED",M,B); t.P[6]=Y*8+B; t.O[96:112]=0xC0
    # small figures: green irises, black pupils: (colour, x, y, rows)
    t.spr=[(G,35,124,[0x7E,0xE7,0xE7,0x7E,0,0,0,0]),(G,77,124,[0x7E,0xE7,0xE7,0x7E,0,0,0,0]),(K,35,122,[0xFF,0,0x18,0x18,0,0,0,0]),(K,77,122,[0xFF,0,0x18,0x18,0,0,0,0])]
    r=Page((W,K),R*8+K)
    teeth=[[ "rrrrrrrr"*6,"rrrrrr.r"*6,".rrrr..."*6,"........"*6 ],[ "........"*6,".rrrr..."*6,"rrrrrr.r"*6,"rrrrrrrr"*6 ]]
    for y,g in zip((0,24),teeth): r.blocks(y,np.array([[R if c=='r' else W for c in l] for l in g]),[(R,K)]*2)
    r.O[32:48]=0; r.P[2]=W*8+K
    for y,l,c in ((3,"YOU HAVE BEEN",Y),(4,"MEASURED",Y),(6,"SCENE   FPS LOW",C),(7,"FLIGHT",W),(8,"RACE",W),(9,"CROWD",W),(10,"BATTLE",W),(12,"FULL SPEED:",Y),(13,"42 SECONDS",Y),(15,"THAT IS",M),(16,"ALL OF YOU.",M),(18,"SAME RUN CHECK",W),(19,"",Y),(20,"",G),(21,"",G),(22,"ARCADIA 2001",C),(23,"VERSION 2",C)): r.line(y,l,c,K)
    r.spr=[]; pickle.dump(dict(title=vars(t),res=vars(r)),open('pages.pkl','wb'))
    def look(p):
        v=np.repeat(np.repeat(view3(dict(kind=[0]*26,P=[p.P],O=[p.O],fix=p.fix),0),5,1),4,0)
        for c,x,y,g in p.spr:
            for i,b in enumerate(g):
                for j in range(8):
                    if b>>(7-j)&1: v[(y+2*i)*4:(y+2*i+2)*4,(x+j)*5:(x+j+1)*5]=C8[c]
        return v
    Image.fromarray(np.hstack([look(t),look(r)])).save('look.png')
