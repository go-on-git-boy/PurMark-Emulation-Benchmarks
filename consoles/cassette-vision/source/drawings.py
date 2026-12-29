from fit import *; import time
from concurrent.futures import ProcessPoolExecutor
Z=dict(np.load('targets.npz'))
def art(s): return np.array([[c=='#' for c in r] for r in s.split()])
S=lambda y0,y1,x,c,s=0,e=75:Obj('S',y0,y1,x,c,e=e,slope=s)
Rr=lambda y0,y1,x,c,m,e:Obj('R',y0,y1,x,c,m,e=e)
HEADS=art('#.....#. ##...##. #######. #######. #######. .#####.. ........')
RING=art('.#####.. #.....#. #..#..#. #.....#. .#####.. ........ ........')
TRUSS=art('######## #...#... .#.#.#.# ..#...#. ######## ........ ........')
EYEW=art('........ ..####.. .######. .######. .######. ..####.. ........')
PUP=art('.......# .......# ...##..# ...##..# ...##..# .......# .......#')
NECK=art('..##... ..##... ..##... ..##... ..##... ..##... ..##...')
BODL=art('.....## ##..### ####### .###### ..##### .###### ###..##')
BODR=BODL[:,::-1]
HEAD=art('..###.. ..###.. ...#... .#####. ####### #.###.# ..###..')
LEGS=art('..###.. ..#.#.. ..#.#.. ..#.#.. ..#.#.. .##.##. .......')
LAMP=art('.#####. .#####. ..###.. ..###.. ...#... ....... .......')
CUR=art('###.##. ###.##. ###.##. ###.##. ###.##. ###.##. ###.##.')
m=lambda a:a[:,::-1]
CTL=art('####### #####.. ###.... ##..... #...... #...... .......'); CBL=CTL[::-1]
EAR=art('.#..... .##.... .###... .####.. .#####. .###### .######'); EIN=art('....... ....... ..#.... ..##... ..###.. ..####. ..####.')
EYL=art('....... ..####. .###### .###### ..####. ....... .......'); EPU=art('####### ###..## ...##.. ...##.. ....... ....... .......')
NOS=art('....... .#####. .#####. ..###.. ....... ....... .......'); MOL=art('......# ......# ......# #.....# ##...## .#####. .......')
WHI=art('##..... ..###.. .....## ....... ....... .###### #......')
CHIN=art('####### ####### .#####. ....... ....... ....... .......')
TIT=[S(20,38,22,6),S(20,38,56,0),S(38,40,28,6),S(38,40,50,0),S(14,17,31,6),S(14,17,47,0),S(17,20,20,7),S(17,20,58,0),Obj('T',10,17,25,6,EAR),Obj('T',10,17,46,6,m(EAR)),Obj('T',10,17,25,4,EIN),Obj('T',10,17,46,4,m(EIN)),
 Obj('T',31,38,22,0,CBL),Obj('T',31,38,49,0,m(CBL)),Obj('T',22,29,27,7,EYL),Obj('T',22,29,44,7,EYL),Obj('T',22,29,27,0,EPU),Obj('T',22,29,44,0,m(EPU)),Obj('T',28,35,35,4,NOS),Obj('T',32,39,32,0,MOL),Obj('T',32,39,38,0,m(MOL)),Obj('T',27,34,14,7,WHI),Obj('T',27,34,57,7,m(WHI))]
FRL=art('####### #...... #...... #...... #...... #...... #######'); EPM=art('....... ...##.. ...##.. ...##.. ....... ....... .......')
CHK=art('.#.#.#. #.#.#.# .#.#.#. #.#.#.# ....... ....... .......')
CURF=art(' '.join(['#######']*7))
def weight(n):
    w=np.ones((H,W)); T=Z[n]
    if n=='title': w[45:]=2; w[24:32]=2.5; w[33:44,30:45]=1.6; pass
    if n=='race': w[34:,:13]=.35; w[11:21,31:42]=2.5; w[16:28,42:56]=1.5
    if n=='flight': w[27:35,52:62]=4
    if n=='battle': w[21:31,22:56]=1.5; w[31:44,20:53]=1.6
    return w
seeds={'race':[S(21,58,0,5),S(27,58,40,7,-1.62),S(30,58,38,6,-1.25),S(28,58,41,4,-1.27),S(29,58,50,5,.84),Obj('T',16,20,43,7,CHK),Obj('T',16,20,50,7,CHK)],
'flight':[S(0,14,0,5),S(14,34,0,4),S(34,39,0,6),S(39,58,0,0),Rr(39,53,1,1,RING,75),S(48,58,30,4),S(52,58,0,4),Obj('T',23,30,53,0,FRL),Obj('T',23,30,60,0,m(FRL)),Obj('T',23,30,56,7,EYL),Obj('T',23,30,56,0,EPM)],
'crowd':[S(5,7,31,5),S(5,7,46,0),S(7,10,26,5),S(7,10,51,0),S(10,15,22,5),S(10,15,55,0),S(15,45,20,5),S(15,45,57,0),Obj('T',7,38,34,6,CURF),Obj('T',7,38,41,6,CURF)]+[Obj('T',5,40,x,4,CUR) for x in (1,9,59,67)]+[Rr(38,45,0,6,HEADS,75),Rr(45,52,4,6,HEADS,75),Rr(52,58,0,6,HEADS,75)],
'battle':[Rr(12,19,1,1,RING,75),Rr(31,45,1,1,RING,75),S(8,45,19,0),S(21,30,21,4),Rr(22,29,21,7,EYEW,75),Rr(22,29,21,0,PUP,75),S(21,30,53,0),Rr(12,19,58,1,RING,75),Rr(31,45,58,1,RING,75),S(45,58,0,5),Rr(52,58,0,6,HEADS,75),Rr(7,14,0,7,TRUSS,75),
 Obj('T',14,35,34,6,NECK),Obj('T',35,42,30,4,BODL),Obj('T',35,42,37,4,BODR),Obj('T',33,40,21,7,HEAD),Obj('T',40,46,21,7,LEGS),Obj('T',32,39,46,6,HEAD),Obj('T',39,45,46,6,LEGS),Obj('T',34,41,12,2,HEAD),Obj('T',41,47,12,2,LEGS),Obj('T',33,40,54,1,HEAD),Obj('T',40,46,54,1,LEGS),Obj('T',14,21,22,5,LAMP),Obj('T',14,21,46,5,LAMP)],'title':TIT}
def region(n):
    m=np.zeros((H,W),bool)
    if n=='crowd': m[38:]=1; m[5:15]=1; m[:,:19]=1; m[:,58:]=1
    if n=='flight': m[39:47]=1; m[20:39,50:]=1; m[47:]=1
    if n=='race': m[15:21,42:58]=1; m[19:]=1
    if n=='battle': m[12:43,:20]=1; m[12:43,53:]=1; m[52:]=1; m[:10]=1
    return m
words=dict(title=0,flight=170,race=100,crowd=0,battle=0); tiles=dict(title=15,flight=9,race=8,crowd=10,battle=0)
def job(n,only=None):
    P=np.zeros((H,W),np.uint8); [q.draw(P) for q in seeds[n]]; T=np.where(region(n),P,Z[n]); T=T.copy()
    if n=='title': T[:9]=0; T[41:]=0; T[:,60:]=0
    if n=='race': q=T[16:20,42:55]; q[q==5]=7
    o,P,u,e=fit(T,[0,1,2,3,4,5,6,7],seeds[n],words=words[n],tiles=tiles[n],have=[CUR] if n=='crowd' else (),wt=weight(n),maxtile=28,free=only,ymax=41 if n=='title' else 58); return n,o,P,e
ACT={'flight':[('chain',0,0,0)],'race':[('far',0,0,0),('near',0,0,0)],'crowd':[('cat',0,0,0),('ear',0,0,0)],'battle':[]}
Z['near']=Z['trucks'].copy(); Z['near'][:,41:]=255; Z['far']=Z['trucks'].copy(); Z['far'][:,:44]=255
q=Z['chain'][38:]; q[(q==4)&(np.arange(q.shape[1])>40)]=6; Z['chain'][44:47,43:45]=0; Z['chain'][50:52,46:52]=0
FREE=int(__import__('os').environ.get('FREE','2'))
FUL=art(' '.join(['#######']*7))
BALL=art('..###.. .#.#.#. ##.#.## #######  ##.#.## .#.#.#. ..###..'); GRIP=art('####### .#####. ..###.. ..###.. ..###.. ....... .......')
CATH=art('#.....# ##...## ####### #..#..# ####### .##.##. ..###..'); CATB=art('.#####. #.###.# #.###.# #.###.# ..###.. .#####. .#####.'); CATL=art('.##.##. .##.##. .##.##. ##...## ....... ....... .......')
EARM=art('..####. .##..## .#.##.# .#.#..# .##.##. ..#.#.. ..###..')
NEK=art(' '.join(['.#####.']*7)); EYW=art('###.### ###.### ###.### ....... ....... ....... .......'); EYB=art('....... .##.##. .##.##. ....... ....... ....... .......')
def chead(y,c): return [Obj('T',y-5,y+2,24,c,EAR),Obj('T',y-5,y+2,37,c,m(EAR)),Obj('T',y,min(58,y+14),27,c,FUL),Obj('T',y,min(58,y+14),34,c,FUL),Obj('T',y-1,y+5,31,8,FUL),Obj('T',y+6,y+9,31,15,EYW),Obj('T',y+6,y+9,31,8,EYB)]
CAB=art('####### #.....# #.....# ####### ####### ####### #######'); BUM=art('####### ####### ....... ....... ....... ....... .......'); WHE=art('.##.##. .##.##. ....... ....... ....... ....... .......')
SM=art('####### #.###.# ####### ####### ....... ....... .......'); SMB=art('....... ....... ....... ....... ####### .#...#. .......')
WL=art('##..... ##..... ##..... ....... ....... ....... .......')
SE={'near':[Obj('T',42,45,31,8,WL),Obj('T',42,45,38,8,m(WL)),Obj('T',25,32,34,10,CATH),Obj('T',31,40,31,14,FUL),Obj('T',31,40,38,14,FUL),Obj('T',40,42,31,15,BUM),Obj('T',40,42,38,15,BUM)],'far':[Obj('T',22,29,50,10,CATH),Obj('T',28,34,50,14,FUL),Obj('T',34,36,50,15,BUM),Obj('T',36,38,50,8,WL),Obj('T',36,38,50,8,m(WL))],
'chain':[Obj('T',0,5,27,15,FUL),Obj('T',0,5,34,15,FUL)]+chead(20,9)+[Obj('T',5,24,31,15,NEK)]+chead(46,14)+[Obj('T',34,50,31,9,NEK)],
 'cat':[Obj('T',13,20,37,9,BALL),Obj('T',20,23,37,8,GRIP),Obj('T',23,30,37,15,CATH),Obj('T',30,37,37,15,CATB),Obj('T',37,41,37,15,CATL)],'ear':[Obj('T',22,29,60,15,EARM),Obj('T',29,36,60,15,LEGS)]}
def busy(objs): return np.array([sum(o.y0<=y<o.y1 for o in objs) for y in range(H)])
def full(n):
    fr=[set() if k<FREE and n!='title' else set(range(8 if n=='title' else 0,H)) for k in range(12)]; A=[]; C=np.full((H,W),255,np.uint8)
    MINE={'race':(2,3,4,6,7),'flight':(2,3,4,5,6,7),'crowd':(2,3)}.get(n,()); keep=[set(f) for f in fr]; fr=[f if k in MINE else set() for k,f in enumerate(fr)]
    for name,_,words,tl in ACT.get(n,[]):
        T=Z[name]; w=np.where(T==255,1.1,1.6 if n!='flight' else 1.); w[T==0]=1.3; w[40:][T[40:]==0]=3; w[40:][np.isin(T[40:],(4,7))]=2; w[T==4]=1.8; w[40:][T[40:]==6]=1.3
        q,PA,fr,e2=fit(T,[8,9,10,11,12,14,15],SE.get(name,()),words=words,tiles=tl,free=fr,prio=1,wt=w,maxtile=21); A.append((name,q)); C=np.where(PA==255,C,PA); print(n,name,len(q),'left %.0f'%e2)
    fr=[fr[k] if k in MINE else keep[k] for k in range(12)]
    n,o,P,e=job(n,fr); return n,o,A,np.where(C==255,P,C).astype(np.uint8),busy(o+[q for _,x in A for q in x])
if __name__=='__main__':
    import pickle; t0=time.time()
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(full,('title','flight','race','crowd','battle')))
    for n,o,A,P,b in L: print(n,len(o),sum(len(q) for _,q in A),'tiles',len({q.mask.tobytes() for q in o+[y for _,x in A for y in x] if q.kind=='T'}),'most in a row',b.max(),'rows over 10:',(b>10).sum())
    pickle.dump({n:(o,A) for n,o,A,P,b in L},open('drawings.pkl','wb')); print('%.0f s'%(time.time()-t0))
    Image.fromarray(np.hstack([np.vstack([pic(Z[n]),pic(P)]) for n,o,A,P,b in L])).resize((1875,480),0).save('drawings.png')
