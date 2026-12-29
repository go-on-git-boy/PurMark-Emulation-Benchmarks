"""render.py: pictures out of the Dreamcast version, layer by layer, 192 by 216 points. It uses the drawing tool of ../../sg1000/source (bash render/b.sh there first)"""
import os,sys; os.environ['PLAIN']='1'; HERE=os.path.dirname(os.path.abspath(__file__)); H=os.environ.get('RENDER') or os.path.abspath(HERE+'/../../sg1000/source'); sys.path[:0]=[H]
from master import shot; from lab import lab; import numpy as np
B=lambda *a:sum(1<<i for i in a); G_=1<<16; W,HH=192,216
def raw(sc,t,L,**k): return shot(sc,t,W,HH,L,NOBITS=1,INK=99,**{'shadow':0,**k})
K0=dict(LOOPK=2,CT=1,ST=120,SHAKE=.3,GT=2,ET=2)
