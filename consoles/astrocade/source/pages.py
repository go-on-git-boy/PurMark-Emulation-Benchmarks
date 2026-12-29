"""pages.py: the title and the result page (with both verdicts) -> pages.pkl"""
import os,sys,subprocess,pickle; from zones import *; import zones
H_=os.environ.get('RENDER') or HERE; sys.path[:0]=[H_]; from common import glyph
def shot_(sc,st):
    e=dict(os.environ,W='160',H='100',OVER='4',NOSHADOW='1',NOBITS='1',PLAIN='1'); return np.frombuffer(subprocess.run([H_+'/render/hostnt',str(sc),str(st)],env=e,stdout=-1,check=True).stdout,np.uint8).reshape(100,160,4)[...,:3].copy()
def say(T,t,y,x,c):
    for i,ch in enumerate(t):
        for r,v in enumerate(glyph(ch)):
            for b in range(5):
                if v>>(4-b)&1: T[y+r,x+i*6+b]=c
def mid(T,t,y,c): say(T,t,y,(161-len(t)*6)//2,c)
E_=[ (24,0,24) ]
a=shot_(4,120); bg=np.repeat(a[:,:1],160,1).copy(); o=bg.copy(); cat=a[28:86].copy(); cat[56:]=bg[84:86]; o[2:14]=a[2:14]; o[2:14][:, :40]=bg[2:14,:40]
o[25:83]=np.where((np.abs(cat.astype(int)-bg[28:86])<14).all(2)[...,None],bg[25:83],cat)
# the words of the Dreamcast on the lowest rows of the cat
WHI,PNK=(238,238,238),(255,122,147); mid(o,'EMULATION BENCHMARKS',16,WHI); mid(o,'BALLY ASTROCADE VERSION 2',84,WHI); mid(o,'YOU ARE BEING MEASURED',92,PNK)
zones.USE.append([0,1,112,107,113,77,6,87,118,102,202,78,56]); 
w0=zones.weight; zones.weight=lambda s,im,I:np.where((I==7)|(I==6)|(I==78),6,1)[...]*np.where(np.isin(I,(202,201,200)),9,1).astype(np.float32); zones.PEN=2500
z,e=scene((4,o[None])); t=specks(draw(nearest(o[None]),z))[0]
# the result: every line of words has its own colour. 0 black, 1 words, 2 red, 3 teeth
L=[(3,'YOU HAVE BEEN MEASURED',118,None),(13,'SCENE   GAME FPS LOWEST',3,6),(21,'FLIGHT',6,6),(29,'RACE',6,6),(37,'CROWD',6,6),(45,'BATTLE',6,6),(55,'FULL SPEED: 42 SECONDS',118,None),(63,'THAT IS ALL OF YOU.',77,None),(73,'SAME RUN CHECK',6,6),(81,None,202,None),(90,'BALLY ASTROCADE VERSION 2',3,None)]
r=np.zeros((100,160),np.uint8); s=nearest(shot_(5,240)); m=np.where((DF[:,72]<DF[:,87])[s],2,3); m[DF[s,0]<900]=0; r[:]=m; r[2:98,4:156]=0
zr=[]; y=0
for i,(yy,tx,c,x) in enumerate(L):
    if tx: (mid(r,tx,yy,1) if x is None else say(r,tx,yy,x,1))
    e=L[i+1][0]-1 if i+1<len(L) else 100; zr.append((y,e-y,20,[0,c,72,87],[0,c,72,87])); y=e
yes,no=r.copy(),r.copy(); mid(yes,'AS IT SHOULD BE',81,1); mid(no,'NOT AS IT SHOULD BE',81,1)
pickle.dump(dict(title=(t,z),res=(r,zr),yes=yes,no=no,rows=[21,29,37,45,73]),open(HERE+'/pages.pkl','wb'))
if __name__=='__main__':
    from PIL import Image
    Image.fromarray(np.hstack([view(t[None],z)[0],view(yes[None],zr)[0]])).resize((1600,500),0).save(HERE+'/pages.png'); print(len(z))
