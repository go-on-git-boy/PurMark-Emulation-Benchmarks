"""pages.py : the title and the result page as colour numbers -> pages.npz. The pictures are the Dreamcast's, the words are written in the console's own letters"""
from conv import *; import master,sys,subprocess
sys.path.insert(0,HERE+'/..')
from common import font8
FONT=np.array(font8(1),np.uint8).reshape(64,8)
def shot_(scene,step):
    e=dict(os.environ,W='256',H='192',OVER='4',NOSHADOW='1',NOBITS='1',PLAIN='1')
    a=subprocess.run([master.HERE+'/render/hostnt',str(scene),str(step)],env=e,stdout=-1,check=True).stdout
    return np.frombuffer(a,np.uint8).reshape(192,256,4).copy()
def say(T,t,row,col,c,bg=None):  # row: line of the picture
    for i,ch in enumerate(t):
        g=np.unpackbits(FONT[ord(ch)-32][:,None],axis=1).astype(bool); x=(col+i)*8; y=row
        q=T[y:y+8,x:x+8]
        if bg is not None: q[:]=bg
        q[g]=c
def mid(T,t,row,c,bg=None): say(T,t,row,(32-len(t))//2,c,bg)
a=shot_(4,120); T=idx(a,4).astype(np.uint8)
# the cat sits a little higher, so that the name stands clear of its chin, as on the Dreamcast
T[30:174]=T[40:184].copy(); T[174:]=K
mid(T,'EMULATION BENCHMARKS',32,WH); mid(T,'COLECOVISION',160,WH); mid(T,'YOU ARE BEING MEASURED',171,R3); say(T,'VERSION 3',183,1,GY)
r=idx(shot_(5,240),4).astype(np.uint8)
r[6:188,8:248]=K; r[6:8,8:248]=R3; r[186:188,8:248]=R3
# the lines the program adds (numbers, check, verdict) are placed in g/main.c
mid(r,'YOU HAVE BEEN MEASURED',14,Y2); say(r,'SCENE    GAME FPS  LOWEST',32,3,GY)
for i,n in enumerate(('FLIGHT','RACE','CROWD','BATTLE')): say(r,n,46+i*12,3,WH)
mid(r,'SPEED = 4193/SECONDS',97,Y2); mid(r,'THAT IS ALL OF YOU.',112,R3); say(r,'SAME RUN CHECK',128,3,WH)
mid(r,'PURMARK EMULATION BENCHMARKS',159,GY); mid(r,'COLECOVISION, VERSION 3',172,GY)
np.savez_compressed('pages.npz',title=T,res=r)
show([PAL[undo(*two(T))],PAL[undo(*two(r))]],'/tmp/v/h.png',2); Image.open('/tmp/v/h.png').resize((1280,480),0).save('/tmp/v/h.png')
