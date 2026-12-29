"""conv.py : the Dreamcast's scenes in the 15 colours of the TMS9918, two colours in every row of 8 points"""
from look import *
K,G,LG,B1,B2,R1,CY,R2,R3,Y1,Y2,DG,MA,GY,WH=range(1,16)
COMMON='10,10,10:1 30,10,30:1 50,30,30:1 10,10,30:1 30,10,10:1 110,30,60:13 150,110,110:14 190,190,190:14 130,110,110:14 250,250,250:15 250,250,70:11 250,210,40:11 40,120,80:12 60,200,120:2 30,90,60:12 250,150,170:9 250,130,130:9 250,90,100:8 230,30,50:8 190,30,50:6 '
SCN={0:COMMON+'70,10,50:1 90,30,70:13 110,30,70:13 130,30,70:13 150,50,70:6 150,50,90:6 170,70,90:6 190,70,90:8 210,70,90:8 210,90,90:8 250,110,110:9 250,190,150:15 250,190,170:15 190,150,130:14 170,130,130:14 110,70,90:14 90,70,80:14 130,70,70:6 190,110,30:10 230,130,50:10 210,110,50:10 170,90,30:10 130,70,50:6 70,50,50:1 170,50,60:6 250,130,110:9',
1:COMMON+'50,10,50:1 70,10,50:1 90,30,70:13 130,30,70:6 250,110,110:9 170,70,90:6 250,190,150:11 250,210,150:15 190,110,110:6 190,50,70:6 250,90,50:8 250,130,90:10 250,190,70:10 230,140,40:10 210,190,210:14 70,50,50:1 250,150,110:10 150,150,150:14',
2:COMMON+'130,70,30:6 90,10,10:6 150,10,30:8 90,50,30:6 70,30,10:1 50,30,10:1 130,50,30:6 70,30,30:1 130,70,50:6 90,30,30:1 170,90,70:9 170,90,50:9 50,10,10:1 110,70,50:6 150,70,50:9 90,70,70:14 50,50,50:1 150,110,90:14 90,90,70:14 230,190,170:15 190,90,70:9 ',
3:COMMON+'110,50,50:6 150,50,30:10 150,70,50:10 70,50,70:1 130,70,90:14 170,130,150:14 230,190,190:15 150,10,30:8 70,30,30:1 50,30,10:1 90,50,50:6 250,210,170:15 90,50,90:13 170,90,30:10 210,90,30:10 250,170,30:11 190,10,30:8 250,10,30:8 90,30,10:6 50,50,120:4 90,10,50:13 200,160,60:10',
4:COMMON+'90,30,50:1 50,10,30:1 70,30,50:1 90,30,70:1 50,10,50:1 190,110,30:10 210,110,30:10 70,10,50:1 150,70,30:6 110,30,70:1 250,190,30:11 250,90,90:9 250,150,190:9 250,150,110:9 190,150,150:14'}
AN={}
for s,v in SCN.items():
    p=[x.split(':') for x in v.split()]; AN[s]=(lab(np.array([[int(q) for q in a.split(',')] for a,_ in p],float)),np.array([int(c) for _,c in p]))
def idx(im,sc,y0=0):
    L,c=AN[sc]; a=im[...,:3].astype(np.uint8); q=(a[...,0].astype(int)>>2)<<12|(a[...,1].astype(int)>>2)<<6|a[...,2]>>2; u,inv=np.unique(q,return_inverse=True); col=np.stack([(u>>12)*4+2,(u>>6&63)*4+2,(u&63)*4+2],-1).astype(float); r=c[((lab(col)[:,None]-L[None])**2).sum(2).argmin(1)][inv].reshape(im.shape[:2])
    if sc==2: # wall and audience have the same brown on the Dreamcast
        m=np.zeros(r.shape,bool); m[126:]=1; br=(a[...,0]>a[...,2]+40)&m; r=np.where(br&(a[...,0]>105)&(r!=8),Y1,np.where(br&(a[...,0]<=105),R1 if 1 else K,r))
    return r
DD=((LAB[:,None]-LAB)**2).sum(2).astype(np.float32); DD[:,0]=1e9; DD[0]=0; DD[1,2:]*=1.3
def two(T,W=None):
    """picture of colour numbers -> bits, two colours for each 8 by 1"""
    h,w=T.shape; S=T.reshape(h,w//8,8); C=DD[S]; # h,w/8,8,16
    if W is not None: C=C*W.reshape(h,w//8,8)[...,None]
    best=np.full((h,w//8),1e18); F=np.zeros((h,w//8),int); Bk=np.zeros((h,w//8),int)
    for a in range(1,16):
        for b in range(1,a+1):
            e=np.minimum(C[...,a],C[...,b]).sum(2); m=e<best; best[m]=e[m]; F[m]=a; Bk[m]=b
    ca=np.take_along_axis(C,F[...,None,None].repeat(8,2),3)[...,0]; cb=np.take_along_axis(C,Bk[...,None,None].repeat(8,2),3)[...,0]; bits=ca<cb
    return bits,F,Bk
def undo(b,F,Bk): h,w,_=b.shape; return np.where(b,F[...,None],Bk[...,None]).reshape(h,w*8)
if __name__=='__main__':
    L=[]
    for sc,t in ((0,300),(1,300),(2,300),(3,300),(4,120)):
        T=idx(shot(sc,t,256,192,-1,shadow=0,NOBITS=1),sc); r=undo(*two(T)); L+=[PAL[r]]; print(sc,(r!=T).mean())
    L.append(L[0]*0); show(L,'/tmp/v/h.png',2); Image.open('/tmp/v/h.png').resize((1280,1440),0).save('/tmp/v/h.png')
