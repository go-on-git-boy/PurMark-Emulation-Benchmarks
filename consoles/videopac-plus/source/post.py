"""post.py : the pictures in the 8 colours of each scene: picN.npy -> posN.raw. Every main colour of the Dreamcast gets one colour of ours, or two in a pattern"""
import sys,os,numpy as np; sys.path.insert(0,os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools')); import film as F
PAL0=[0x000000,0x0e3dd4,0x00981b,0x00bbd9,0xc70008,0xcc16b3,0x9d8710,0xe1dee1,0x5f6e6b,0x6aa1ff,0x3df07a,0x31ffff,0xff4255,0xff98ff,0xd9ad5d,0xffffff]
rgb=lambda h:[h>>16,h>>8&255,h&255]
K,B,G,C,R,M,Y,W=range(8)
# source colour (4 bits each): colour, or (colour, second colour, how much of the second in 16ths)
A=[dict(lum=2|16|64|8, a={'942':(K,Y,8),'a63':Y,'c96':Y,'dba':Y,'000':K,'212':K,'201':K,'211':K,'402':(K,M,4),'413':(K,M,4),'514':(K,M,8),'724':M,'824':M,'924':M,'934':(M,R,4),'935':(M,R,4),'a35':(M,R,8),'b35':(M,R,8),'b45':(M,R,8),'c45':(M,R,12),'c34':(M,R,12),'d55':R,'d56':R,'e55':R,'f66':R,'f76':R,'f67':R,'b46':(K,R,8),'744':(K,R,8),'833':(K,R,8),'433':(K,B,8),'544':(K,B,8),'645':(K,B,12),'655':(K,B,12),'766':B,'876':B,'a87':B,'987':B,'b78':B,'f9a':R,'fbb':R,'fc9':Y,'eba':Y,'fdb':W,'ecb':W,'f86':Y,'c73':Y,'d83':Y,'a52':Y,'fff':W,'edd':W,'084':G,'2a7':G,'fc4':Y,'812':(K,R,8),'b22':R}),
 dict(lum=2|16|64|8, a={'000':K,'101':K,'202':K,'201':K,'301':(K,M,4),'413':(K,M,4),'514':(K,M,8),'724':M,'824':M,'a35':(M,R,8),'b45':(K,R,12),'a45':(K,R,12),'934':(K,R,8),'c56':(K,R,12),'f67':R,'f77':R,'f66':R,'e66':R,'f76':R,'fc9':Y,'fca':Y,'fb8':Y,'eb8':Y,'b76':(K,Y,8),'c87':(K,Y,12),'c23':(K,R,8),'812':(K,R,8),'823':(K,R,8),'e34':(K,R,12),'f53':Y,'f85':Y,'f63':Y,'c42':Y,'fb4':Y,'fb3':Y,'fc4':Y,'f99':R,'f9a':R,'fbb':W,'dcd':W,'fff':W,'bbb':W,'433':(K,B,8),'222':K,'888':B,'142':G,'263':G,'384':G,'084':G,'422':K,'411':K,'522':K,'696':G,'797':G,'8a8':G}),
 dict(lum=2|64|8, a={'000':K,'100':K,'101':K,'200':K,'210':K,'310':K,'311':K,'421':K,'411':K,'322':K,'521':(K,Y,8),'621':(K,Y,8),'632':(K,Y,8),'743':(K,Y,8),'831':Y,'832':Y,'842':Y,'843':Y,'a53':Y,'b53':Y,'c64':Y,'965':Y,'966':Y,'742':Y,'501':(K,R,8),'400':(K,R,8),'601':(K,R,8),'901':R,'b02':R,'d12':R,'a01':R,'534':(K,B,8),'533':(K,B,8),'432':(K,Y,8),'777':B,'666':B,'888':B,'554':(K,B,12),'a98':W,'bab':W,'ddd':W,'c89':R,'e9a':R,'fc4':Y,'245':(K,B,8)}),
 dict(lum=2|64|32|8, a={'a68':B,'000':K,'001':K,'101':K,'102':K,'111':K,'212':K,'311':K,'310':K,'411':(K,R,8),'421':K,'632':(K,Y,8),'622':(K,Y,8),'633':(K,Y,8),'943':(K,Y,8),'843':(K,Y,8),'931':Y,'a51':Y,'c51':Y,'c72':Y,'901':R,'b02':R,'d12':R,'801':R,'301':(K,R,4),'501':(K,R,8),'433':(K,B,8),'434':(K,B,8),'536':(K,B,8),'325':K,'214':K,'745':(K,B,8),'744':(K,B,8),'b78':B,'f9a':M,'f99':M,'f89':M,'e89':M,'866':B,'867':B,'777':B,'888':B,'dbb':W,'fdb':W,'fca':W,'fff':W,'eee':W,'fc4':Y,'fe2':Y,'fb1':Y,'f70':Y,'084':G,'2a7':G})]
A+=[dict(lum=64|2|16|8,a={'000':K,'101':K,'102':K,'202':K,'212':K,'213':K,'313':(K,M,4),'413':(K,M,4),'414':(K,M,4),'514':(K,M,8),'fc4':Y,'fb2':Y,'fe5':Y,'c92':Y,'a71':(K,Y,8),'b61':Y,'a51':(Y,R,8),'c72':Y,'941':(Y,R,8),'831':(K,R,10),'721':(K,R,8),'f67':R,'f66':R,'e67':R,'fff':W,'ccc':W,'999':B,'777':B,'396':G,'2a7':G,'d96':Y,'f86':(Y,R,8),'e98':(Y,R,6)}),
 dict(lum=2|16|64|8,a={'000':K,'101':K,'fc9':Y,'fda':Y,'fdb':(Y,W,8),'eb8':Y,'d23':(K,R,12),'c23':(K,R,8),'b22':(K,R,8),'e34':R,'d34':(K,R,12),'a44':(M,R,8),'b45':(M,R,8),'f67':R,'f76':R,'f88':R,'fb9':Y,'712':(K,R,8)})]
BAR=1
BY=np.array([[0,8],[12,4]]) # two points wide and high, so that a pattern is the same in every cell
def one(k,a=None):
    a=np.load(f'pic{k}.npy') if a is None else a; s=A[k]; src=np.array([[int(c,16)*17 for c in h] for h in s['a']],float); v=[x if isinstance(x,tuple) else (x,x,0) for x in s['a'].values()]; v=np.array(v)
    g=np.stack(np.meshgrid(*[np.arange(64)*255/63]*3,indexing='ij'),-1).reshape(-1,3); lg,la=F.lab(g),F.lab(src); near=np.empty(len(g),int)
    for i in range(0,len(g),20000): near[i:i+20000]=((lg[i:i+20000,None]-la[None])**2).sum(-1).argmin(1)
    n=near.reshape(64,64,64)[a[...,0]>>2,a[...,1]>>2,a[...,2]>>2]; h,w=n.shape[1:]; by=np.tile(BY,(h//2+1,w//2+1))[:h,:w]; i=np.where(v[:,2][n]>by[None],v[:,1][n],v[:,0][n]).astype(np.uint8)
    if k<4 and BAR: # the bar: in steps of 4 points, so that it needs no shapes of its own
        for t,f in enumerate(i): f[10:20,248:312]=K; f[13:17,248:248+4*round((t+1)*16/len(i))]=Y
    p=np.array([rgb(PAL0[j|(8 if s['lum']>>j&1 else 0)]) for j in range(8)],np.uint8); return i,p,s['lum']
if __name__=='__main__':
    for k in map(int,sys.argv[1:] or range(6)):
        i,p,l=one(k); p[i].tofile(f'pos{k}.raw'); open(f'lum{k}','w').write(str(l)); print(k,l)
