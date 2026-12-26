# pages.py : title and result page as key pictures, with their fixed words in the letters of the game
import re,numpy as np; from PIL import Image
F=np.array([[int(x) for x in l.split(',')] for l in re.findall(r'\{((?:\d+,){11}\d+)\}',open('dcr/font.h').read())]).reshape(-1,12)
def put(a,x,y,s,c,sh=None):
    for ch in s:
        g=F[ord(ch)-32]; 
        for r in range(12):
            for b in range(8):
                if g[r]>>b&1:
                    if sh is not None and y+r+1<240 and x+b+1<256: a[y+r+1,x+b+1]=sh
        x+=7
    x-=7*len(s)
    for ch in s:
        g=F[ord(ch)-32]
        for r in range(12):
            for b in range(8):
                if g[r]>>b&1: a[y+r,x+b]=c
        x+=7
def mid(a,y,s,c,sh=None): put(a,128-len(s)*7//2,y,s,c,sh)
import os; NAME=os.environ.get('NAME','TURBOGRAFX-16'); SUB=os.environ.get('SUB',''); VER='VERSION '+os.environ.get('VER','3')
GOLD=(255,219,73); BONE=(255,219,182); ROSE=(219,109,146); GREY=(182,182,182); D=(20,8,16)
t=np.fromfile('/tmp/k/t1','u1').reshape(-1,240,256,4)[...,:3].copy()
t0=np.fromfile('/tmp/k/t0','u1').reshape(t.shape[0],240,256,4)[...,:3].astype(int)
for a,q in zip(t,t0): # behind the cat: three quiet steps from black to wine red
    b=np.abs(q-q[:,3:4]).sum(2)<5
    for y0,y1,c in ((0,72,(0,0,0)),(72,156,(36,0,36)),(156,240,(73,0,36))): a[y0:y1][b[y0:y1]]=c
for a in t: mid(a,37,'EMULATION BENCHMARKS',BONE,D); mid(a,202,NAME,BONE,D); mid(a,214,'YOU ARE BEING MEASURED',ROSE,D); put(a,10,226,VER,GREY,D)
e=np.fromfile('/tmp/k/e1','u1').reshape(-1,240,256,4)[...,:3].copy(); m=np.asarray(Image.open('dcr/still.png').convert('RGB').resize((256,240),Image.LANCZOS))
for a in e:
    q=a[222:]; h=q.sum(2)<12; q[h]=m[222:][h]
    a[33:219,21:235]=0
    mid(a,36,'YOU HAVE BEEN MEASURED',GOLD); put(a,32,50,'SCENE',GREY); put(a,104,50,'GAME FPS',GREY); put(a,176,50,'LOWEST',GREY)
    for i,s in enumerate(('FLIGHT','RACE','CROWD','BATTLE')): put(a,32,64+i*16,s,BONE)
    mid(a,130,'THAT IS ALL OF YOU.',GOLD); put(a,32,144,'FULL SPEED',GREY); put(a,170,144,'SECONDS',GREY); put(a,32,160,'YOUR SPEED',GREY); put(a,160,160,'/ SECONDS',GOLD); put(a,32,176,'SAME RUN CHECK',GREY); put(a,26,192,'PurMark Emulation Benchmarks:',GREY); put(a,26,205,NAME+', '+VER,GREY)
for n,a in (('t',t),('e',e)): np.dstack([a.reshape(-1,256,3),np.full((len(a)*240,256,1),255,'u1')]).tofile('/tmp/k/'+SUB+n)
Image.fromarray(np.hstack([t[3],e[-1]])).resize((1024,480),0).save('/tmp/a.png')
# digits for the numbers: 8 x 16, gold and bone
o=[]
for ch in '0123456789ABCDEF.': 
    g=np.zeros((16,8),'u1'); f=F[ord(ch)-32]
    for r in range(12):
        for b in range(8): g[r,b]=f[r]>>b&1
    o.append(g)
np.stack(o).tofile('/tmp/k/digits')
