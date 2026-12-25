# dcart.py : fetches the pictures of the Dreamcast master, one layer at a time, with a camera that stands still. Kept in /tmp/dcart
import subprocess,os,numpy as np
HOST=os.environ.get('HOST','render/cap'); CACHE=os.environ.get('CACHE','/tmp/dcart'); os.makedirs(CACHE,exist_ok=True)
def cap(scene,a,b,every,w,h,**k):
    key=f"{scene}-{a}-{b}-{every}-{w}x{h}-"+"-".join(f"{n}{v}" for n,v in sorted(k.items())); f=f"{CACHE}/{key}.npy"
    if not os.path.exists(f):
        e=dict(os.environ,W=str(w),H=str(h),OVER='3' if w>=200 else '4'); e.update({n:str(v) for n,v in k.items()}); r=subprocess.run([HOST,str(scene),str(a),str(b),str(every)],env=e,capture_output=True,check=True).stdout; np.save(f,np.frombuffer(r,'u1').reshape(-1,h,w,4))
    a=np.load(f).astype(np.float32)/255; return a
def on(base,l): # layer with cover on a picture
    al=l[...,3:]; o=l[...,:3]*al+base[...,:3]*(1-al); return np.concatenate([o,np.ones_like(al)],-1)
EV=4; N=600//EV
def scenes(w,h,which):
    """for each scene: what should be behind, one picture every EV steps"""
    k=dict(TCAM=5,NOBITS=1)
    if which==0:
        p=cap(0,300,300,1,w,h,LAYERS=0x1000e,TRAV=5,ZNEAR=14,LIDS=0,**k)[0]; m=cap(0,0,596,EV,w,h,LAYERS=0x10030,TRAV=5,LIDS=1,**k); return on(p[None],m)
    if which==1:
        p=cap(1,300,300,1,w,h,LAYERS=0x2,TRAV=5,NOSHADOW=1,**k)[0]; m=cap(1,0,596,EV,w,h,LAYERS=0x10010,LIDS=1,NOSHADOW=1,**k); return on(p[None],m)
    if which==2:
        p=cap(2,300,300,1,w,h,LAYERS=0x2,STILL=1,NOSHADOW=0,LIDS=1,**k)[0]; m=cap(2,0,596,EV,w,h,LAYERS=0x10016,STILL=1,NOSMOKE=1,RAYT=4,**k); return m
    if which==3: return cap(3,0,596,EV,w,h,LAYERS=0x100de,RAYT=4,**k)
def warm(w,h):
    ps=[]; import multiprocessing as M
    ps=[M.Process(target=scenes,args=(w,h,i)) for i in range(4)]; [p.start() for p in ps]; [p.join() for p in ps]
if __name__=='__main__':
    import sys; warm(int(sys.argv[1]),int(sys.argv[2]))
