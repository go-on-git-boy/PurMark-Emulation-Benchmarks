# master.py : makes plain.npz, the pictures of the Dreamcast game that the NES version is made of (needs pics, see README)
import os,subprocess,numpy as np,concurrent.futures as cf,sys
INKS=[]
def P(k,w,h,a=0,b=0,lay=-1,o=6,*x):
    os.environ['INK']='1.025' if lay==L(4,16) else INKS[0] if INKS else '1.12'
    return np.frombuffer(subprocess.run(['./pics',k,str(w),str(h),str(o),str(a),str(b),str(lay&0xffffffff)]+[str(i) for i in x],capture_output=True).stdout,np.uint8).reshape(h,w,4)
L=lambda *b:sum(1<<i for i in b); J={}
NC=32; J['fl_bg']=('s',256,240,0,0,L(1,2,3,4,16),6,4)
for i in range(NC): J[f'fl_chain{i}']=('s',256,240,round((i+.5)*600/NC),0,L(5),6,1,3)
for i,t in enumerate((0,3.2,2.5,1.05)): J[f'eye{i}']=('e',256,192,t,0,-1,4) # looks right, left, middle, shut
J['amp']=('a',256,192,.06,0,-1,4)
for i in range(3): J[f'road{i}']=('s',512,240,0,9,L(1,2),6,0,i*2.5/3)
J['rsky']=('s',256,240,0,1,L(1),6,0,0)


for i,t in enumerate((0,78,234,65)): J[f'reye{i}']=('s',256,240,t,1,L(3,4,16),6,3,0)
for k in range(3): J[f'car{k}']=('c',256,192,k,0,-1,4)
J['club']=('s',256,240,0,2,L(1),6,2)
for i,o in enumerate((0,.3,.65,1)): J[f'comic{i}']=('s',256,240,0,2,L(2),6,2,-1,o)
for i,(T,l) in enumerate(((0,-1),(0,.05),(0,.2),(0,.35),(0,.5),(600,-1),(600,.2),(600,.35))): J[f'cats{i}']=('s',256,240,T,2,L(4,16),6,2,-1,-1,l)
J['lpos']=('s',256,240,560,2,L(3),6,2)
for i in range(4): J[f'laugh{i}']=('l',256,192,i*.15625,1,-1,4)
J['little']=('i',64,48)
for i in range(4): J[f'band{i}']=('s',256,240,60+i*8,3,L(1,2,3,6,7,16),4); J[f'bandn{i}']=('s',256,240,60+i*8,3,L(1,2,3,4,6,7,16),4)
for i in range(7):
    for j,t in enumerate((.05,-.05)): J[f'kit{i}_{j}']=('k',256,192,i,t,-1,4)
with cf.ThreadPoolExecutor(1) as e: R=dict(zip(J,e.map(lambda j:P(*j),J.values())))
R['amps']=np.array([[float(x) for x in l.split()] for l in subprocess.run(['./pics','p','8','8','1','0','0','0'],capture_output=True,text=True).stdout.splitlines()])

INKS.append('1.02')
for i in range(3): R[f'roadl{i}']=P(*J[f'road{i}'])
INKS.clear()
# things in front, at the size they are shown: as wide as said, or as large as fits. A point is 5 wide where 4 are high
def fig(k,a,b,w,h,sx=None,foot=1):
    q=P(k,256,192,a,b,-1,4)[...,3]>100; q=q[:,40:216] if 0 else q; ys=np.nonzero(q.sum(1)>2)[0]; xs=np.nonzero(q.sum(0)>2)[0]; fw,fh=xs[-1]-xs[0]+1,ys[-1]-ys[0]+1; f=min(w/fw,h/fh/1.25) if sx is None else sx/fw
    g=min(f*1.25,h/fh)
    for t in range(30):
        W,H=round(256*f),round(192*g); o=P(k,W,H,a,b,-1,6); q=o[...,3]>100; ys=np.nonzero(q.any(1))[0]; xs=np.nonzero(q.any(0))[0]; n=o[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
        if n.shape[0]<=h and n.shape[1]<=w: break
        if n.shape[0]>h: g*=.98
        if n.shape[1]>w: f*=.98
    r=np.zeros((h,w,4),np.uint8); y=h-n.shape[0] if foot else (h-n.shape[0])//2; x=(w-n.shape[1])//2; r[y:y+n.shape[0],x:x+n.shape[1]]=n; return r
for i in range(7):
    for j,t in enumerate((.05,-.05)): R[f'S_kit{i}_{j}']=fig('k',i,t,24,32)
AMPS=[(40,48),(32,32),(24,32),(16,16),(16,16),(8,16),(8,16)]; AMPW=(38,29,22,15,11,8,5); CARS=[(40,32),(24,16),(16,16),(8,16),(8,16)]; CARW=(40,24,16,8,5)
for i in range(7):
    R[f'S_amp{i}']=fig('a',.06,0,*AMPS[i],AMPW[i])

for i in range(5):
    for k in range(3): R[f'S_car{k}_{i}']=fig('c',k,0,*CARS[i],CARW[i])
for i in range(4): R[f'S_laugh{i}']=fig('l',i*.15625,1,32,48)
os.environ["W"],os.environ["H"],os.environ["OVER"]="256","240","6"
def page(n,s,t,x="1"): return np.frombuffer(subprocess.run(['./host',str(n),str(s)],capture_output=True,env=dict(os.environ,PLAIN="1",NOTEXT=x)).stdout,np.uint8).reshape(240,256,4)
R['title'],R['mouth'],R['titlet']=page(4,60,1),page(5,300,1),page(4,60,1,"0")
np.savez_compressed('plain.npz',**R)
