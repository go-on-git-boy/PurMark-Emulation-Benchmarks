import os,sys; os.environ['PLAIN']='1'; sys.path.insert(0,'..'); sys.path.insert(0,'../intv')
import numpy as np; from master import shot; from lab import lab; from PIL import Image
PAL=np.array([[0,0,0],[0,0,0],[33,200,66],[94,220,120],[84,85,237],[125,118,252],[212,82,77],[66,235,245],[252,85,84],[255,121,120],[212,193,84],[230,206,128],[33,176,59],[201,91,186],[204,204,204],[255,255,255]],float)
LAB=lab(PAL); A=dict(CT=1,NOBITS=1,THIN=.5,shadow=0)
def show(L,f,c=2):
    L=[np.asarray(x,np.uint8) for x in L]; rows=[np.hstack(L[i:i+c]) for i in range(0,len(L),c)]; Image.fromarray(np.vstack(rows)).save(f)
if __name__=='__main__':
    L=[]
    for sc,t in ((0,300),(1,300),(2,300),(3,300),(4,120)): L.append(shot(sc,t,256,192,-1,shadow=0,NOBITS=1)[...,:3])
    L.append(L[0]*0); show(L,'/tmp/v/h.png',2); Image.open('/tmp/v/h.png').resize((1280,1440),0).save('/tmp/v/h.png')
