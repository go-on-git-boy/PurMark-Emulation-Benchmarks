"""pack.py OUT.bin: 512 KB: 127 banks of 3968 bytes (seen at 3000), and the program in the last 4 KB (always at 2000). EXPECT=number"""
import sys,os,pickle,subprocess,tempfile,shutil; from enc import *; from zones import DF; from sound import RECS
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.environ.get('RENDER') or HERE); from common import glyph
STEP=3; P=pickle.load(open(HERE+'/pages.pkl','rb')); Z=pickle.load(open(HERE+'/zones.pkl','rb')); O=np.load(HERE+'/idx.npz'); O=[O['arr_%d'%s] for s in range(4)]
LIMIT=int(os.environ.get('LIMIT','56000'))
PM=np.array([(a,b,c,6-a-b-c) for a in range(4) for b in range(4) for c in range(4) if len({a,b,c})==3])
G=int(os.environ.get('EDGE','1')) # the number that the edge of the screen shows
def order(o,z,fixed=False,dark=False,want=None,wt=None):
    """gives the four colours of each half their numbers. The edge of the screen shows the colour that the picture has at its edge most (the same number on both sides),
    and the numbers that the program writes first and last keep their colours from band to band, so that no half line shows"""
    o=o.copy(); n=len(PM); prev=None; back=[]; I,J=[g.ravel() for g in np.meshgrid(range(n),range(n),indexing='ij')]; WT=np.array(wt or [2,2,8,30,30,8,2,1.5],float) # weights of numbers 0 to 3 left, 0 to 3 right (written: left 3 2 1 0, right 3 2 1 0)
    edge=[]; pal=[]
    for y,h,sp,A,B in z:
        el=int(np.bincount(o[:,y:y+h,0].ravel(),minlength=4).argmax()); er=int(np.bincount(o[:,y:y+h,159].ravel(),minlength=4).argmax())
        if dark: el,er=(int(DF[C,0].argmin()) for C in (A,B))
        for v in ((0,)+tuple(want) if want and not y else want or ()):
            if v in A and v in B: el,er=list(A).index(v),list(B).index(v); break
        A,B=np.array(A),np.array(B); ok=(PM[I][:,G]==el)&(PM[J][:,G]==er); C=np.concatenate([A[PM[I]],B[PM[J]]],1); pal.append(C) # PM[i][k]: which old number gets number k
        base=np.where(ok,0,1e12)
        if fixed: base=np.where((PM[I]==range(4)).all(1)&(PM[J]==range(4)).all(1),0,1e12)
        if prev is None: prev=base; back.append(None); continue
        cost=np.zeros((n*n,n*n),np.float32); P=pal[-2]
        for k in range(8): cost+=WT[k]*np.minimum(DF[np.ix_(P[:,k],C[:,k])],DF[np.ix_(C[:,k],P[:,k])].T)
        t=prev[:,None]+cost; back.append(t.argmin(0)); prev=t.min(0)+base
    k=int(prev.argmin()); ks=[k]
    for bk in back[:0:-1]: k=int(bk[k]); ks.append(k)
    b=[]; ks=ks[::-1]
    for i,((y,h,sp,A,B),k) in enumerate(zip(z,ks)):
        for x0,x1,p in ((0,sp*4,PM[I[k]]),(sp*4,160,PM[J[k]])): m=np.zeros(4,np.uint8); m[p]=range(4); o[:,y:y+h,x0:x1]=m[o[:,y:y+h,x0:x1]]
        C=[int(v) for v in pal[i][k]]; b+=[z[i+1][0]*2-1 if i+1<len(z) else 200]+C[3::-1]+C[:3:-1]
    return o,[z[0][2]|(2 if fixed else G)<<6]+b+[245]+[0]*8
def bts(o): return np.packbits(np.unpackbits(o.reshape(-1,1),axis=1)[:,6:].reshape(-1)).reshape(-1,4000)
R=Rom(); START=[]; LISTS=[]; film=[]
def begin(): R.room(64); a=len(R.b); START.append((0x80|a//BANK,a%BANK&255,0x30|a%BANK>>8))
t,l=order(P['title'][0][None],P['title'][1],want=(1,112,0)); begin(); ops(R,np.zeros(4000,np.uint8),bts(t)[0],np.ones(4000),1e9); LISTS.append(l)
for s in range(4):
    o,l=order(O[s],Z[s],dark=s==3,wt={1:[8,6,4,12,12,4,6,10],3:[12,8,3,6,20,8,3,2]}.get(s),want=(112,) if s==2 else None); B=bts(o); LISTS.append(l); begin(); cur=np.zeros(4000,np.uint8); T=[]; pl=np.zeros((100,2,4),int)
    for y,h,sp,A,C in Z[s]: pass
    F=[]
    for i,t in enumerate(B):
        d=cur^t; e=((d&3)>0).astype(int)+((d&12)>0)+((d&48)>0)+((d&192)>0); T.append(ops(R,cur,t,e,LIMIT if i else 1e9)); F.append((cur.copy(),int((cur!=t).sum())))
    film.append([f for f,_ in F]); print(s,'cycles mean %d max %d, bytes put off mean %.1f max %d'%(np.mean(T[1:]),max(T[1:]),np.mean([n for _,n in F]),max(n for _,n in F)))
r=P['res'][0]; q,l=order(np.stack([r,P['yes'],P['no']]),P['res'][1],True); q=bts(q); LISTS.append(l); begin(); z=np.zeros(4000,np.uint8); ops(R,z,q[0],np.ones(4000),1e9)
for k in (1,2): begin(); ops(R,z.copy(),q[k],np.ones(4000),1e9)
R.pad(); snd=len(R.b)//BANK; R.b+=RECS; R.pad(); n=len(R.b)//BANK; print('banks',n,'of 127',R.stat); assert n<=127
W=tempfile.mkdtemp(); [shutil.copy(HERE+'/g/'+f,W) for f in ('hot.s','main.c')]
open(W+'/defs.inc','w').write('SNDBANK = %d\nWAIT = %s\n'%(snd,os.environ.get('WAIT','8')))
ex=int(os.environ.get('EXPECT','BBE1DDF4'),16)
def arr(v): return '{'+','.join(str(int(x)) for x in v)+'}'
def cell(c): # a sign as 7 rows of 2 bytes, colour 1
    g=[0]*7 if c=='~' else glyph(c); return [x for v in g for x in divmod(sum(1<<(2*b+4) for b in range(5) if v>>b&1),256)]
open(W+'/tables.h','w').write('#define EXPECT 0x%08XUL\n#define STEP %d\n#define PICS %d\nconst u8 BLACK[]=%s;\n'%(ex,STEP,600//STEP,arr([20,199]+[0]*8+[245]+[0]*8))+''.join('static const u8 L%d[]=%s;\n'%(i,arr(l)) for i,l in enumerate(LISTS))+'static const u8 *const PALS[]={L0,L1,L2,L3,L4,L5};\nstatic const u8 START[][3]={'+','.join(arr(s) for s in START)+'};\nstatic const u8 ROWS[]='+arr(P['rows'])+';\nstatic const u8 FONT[17][14]={'+','.join(arr(cell(c)) for c in '0123456789ABCDEF.')+'};\n')
def run(*a): subprocess.run(a,cwd=W,check=True)
run('sdasz80','-plosgff','hot.rel','hot.s'); run('sdcc','-mz80','--opt-code-size','--max-allocs-per-node','20000','--disable-warning','85','-c','main.c')
run('sdcc','-mz80','--no-std-crt0','--code-loc','0x21D0','--data-loc','0x4FA0','hot.rel','main.rel','-o','game.ihx')
last=bytearray(b'\xff'*4096); seen=set()
for l in open(W+'/game.ihx'):
    r=bytes.fromhex(l[1:])
    if r[3]==0 and r[0]:
        a=(r[1]<<8|r[2])-0x2000; assert 0<=a and a+r[0]<=4096,hex(a); 
        for i in range(r[0]): assert a+i not in seen,('two things in one place',hex(a+i)); seen.add(a+i)
        last[a:a+r[0]]=r[4:4+r[0]]
m=open(W+'/game.map').read(); print('program',len(seen),' '.join(' '.join(x.split()[:3]) for x in m.split('\n') if x.startswith(('_DATA ','_BSS ','_CODE ','_INIT'))))
rom=b''.join(bytes(R.b[i*BANK:(i+1)*BANK])+b'\xff'*128 for i in range(n)); rom+=b'\xff'*(127*4096-len(rom))+bytes(last); open(sys.argv[1],'wb').write(rom)
shutil.rmtree(W)
