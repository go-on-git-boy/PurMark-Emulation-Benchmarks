"""pages.py: the title with its cat and the result page, in the console's own signs"""
import os,numpy as np; from pic import W,Y,C,G,M,R,B,K,O,DM,solve
from pack import chip
BIG={'P':"####.|#...#|#...#|####.|#....|#....",'u':".....|#...#|#...#|#...#|#...#|.####",'r':"....|#.##|##..|#...|#...|#...",'M':"#...#|##.##|#####|#.#.#|#...#|#...#",'a':".....|.###.|....#|.####|#...#|.####",'k':"#...|#..#|#.#.|##..|#.#.|#..#"}
F3={' ':"00000",'0':"75557",'1':"26227",'2':"71747",'3':"71317",'4':"55711",'5':"74717",'6':"74757",'7':"71122",'8':"75757",'9':"75717",'A':"25755",'B':"65656",'C':"34443",'D':"65556",'E':"74647",'F':"74644",'G':"34553",'H':"55755",'I':"72227",'K':"55655",'L':"44447",'M':"57755",'N':"65555",'O':"25552",'P':"65644",'R':"65655",'S':"34216",'T':"72222",'U':"55557",'V':"55552",'W':"55775",'Y':"55222"}
def say(p,y,x,t,c):
    for i,ch in enumerate(t):
        for r,d in enumerate(F3[ch]):
            for b in range(3):
                if int(d)>>(2-b)&1: p[y+r,x+i*4+b]=c
def signs(p):
    """squares of colors -> signs; the drawing keeps to one color for each sign"""
    q=p.reshape(16,2,32,2).transpose(0,2,1,3).reshape(512,4); o=np.zeros(512,int)
    for i,v in enumerate(q):
        c=[x for x in v if x!=K]
        if c: u=max(set(c),key=c.count); o[i]=u*16+sum(8>>k for k in range(4) if v[k]!=K)
    return chip(o)
def words(v,row,x,t): v[row*32+x:row*32+x+len(t)]=[ord(c)&63 for c in t]
def title():
    p=np.full((32,64),K); x=12
    for c in "PurMark":
        g=BIG[c].split('|')
        for r,l in enumerate(g):
            for i,ch in enumerate(l):
                if ch=='#': p[r,x+i]=Y
        x+=len(g[0])+1
    cat=open(os.path.dirname(os.path.abspath(__file__))+'/cat.txt').read().split(); col={'o':O,'r':R,'w':W,'k':K,'y':Y,'g':G,'m':M}
    for r,l in enumerate(cat):
        for i,ch in enumerate(l):
            if ch!='.': p[8+r,i]=col[ch]
    say(p,26,6,"APF MP1000 V2",W); return signs(p)
def result(t="AS IT SHOULD BE",c=G,x=2):
    p=np.full((32,64),K); say(p,0,12,"FULL SPEED",Y); say(p,6,12,"42 SECONDS",O); say(p,26,x,t,c); v=signs(p)
    words(v,7,0," YOU HAVE BEEN MEASURED.        "); words(v,8,0," PICTURES THAT CAME LATE:       "); return v
NUMAT=0x200+10*32+4+2; LATEAT=0x200+8*32+27 # 8 digits, 3 rows of signs: the number starts at row 10
def digits():
    o=[]
    for c in "0123456789ABCDEF":
        p=np.full((6,4),0)
        for r,d in enumerate(F3[c]):
            for b in range(3): p[r,b]=int(d)>>(2-b)&1
        for r in range(3):
            for k in range(2): q=p[r*2:r*2+2,k*2:k*2+2].ravel(); o.append(0x80|4<<4|int(q@[8,4,2,1]))
    return o
