import numpy as np,os,sys; from PIL import Image; import post as P
z=np.load('comp.npz')
P.BAR=0
import comp as C
# the places of the moving parts, in cells: from column, row to column, row; what comes first in the list wins
BOX=[[('eye',1,(27,10,34,16)),('chain',0,(0,0,40,25))],[('eye',2,(17,5,22,9)),('cars',1,(0,13,40,25)),('road',0,(0,14,40,25))],[('comedian',0,(0,0,40,25)),('laughter',1,(26,0,40,25))],[('eyes',1,(12,9,30,14)),('band',0,(7,11,33,25))]]
def load(k):
    """the first drawing and for every moving part: name, its drawings, which follow each other, its cells"""
    base=P.one(k,z[f's{k}p0'])[0][0]; base[10:20,248:312]=0; own=np.zeros((25,40),bool); own[1,31:39]=1; r=[]
    for name,j,(x0,y0,x1,y1) in BOX[k]:
        a=P.one(k,z[f's{k}p{j}'])[0]; d=(a!=base).any(0).reshape(25,10,40,8).any((1,3)); m=np.zeros((25,40),bool); m[y0:y1,x0:x1]=1; m&=d&~own; own|=m; r.append((name,a,C.edges(C.SC[k]['go'][j],len(a)),m))
    return base,r
if __name__=='__main__':
    for k in range(4):
        b,r=load(k); f=open(f't{k}.txt','w'); f.write(f"{P.A[k]['lum']} {len(r)}\n"); b.tofile(f't{k}.bin'); g=open(f't{k}.bin','ab')
        for n,a,e,m in r: print(k,n,len(a),len(e),m.sum()); f.write(f"{n} {len(a)} {len(e)} {' '.join(f'{i} {j}' for i,j in e)}\n{''.join('.#'[int(v)] for v in m.ravel())}\n"); a.tofile(g)
