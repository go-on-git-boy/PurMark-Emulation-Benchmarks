# film.py RECORDING FIRST OUTDIR : title page, 630 pictures of the recording from picture FIRST on (60 a second there, 15 here), result page
import sys,os,re,subprocess
import numpy as np
from PIL import Image,ImageFilter
rec,first,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; HERE=os.path.dirname(os.path.abspath(__file__)); W,H=248,216; TITLE,FILM,RESULT=60,630,30
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,os.path.join(HERE,"letters.py")],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]; F=[r for r in F if len(r)==12]
L=open(rec+"/info.txt").read().split("\n"); fps,rate=map(float,L[0].split()); size=[tuple(map(int,l.split())) for l in L[1:]]; place=np.cumsum([0]+[w*h*3 for w,h in size]); f=open(rec+"/pictures.raw","rb")
def shot(k): w,h=size[k]; f.seek(int(place[k])); return Image.frombytes("RGB",(w,h),f.read(w*h*3)).resize((W,H),Image.LANCZOS)
def word(a,x,y,s,c,k=1): # with a dark edge
    if x is None: x=(W-8*k*len(s))//2
    g=np.array([[F[ord(ch)-32][2+r]>>q&1 for ch in s for q in range(8)] for r in range(8)],bool).repeat(k,0).repeat(k,1); h,w=g.shape
    for dx,dy in((-1,0),(1,0),(0,-1),(0,1),(1,1),(2,2)) if k>1 else((1,1),(1,0),(0,1)): a[y+dy:y+dy+h,x+dx:x+dx+w][g]=(10,10,30)
    a[y:y+h,x:x+w][g]=c
P=open(out+"/pictures.raw","wb")
a=np.array(shot(first+130).filter(ImageFilter.GaussianBlur(.6))).astype(int); a[:74]=a[:74]*.35+np.array((8,12,40)); a[176:]=a[176:]*.05+np.array((8,12,40)); a=a.astype("uint8")
word(a,None,16,"PLAYDIA",(255,224,96),3); word(a,None,48,"BENCHMARK",(255,255,255),2); word(a,None,182,"42 SECONDS, NOTHING TO PRESS",(255,255,255)); word(a,None,198,"VERSION 1",(150,200,255)); P.write(a.tobytes()*TITLE)
Image.fromarray(a).save(out+"/title.png")
for k in range(FILM): P.write(shot(first+k*4).tobytes())
y=np.linspace(0,1,H)[:,None,None]; a=(np.array((14,22,70))*(1-y)+np.array((30,50,120))*y+np.zeros((H,W,3))).astype("uint8"); a[36:38,16:232]=(255,224,96)
word(a,None,12,"RESULT",(255,224,96),2)
Y,B,G,N=(255,255,255),(150,200,255),(120,255,140),(255,224,96)
for r,(t,c) in enumerate((("TAKE THE TIME FROM THE",Y),("FIRST SCENE TO THIS PAGE.",Y),("",Y),("42 SECONDS = FULL SPEED",G),("SPEED IN PER CENT =",Y),("4200 / SECONDS",N),("",Y),("630 PICTURES, 15 A SECOND",Y),("THIS IS A VIDEO DISC:",B),("IT CANNOT COUNT BY ITSELF.",B),("",Y),("VERSION 1",Y))):
    if t: word(a,20,48+r*13,t,c)
P.write(a.tobytes()*RESULT); P.close(); Image.fromarray(a).save(out+"/result.png")
s=np.fromfile(rec+"/sound.raw","<i2").reshape(-1,2).mean(1); a0=int(first/fps*rate); s=s[a0:a0+int(42*rate)]; t=np.arange(int(42*37800))*rate/37800; s=np.interp(t,np.arange(len(s)),s)
e=np.minimum(1,np.minimum(np.arange(len(s))/2000,(len(s)-np.arange(len(s)))/8000)); np.concatenate([np.zeros(int(TITLE/15*37800)),s*e,np.zeros(int(RESULT/15*37800)+8000)]).astype("<i2").tofile(out+"/sound.raw"); print(TITLE,FILM,RESULT)
