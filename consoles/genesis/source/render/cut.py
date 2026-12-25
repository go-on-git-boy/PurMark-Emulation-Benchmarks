# cut.py : pictures of the Dreamcast master for Python. fig() one figure, scene() a layer; numpy arrays height x width x (red, green, blue, cover). Several are drawn at the same time
import subprocess,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__))
def run(orders): # an order is (text, width, height), or (text, count of numbers), or (text,) for a setting
    d=subprocess.run([HERE+'/cut'],input=("\n".join(o[0] for o in orders)+"\n").encode(),stdout=subprocess.PIPE,cwd=HERE,check=True).stdout; out=[]; a=0
    for o in orders:
        if len(o)==1: continue
        if len(o)==2: out.append(np.frombuffer(d[a:a+o[1]*4],np.float32)); a+=o[1]*4
        else: n=o[1]*o[2]*4; out.append(np.frombuffer(d[a:a+n],np.uint8).reshape(o[2],o[1],4)); a+=n
    assert a==len(d),(a,len(d)); return out
def draw(orders,jobs=4,sets=()): # what was drawn before is kept in /tmp/cut-cache
    import hashlib,pickle; k=hashlib.sha1((repr(orders)+repr(sets)+os.environ.get('PLAIN','0')+str(os.path.getmtime(HERE+'/cut'))).encode()).hexdigest(); f='/tmp/cut-cache/'+k; os.makedirs('/tmp/cut-cache',exist_ok=True)
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    r=draw_(orders,jobs,sets); pickle.dump(r,open(f,'wb')); return r
def draw_(orders,jobs,sets): # sets: ("near",18), ... Keep the steps of a scene in order: going back starts the scene again
    first=[(f"set {k} {v}",) for k,v in sets]; n=max(1,-(-len(orders)//jobs)); parts=[first+orders[i:i+n] for i in range(0,len(orders),n)] if not any(len(o)==1 for o in orders) else [first+orders]
    with ThreadPoolExecutor(jobs) as e: return [p for q in e.map(run,parts) for p in q]
def view(part,step): return (f"view {part} {step}",68)
def poses(part,step): return (f"poses {part} {step}",256*14)
def scene(part,step,layers,w=320,h=224,over=4,win=(0,0,640,480),noshadow=0,only=(0,1<<30)): return (f"scene {part} {step} {layers} {w} {h} {over} {win[0]} {win[1]} {win[2]} {win[3]} {noshadow} {only[0]} {only[1]}",w,h)
def fig(light,kind,n=0,a=0,b=0,c=0,d=0,w=64,h=64,zoom=100,cam=(0,0,-10),yaw=0,pitch=0,over=4): return (f"fig {light} {kind} {n} {a} {b} {c} {d} {w} {h} {over} {zoom} {cam[0]} {cam[1]} {cam[2]} {yaw} {pitch}",w,h)
def seen_from(light,kind,at,cam,yaw,pitch,zoom,w,h,**k): # a figure as the master's camera sees it at this place, in points of a 320x224 screen; the middle of the picture is the figure's own 0,0,0. A list of orders
    import math; s,c=math.sin(yaw*2*math.pi),math.cos(yaw*2*math.pi); sp,cp=math.sin(pitch*2*math.pi),math.cos(pitch*2*math.pi); x,y,z=[a-b for a,b in zip(at,cam)]; X=c*x-s*z; Y=s*sp*x+cp*y+c*sp*z; D=s*cp*x-sp*y+c*cp*z
    return [(f"set aniso 1",),(f"set winx {X/D*zoom}",),(f"set winy {-Y/D*zoom}",),fig(light,kind,w=w,h=h,zoom=zoom,cam=(-x,-y,-z),yaw=yaw,pitch=pitch,**k)]
