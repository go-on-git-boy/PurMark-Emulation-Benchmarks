"""targ.py : the scenes in 8 colours, and which cells of 8 x 8 points belong to which moving part"""
import numpy as np, post as P, comp as C
BOX=[[('eye',1,(19,10,24,16)),('chain',0,(0,0,28,24))],[('eye',2,(12,1,15,6)),('cars',1,(0,8,28,24)),('road',0,(0,7,28,24))],[('comedian',0,(0,0,28,24)),('laughter',1,(18,0,28,24))],[('eyes',1,(8,8,21,13)),('band',0,(4,9,24,24))]]
WEIGHT=dict(eye=5,eyes=5,chain=1.6,cars=2,road=1,comedian=2,laughter=2.5,band=1.4)
SET=[dict(gain=(1.3,)*3,pay=.07),dict(gain=(1.3,)*3,pay=.07,ban=(),),dict(gain=(2.05,)*3,pay=.07,sat=1.2),dict(gain=(1.4,)*3,pay=.06)]
cells=lambda a:a.reshape(24,8,28,8).swapaxes(1,2).reshape(672,8,8)
BAR=(20,1,27,2) # the bar, in cells
def load(k,z):
    def pic(a):
        if k==2: # the light grey cats of the audience would become white
            a=a.astype(float); y=a[:,134:]; y[(y.max(-1)-y.min(-1)<60)]*=.42; a=a.astype(np.uint8)
        return P.one(a,**SET[k])
    base=pic(z[f's{k}p0'])[0]; own=np.zeros((24,28),bool); own[BAR[1]:BAR[3],BAR[0]:BAR[2]]=1; base[BAR[1]*8:BAR[3]*8,BAR[0]*8:BAR[2]*8]=0; r=[]
    for name,j,(x0,y0,x1,y1) in BOX[k]:
        a=pic(z[f's{k}p{j}']); d=(a!=base).any(0).reshape(24,8,28,8).any((1,3)); m=np.zeros((24,28),bool); m[y0:y1,x0:x1]=1; m&=d&~own; own|=m
        r.append((name,np.stack([cells(x) for x in a]),C.edges(C.SC[k]['go'][j],len(a)),m.ravel()))
    return cells(base),r
