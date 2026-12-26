"""bg.py : the Dreamcast's four scenes without what moves, at 128 by 96, as colour numbers -> bg.npz (run from ../tms)"""
import sys,os; sys.path.insert(0,os.getcwd())
from target import *
def S(sc,**k): return raw(sc,**k)
def flight():
    k=dict(LOOPK=2,CT=1,ST=120,SHAKE=.3); b=raw(0,0,B(1,2,3,4)|G_,GT=2,NOTUBE=1,**k).copy(); e=eye(0,0,(150,420),NOTUBE=1,**k); b[80:132,170:230]=e[80:132,170:230]; b[...,:3][SKYL()]=(249,109,109)
    ch=raw(0,0,B(1,5),HOLD=1,LOOPK=2,CT=1).copy(); ch[:116]=0; return over(b,ch)     # the lowest cat does not move: part of the drawing
def race():
    k=dict(LOOPK=3,CT=1,ST=120,SHAKE=.3,CAR=99,GATE=0); b=raw(1,0,B(1,2,3)|G_,GT=2,**k).copy(); e=eye(1,0,(559,),**k); b[36:72,86:140]=e[36:72,86:140]; return over(b,raw(1,0,B(4),EYES=0))
def crowd():
    b=raw(2,60,B(1,2,4)|G_,CT=1,MICOFF=1); return over(b,raw(2,60,B(2),MICONLY=1,CT=1))
def battle():
    b=raw(3,300,B(1,2,3,6,7)|G_,CT=1); m=lines(3,0,need=1,CT=1); b=b.copy(); b[...,:3][m]=(205,205,205); return b[...,:3]
F=[flight,race,crowd,battle]
out=[]
for s in range(4):
    im=F[s](); small=im[1::2,1::2]      # one dot for two, the middle of each square
    T=idx(np.repeat(np.repeat(small,2,0),2,1),s).astype(np.uint8); T=specks(T) if s<2 else T; out.append(T[::2,::2])
np.savez_compressed('../crv/bg.npz',*out)
from PIL import Image
big=[PAL[undo(*two(np.repeat(np.repeat(o,2,0),2,1)))] for o in out]
show(big,'/tmp/v/h.png',2)
