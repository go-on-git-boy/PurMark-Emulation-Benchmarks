# master.py : makes master.npz, the pictures of the Dreamcast game that the NES version is made of (needs pics, see README)
import subprocess,numpy as np,concurrent.futures as cf,sys
def P(k,w,h,a=0,b=0,lay=-1,o=4,*x): return np.frombuffer(subprocess.run(['./pics',k,str(w),str(h),str(o),str(a),str(b),str(lay&0xffffffff)]+[str(i) for i in x],capture_output=True).stdout,np.uint8).reshape(h,w,4)
L=lambda *b:sum(1<<i for i in b); J={}
NC=32; J['fl_bg']=('s',256,240,0,0,L(1,2,3,4,16),4,4)
for i in range(NC): J[f'fl_chain{i}']=('s',256,240,round((i+.5)*600/NC),0,L(5),4,1,3)
for i,t in enumerate((0,3.2,2.5,1.05)): J[f'eye{i}']=('e',256,192,t,0,-1,2) # looks right, left, middle, shut
J['amp']=('a',256,192,.06,0,-1,2)
for i in range(3): J[f'road{i}']=('s',512,240,0,9,L(1,2),4,0,i*2.5/3)
J['rsky']=('s',256,240,0,1,L(1),4,0,0)


for i,t in enumerate((0,78,234,65)): J[f'reye{i}']=('s',256,240,t,1,L(3,4,16),4,3,0)
for k in range(3): J[f'car{k}']=('c',256,192,k,0,-1,2)
J['club']=('s',256,240,0,2,L(1),4,2)
for i,o in enumerate((0,.3,.65,1)): J[f'comic{i}']=('s',256,240,0,2,L(2),4,2,-1,o)
for i,(T,l) in enumerate(((0,-1),(0,.05),(0,.2),(0,.35),(0,.5),(600,-1),(600,.2),(600,.35))): J[f'cats{i}']=('s',256,240,T,2,L(4,16),4,2,-1,-1,l)
J['lpos']=('s',256,240,560,2,L(3),4,2)
for i in range(4): J[f'laugh{i}']=('l',256,192,i*.15625,1,-1,2)
J['little']=('i',64,48)
for i in range(4): J[f'band{i}']=('s',256,240,60+i*8,3,L(1,2,3,6,7,16),4); J[f'bandn{i}']=('s',256,240,60+i*8,3,L(1,2,3,4,6,7,16),4)
for i in range(7):
    for j,t in enumerate((.05,-.05)): J[f'kit{i}_{j}']=('k',256,192,i,t,-1,2)
with cf.ThreadPoolExecutor(8) as e: R=dict(zip(J,e.map(lambda j:P(*j),J.values())))
R['amps']=np.array([[float(x) for x in l.split()] for l in subprocess.run(['./pics','p','8','8','1','0','0','0'],capture_output=True,text=True).stdout.splitlines()])
R['ftest']=P('s',256,240,240,0,L(1,2)); np.savez_compressed('master.npz',**R)
