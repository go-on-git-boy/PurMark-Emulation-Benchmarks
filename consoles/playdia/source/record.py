# record.py CORE GAME FRAMES OUTDIR [option=value ..] : runs a libretro core without a screen; pictures.raw (RGB, one after another), sound.raw (s16 stereo), info.txt
import ctypes as C,sys,os
import numpy as np
core,game,n,out=sys.argv[1],os.path.realpath(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; opts=dict(a.split("=",1) for a in sys.argv[5:]); os.makedirs(out,exist_ok=True)
L=C.CDLL(core); keep=[]; fmt=[0]; size=[0,0]; P=open(out+"/pictures.raw","wb"); S=open(out+"/sound.raw","wb"); last=[None]
class Var(C.Structure): _fields_=[("k",C.c_char_p),("v",C.c_char_p)]
class Info(C.Structure): _fields_=[("path",C.c_char_p),("data",C.c_char_p),("size",C.c_size_t),("meta",C.c_char_p)]
class Sys(C.Structure): _fields_=[("name",C.c_char_p),("ver",C.c_char_p),("ext",C.c_char_p),("full",C.c_bool),("block",C.c_bool)]
class Av(C.Structure): _fields_=[("w",C.c_uint),("h",C.c_uint),("mw",C.c_uint),("mh",C.c_uint),("asp",C.c_float),("fps",C.c_double),("rate",C.c_double)]
folder=C.create_string_buffer(os.path.realpath(out).encode()); held={k:C.create_string_buffer(v.encode()) for k,v in opts.items()}
def env(cmd,d):
    c=cmd&0xffff
    if c==10: fmt[0]=C.cast(d,C.POINTER(C.c_int))[0]; return True
    if c in(9,31): C.cast(d,C.POINTER(C.c_void_p))[0]=C.addressof(folder); return True
    if c==15:
        v=C.cast(d,C.POINTER(Var))[0]; k=v.k.decode()
        if k in held: C.cast(d,C.POINTER(Var))[0].v=C.addressof(held[k]) and held[k].value; return True
    return False
def video(d,w,h,pitch):
    if d:
        a=np.ctypeslib.as_array(C.cast(d,C.POINTER(C.c_uint8)),(h*pitch,)).reshape(h,pitch)
        if fmt[0]==1: b=a[:,:w*4].reshape(h,w,4)[:,:,2::-1]
        else:
            v=a[:,:w*2].copy().view("<u2").astype(int); r,g,b_=(v>>11&31,v>>5&63,v&31) if fmt[0]==2 else (v>>10&31,(v>>5&31)*2,v&31); b=np.stack([r*255//31,g*255//63,b_*255//31],2).astype("uint8")
        size[:]=[w,h]; last[0]=b.tobytes()
    if last[0]: sizes.append((size[0],size[1])); P.write(last[0])
def batch(d,k): S.write(C.string_at(d,k*4)); return k
sizes=[]
T=[C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p)(env),C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)(video),C.CFUNCTYPE(None,C.c_int16,C.c_int16)(lambda l,r:S.write(int(l&65535).to_bytes(2,"little")+int(r&65535).to_bytes(2,"little")) and None),C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)(batch),C.CFUNCTYPE(None)(lambda:None),C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)(lambda *a:0)]
for f,t in zip(("environment","video_refresh","audio_sample","audio_sample_batch","input_poll","input_state"),T): getattr(L,"retro_set_"+f)(t)
L.retro_init(); y=Sys(); L.retro_get_system_info(C.byref(y)); d=open(game,"rb").read() if not y.full else None
L.retro_load_game.restype=C.c_bool; assert L.retro_load_game(C.byref(Info(game.encode(),d,len(d) if d else 0,None)))
a=Av(); L.retro_get_system_av_info(C.byref(a))
for _ in range(n): L.retro_run()
P.close(); S.close(); from collections import Counter
open(out+"/info.txt","w").write(f"{a.fps} {a.rate}\n"+"\n".join(f"{w} {h}" for w,h in sizes)); print(a.fps,a.rate,Counter(sizes)); os._exit(0)
