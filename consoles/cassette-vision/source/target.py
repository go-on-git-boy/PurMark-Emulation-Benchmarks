"""target.py : what the Cassette Vision should show: the Dreamcast's scenes, 75 by 60 points, in this console's colours -> targets.npz. 0 = ground colour, 1-7 and 11, 13 the shapes' colours, 255 = see-through"""
import os,sys; os.environ['PLAIN']='1'; H=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sg1000/source')); sys.path[:0]=[H,H+'/tms']; os.chdir(H+'/tms')
from master import shot; from lab import lab; import numpy as np; from PIL import Image
B=lambda *a:sum(1<<i for i in a); G_=1<<16
PAL=np.zeros((256,3),np.uint8)
for i,c in enumerate([(0,0,0),(132,195,204),(176,223,11),(98,206,170),(255,129,196),(208,136,203),(255,161,31),(208,208,208),(0,0,0),(132,195,204),(176,223,11),(164,234,150),(255,135,190),(198,177,255),(255,160,34),(208,208,208)]): PAL[i]=c
PAL[255]=(60,60,60)
def cls(im,s,cover=None):
    p=[x.split(':') for x in s.split()]; L=lab(np.array([[int(q) for q in a.split(',')] for a,_ in p],float)); c=np.array([int(b) for _,b in p])
    r=c[((lab(im[...,:3].astype(float))[:,:,None]-L)**2).sum(3).argmin(2)]
    if cover is not None: r=np.where(cover,r,255)
    return r.astype(np.uint8)
def raw(sc,t,L,**k): return shot(sc,t,75,60,L,NOBITS=1,INK=99,**{'shadow':0,**k})
DARKS='10,10,10:0 40,20,30:0 47,25,35:0 60,40,50:0 '
O={}
K0=dict(LOOPK=2,CT=1,ST=120,SHAKE=.3,GT=2,ET=2)
sky='75,28,60:5 95,30,65:5 115,35,70:5 130,40,65:4 160,50,80:4 190,70,85:4 220,90,95:6 249,120,105:6 '
b=raw(0,120,B(1,2,3,4)|G_,NOTUBE=1,**K0); s=cls(b,DARKS+sky+'110,90,100:7 255,150,170:4 255,235,220:7 60,130,100:3')
g=raw(0,120,B(1),NOTUBE=1,**K0); h=(np.abs(b[...,:3].astype(int)-g[...,:3]).sum(2)<20); s[42:][h[42:]&(b[42:,:,0]>150)]=4; s[42:][h[42:]&(b[42:,:,0]<=150)&(b[42:,:,0]>90)]=5
O['flight']=s
c=raw(0,300,B(5),HOLD=1,LOOPK=2,CT=1); O['chain']=cls(c,DARKS+'230,190,170:7 250,215,190:7 180,140,130:1 150,130,125:1 120,105,105:1 95,85,90:1 200,60,70:4 255,150,160:4 190,110,40:6 160,80,30:6 230,150,60:6',c[...,3]>127)
r=raw(1,60,B(1,2,3,4)|G_,GT=2,LOOPK=3,CT=1,ST=120,SHAKE=.3,CAR=99,ET=2); O['race']=cls(r,DARKS+'67,19,55:0 70,25,60:0 90,30,75:5 115,35,75:5 150,55,80:5 248,110,112:4 250,205,150:7 255,220,170:7 190,130,120:5 160,110,110:5 190,45,60:6 150,30,50:6 255,150,160:4 60,120,90:3 255,172,166:7')
c=raw(1,150,B(3),EYES=0,CT=1); O['trucks']=cls(c,DARKS+'250,130,60:6 255,110,40:6 200,80,30:6 250,190,70:2 40,130,90:3 200,200,210:7 230,230,230:7 120,130,130:0',c[...,3]>127)
w=raw(2,60,B(1,4)|G_,CT=1,MICOFF=1); O['crowd']=cls(w,'10,10,10:0 40,15,15:0 60,25,20:0 95,45,25:5 125,55,35:5 160,75,45:6 190,100,60:6 150,15,30:4 170,20,35:4 110,10,20:0 90,45,20:0 120,60,30:6 140,75,35:6 130,100,100:7 90,80,90:0')
c=raw(2,150,B(2),CT=1); O['cat']=cls(c,DARKS+'150,150,145:7 120,120,115:7 90,90,90:1 180,180,170:7 220,60,60:4 200,160,60:6',c[...,3]>127)
c=raw(2,520,B(3),CT=1); O['ear']=cls(c,'10,10,10:0 60,30,30:0 230,170,150:7 200,130,120:7 250,190,170:7',c[...,3]>127)
w=raw(3,300,B(1,2,3,4,6,7)|G_,CT=1); O['battle']=cls(w,DARKS+'20,10,30:0 70,45,60:0 200,170,190:7 170,130,150:1 255,190,190:4 255,150,170:4 60,150,110:3 90,25,40:0 200,30,50:4 170,20,40:4 250,220,30:6 250,120,50:6 255,235,200:7 120,60,40:5 150,75,45:5 90,40,35:5 140,70,30:6 170,90,40:6 40,40,120:13')
c=raw(3,330,B(5),CT=1); O['kittens']=cls(c,DARKS+'200,130,50:6 150,140,150:7 110,100,110:1 230,210,190:7',c[...,3]>127)
t=shot(4,120,75,60,-1,shadow=0,INK=99,VX=20,VY=56,VW=600,VH=480); O['title']=cls(t,'30,10,30:0 60,20,50:0 10,10,10:0 190,110,40:6 160,85,30:6 120,65,25:0 250,210,50:7 230,170,40:7 240,90,110:4 230,130,130:4 80,140,90:3 200,200,200:7')
np.savez('targets.npz',**O)
Image.fromarray(np.vstack([np.hstack([np.kron(PAL[O[n]],np.ones((8,10,1),np.uint8)) for n in q]) for q in(('flight','race','crowd','battle'),('chain','trucks','cat','kittens'),('ear','title','title','title'))])).resize((1500,720),0).save('targets.png')
