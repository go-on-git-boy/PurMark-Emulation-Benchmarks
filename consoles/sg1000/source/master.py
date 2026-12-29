"""master.py : pictures out of the Dreamcast game itself (shared-look/reference/render), any layer, any size. Kept in memory of this run"""
import subprocess,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
def shot(scene,step,w,h,layers=-1,last=None,every=1,over=4,shadow=1,**env):
    if os.environ.get('PLAIN','0')!='0': over=6 if h==224 else 4; env={**({'SAT':1,'GAIN_':1.2} if scene==2 else {}),**env}
    e=dict(os.environ,W=str(w),H=str(h),OVER=str(over),LAYERS=str(layers&0xffffffff),**{k:str(v) for k,v in env.items()}); 
    if not shadow: e['NOSHADOW']='1'
    a=[HERE+'/render/'+('hostp' if os.environ.get('PLAIN','0')!='0' else 'host'),str(scene),str(step)]+([str(last),str(every)] if last is not None else [])
    d=np.frombuffer(subprocess.run(a,env=e,stdout=-1,check=True).stdout,np.uint8).reshape(-1,h,w,4); return d if last is not None else d[0]
