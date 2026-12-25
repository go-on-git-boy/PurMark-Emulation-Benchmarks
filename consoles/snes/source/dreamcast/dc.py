# dc.py : pictures out of the Dreamcast version. at(part,step) then draw(keep=function of (mark,at,tube,list)) -> numpy h,w,4, colours times alpha, 0 to 1
import ctypes,os,numpy as np
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),"libdc.so")); F=ctypes.c_float; L.dc_init()
FLIGHT,RACE,CROWD,BATTLE,TITLE,RESULT=range(6)
def at(part,step):
    L.dc_step(part,step); n=L.dc_n(); at.tags=np.zeros((n,4),np.int32); L.dc_tags(at.tags.ctypes.data_as(ctypes.c_void_p)); at.box=np.zeros((n,5),np.float32); L.dc_box(at.box.ctypes.data_as(ctypes.c_void_p)); return at.tags
def draw(keep=None,w=256,h=224,x0=0,y0=0,vw=640,vh=480,shadow=True,haze=True,s=4):
    t=at.tags; k=np.ones(len(t),np.uint8) if keep is None else np.asarray(keep(t[:,0],t[:,1],t[:,2],t[:,3])); k=np.ascontiguousarray(k.astype(np.uint8)); o=np.zeros((h*s,w*s,4),np.float32)
    L.dc_draw(w*s,h*s,F(x0),F(y0),F(vw),F(vh),k.ctypes.data_as(ctypes.c_void_p),(1 if shadow else 0)|(2 if haze else 0),o.ctypes.data_as(ctypes.c_void_p)); return o.reshape(h,s,w,s,4).mean((1,3))
def save(a,n,bg=(0,0,0)):
    from PIL import Image
    Image.fromarray((np.clip(a[...,:3]+(1-a[...,3:])*np.array(bg),0,1)*255+.5).astype(np.uint8)).save(n)

def tags(): n=L.dc_n(); at.tags=np.zeros((n,4),np.int32); L.dc_tags(at.tags.ctypes.data_as(ctypes.c_void_p)); at.box=np.zeros((n,5),np.float32); L.dc_box(at.box.ctypes.data_as(ctypes.c_void_p))
def amp(*a): L.dc_amp(*[F(v) for v in a]); tags()
L.dc_hills.restype=L.dc_hash.restype=F
def hills(x,z): return L.dc_hills(F(x),F(z))
def hash_(x,y): return L.dc_hash(x,y)
def seen(*a): return L.dc_seen(*[F(v) for v in a])
def camera(part,T): L.dc_camera(part,F(T)); tags()
def spot(x,y,z): o=(F*3)(); return (o[0],o[1],o[2]) if L.dc_spot(F(x),F(y),F(z),o) else None
def box(keep):
    t=at.tags; k=np.asarray(keep(t[:,0],t[:,1],t[:,2],t[:,3]))==1
    if not k.any(): return None
    b=at.box[k]; return b[:,0].min(),b[:,1].min(),b[:,2].max(),b[:,3].max()

def bits(): o=np.zeros((96,4),np.float32); n=L.dc_bits(o.ctypes.data_as(ctypes.c_void_p)); return o[:n]
def state(): o=np.zeros(49,np.float32); L.dc_state(o.ctypes.data_as(ctypes.c_void_p)); return o[:24],o[24:48],o[48]
def freeze(v): L.dc_freeze(int(v))
def calm(v): L.dc_calm(int(v))
def tooth(kind,s,z,turn=0): L.dc_tooth(kind,s,F(z),F(turn)); tags()
def seat(T,lod,skin,z,eyes): L.dc_seat(F(T),lod,skin,F(z),eyes); tags()
def pit(T,skin,x,z): L.dc_pit(F(T),skin,F(x),F(z)); tags()
