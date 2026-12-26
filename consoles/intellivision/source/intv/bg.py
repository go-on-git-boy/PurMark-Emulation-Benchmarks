"""bg.py : the parts that repeat (loudspeakers, bricks, curtains, audience, teeth, sky), drawn on the 8 by 8 grid at the places of the Dreamcast's pictures. Numbers are the console's colours"""
import numpy as np
K,BL,RD,TN,DG,GN,YE,WH,GR,CY,OR,BR,PK,VI,LG,PU=range(16)
W,H=160,96; Y,X=np.mgrid[0:H,0:W]
def art(s,a,b): # rows of text: # is a, . is b
    r=s.split(); return np.array([[a if c=='#' else b for c in l] for l in r])
def put(o,a,x,y,key=None):
    h,w=a.shape; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    b=a[y0-y:y1-y,x0-x:x1-x]; q=o[y0:y1,x0:x1]; q[:]=b if key is None else np.where(b==key,q,b)
SP8='''######## #......# #..##..# #......# #.####.# ##....## ##....## #.####.#'''
SP16='''################ #..............# #.....####.....# #....#....#....# #....#.##.#....# #....#....#....# #.....####.....# #....######....# #...#......#...# #..#...##...#..# #..#..####..#..# #..#..####..#..# #..#...##...#..# #...#......#...# #....######....# #..............#'''
WAVE='''................................ ........................####.... ..####................########## ########.............########### ##########..........############ ############......############## ################################ ################################'''
def eye(o,x,y,look=0,lid=0,c=PK):
    """a screen of 24 by 16 with an eye in its lower half. look -1 0 1, lid 0 open 1 half 2 shut"""
    o[y:y+16,x:x+24]=c; o[y+7,x+2:x+22]=K; o[y+6,x+5:x+19]=K; e=o[y+8:y+16,x:x+24]; yy,xx=np.mgrid[0:8,0:24]; m=((xx-11.5)/11.5)**2+((yy-2.5)/5)**2<1
    if lid==2: e[3,2:22]=K; e[4,5:19]=K; return
    e[m]=WH; q=e[:,8:16]; q[:]=GN; r=((xx[:,:8]-3.5-look*2)**2+(yy[:,:8]-3.5)**2); q[r<7]=K
    if lid==1: e[:4]=c; e[3,2:22]=K; q[:4]=GN; q[:4]=K
def flight(p=0,look=0,lid=0):
    o=np.full((H,W),PU); o[:8]=K
    yy,xx=np.mgrid[0:8,0:16]; wv=yy<3.5+2.6*np.sin(xx*np.pi/8+.4)
    for x in range(0,160,16): o[8:16,x:x+16]=np.where(wv,K,PU); o[40:48,x:x+16]=np.where(np.roll(wv,8,1),PU,RD)
    o[48:64]=RD
    d=np.zeros((8,16),bool); yy,xx=np.mgrid[0:8,0:16]; d=((xx-7.5)/8)**2+((yy-8)/7.5)**2<1
    for x in (0,48,64,96,128,144): q=o[56:64,x:x+16]; q[d]=OR
    o[64:]=K; s=np.roll(art(SP8,GR,K),p,0)
    for y in (64,72):
        for x in range(0,160,8): o[y:y+8,x:x+8]=s
    b=np.roll(art(SP16,GR,K),p,0)
    for x in range(0,160,16): o[80:96,x:x+16]=b
    hill=np.where(X<80,Y>=96-(X-48)//2,np.where(X<104,Y>=80,Y>=80+(X-104)//4)); edge=np.zeros((H,W),bool)
    for y in (80,88):
        for x in range(0,160,8):
            c=hill[y:y+8,x:x+8]
            if c.any(): o[y:y+8,x:x+8]=np.where(c,RD,K)
    eye(o,112,40,look,lid); return o
def race(p=0,look=0,lid=0,marks=1,gate=0):
    """p 0-15"""
    o=np.full((H,W),K); o[24:]=PU # the edges of the tongue: X+Y=132 left, X-Y=72 right
    top=Y>=40; left=(X+Y<132)&top; right=(X-Y>72)&top; road=top&~left&~right
    tl=(Y>=71-X//3)&left; tr=(Y>=43+(X-120)//3)&right
    o[road]=RD; o[tl]=WH; o[tr]=WH
    # gums: red bows along the edge; lines between the teeth, not in the cells of the upper edge
    for m,u,s in ((tl,132-X-Y,1),(tr,X-Y-72,-1)):
        o[m&(u<=5)&((X*s+p+4)%8<5)]=RD
        for y in range(40,96,8):
            for x in range(0,160,8):
                q=o[y:y+8,x:x+8]
                if marks and (q==WH).all(): q[:,(-p*s)%8]=K
    for y in range(56,96,8): # marks on the tongue
        x=(96+(y-48)//2)//8*8; q=o[y:y+8,x:x+(16 if y>72 else 8)]
        if marks: q[(np.arange(8)+8-p+y//8*4)%8<3]=PU
    o[24:32,88:120]=np.where(((X[24:32,88:120]//2+Y[24:32,88:120]//2+gate)%2==0),WH,K); o[31,88:120]=K; o[32:42,88:91]=WH; o[32:42,117:120]=WH
    eye(o,64,16,look,lid); return o
BRICK='''####.### ####.### ####.### ........ #.###### #.###### #.###### ........'''
def crowd(jump=0,eyes=0):
    o=np.full((H,W),K); b=np.tile(art(BRICK,1,0),(12,20)); w=(Y>=8)&(Y<64); r=Y//4; q=np.where(r%2==0,5,2); bx=(X-q)//8*8+q+3.5; by=r*4+1.5
    o[w&(b==1)&((((bx-79.5)/41)**2+((by-40)/33)**2)<1)]=RD; cc=((X//8*8+3.5-79.5)/24)**2+((Y//8*8+3.5-40)/28)**2; o[(o==RD)&(cc<-1)]=OR
    f=X%16; c=(X<40)|(X>=120); o[c&(Y>=0)&(Y<64)]=RD; o[c&(Y>=0)&(Y<64)&(f>7)]=PU; o[c&(Y>=0)&(Y<64)&((f==7)|(f==3)|(f==15)|(f==10)|(f==14))]=K
    o[(((X-79.5)/44)**2+((Y-66)/6)**2<1)]=RD
    HEAD=art('''.#..........#... .##........##... .############... ##############.. ##############.. ##############.. .############... ..##########....''',1,0)
    if eyes: HEAD=art('''.#..........#... .##........##... .############... ###..####..###.. ###..####..###.. ##############.. .############... ..##########....''',1,0)
    cs=[OR,RD,OR,GR,OR,RD,OR,OR,RD,WH,OR,RD,GR,OR,RD]
    for j,y in enumerate(range(64,96,8)):
        o[y:y+8]=K
        for i in range(-1,11):
            h=np.where(np.roll(HEAD,-(jump and (i+j)%2),0)==1,cs[(i+j*4+15)%15],K); put(o,h,i*16+8*(j%2),y)
    return o
def battle(look=(0,0,0,0),lid=(0,0,0,0),flame=0):
    o=np.full((H,W),K); t=art('''######## ##.....# .##...## ..#...#. ..##.##. ...###.. ######## ........''',GR,K)
    for x in range(0,160,8): o[8:16,x:x+8]=t
    b=art(SP16,GR,K)
    for y in (24,40,56):
        for x in (0,16,32,112,128,144): o[y:y+16,x:x+16]=b
    for i in range(4): eye(o,32+i*24,32,look[i],lid[i])
    o[48:72,48:112]=PU; yy,xx=np.mgrid[0:8,0:8]; fl=yy>=2+3*np.abs(np.sin(xx*1.3+flame*2))
    for x in (56,96): o[56:64,x:x+8]=np.where(fl,YE,PU); o[64:72,x:x+8]=YE
    o[72:88]=RD; o[80,:]=K; o[(Y>80)&(Y<88)&((X+Y//8*8)%32==0)]=K
    HEAD=art('''.#..........#... .##........##... .############... ##############.. ##############.. ##############.. .############... ..##########....''',1,0)
    for i in range(10): q=o[88:96,i*16:i*16+16]; q[:]=np.where(HEAD==1,[OR,RD,OR,GR,OR][i%5],K)
    return o
if __name__=='__main__':
    from cells import STIC,split; from PIL import Image
    L=[flight(),flight(3,1,1),race(),race(5,-1,2),crowd(),crowd(0,1),battle(),battle((1,0,-1,0),(0,1,0,2))]
    for a in L:
        s=set(); bad=0
        for y in range(0,96,8):
            for x in range(0,160,8):
                c=a[y:y+8,x:x+8]; u=np.unique(c); bad+=len(u)>2 or (len(u)==2 and min(u)>7)
                if len(u)>1: f=min(u); s.add((c==f).tobytes())
        print(len(s),bad)
    Image.fromarray(np.vstack([np.hstack([STIC[a] for a in L[i:i+2]]) for i in range(0,8,2)])).resize((320*4,96*4*4),0).save('/tmp/v/bg.png')
