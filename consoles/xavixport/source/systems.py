# systems.py : what the console's screen can take. XaviXPORT: squares of 8 by 8 with four bits a point, the left point in the low half
from colours import code
def nib(t): return bytes(t[i]|t[i+1]<<4 for i in range(0,len(t),2))
def pal(p): c=[code(v) for v in (list(p)+[(0,0,0)]*16)[:16]]; return bytes(v[0] for v in c)+bytes(v[1] for v in c)
SYS=dict(xav=dict(more="xvart",align=256,detail=9999,name="XAVIXPORT",title=("XAVIXPORT","BENCHMARK"),W=256,H=224,LAND=112,LH=104,half=104,rays=64,bgcol=16,bgpal=2,flip=0,sprcol=16,sprpal="class",sprflip=1,cell=(16,16),maxbg=3000,maxfg=255,landrow=14,bands=(48,104,176),floors=(82,116,146,174),wallplain=1,front=1,frontafter=1,
    enc=dict(tile=nib,sprite=nib,ent=lambda n,f,p:n,entb=lambda v:bytes((v&255,v>>8)),pal=pal),freq=lambda f:f*3.2,freqmax=8191))
