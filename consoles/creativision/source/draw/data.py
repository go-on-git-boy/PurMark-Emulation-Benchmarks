"""data.py : backgrounds, sprites, music and tables -> g/tables.c (run from ../tms)"""
import sys,os,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,'../crv')
from target import *
import subprocess,master
from bgpack import *
from common import SINE,MAZE,font8
T={'sine':SINE,'maze':MAZE,'font':font8(1)}
z=np.load('../crv/bg.npz')
tt=idx(np.repeat(np.repeat(raw(4,120,B(1,2,3,4,5,6,7)|G_)[1::2,1::2,:3],2,0),2,1),4).astype(np.uint8)[::2,::2] if False else None
E=dict(os.environ,W='256',H='192',OVER='4',NOSHADOW='1',NOBITS='1',PLAIN='1')
full=np.frombuffer(subprocess.run([master.HERE+'/render/hostnt','4','120'],env=E,stdout=-1,check=True).stdout,np.uint8).reshape(192,256,4); a=full[...,:3]; t=idx(np.repeat(np.repeat(a[1::2,1::2],2,0),2,1),4).astype(np.uint8)[::2,::2]
logo=idx(full.copy(),4)[6:30,80:176]; lb=(logo!=1); T['logo']=[int(v) for row in range(3) for c in range(12) for v in np.packbits(lb[row*8:row*8+8,c*8:c*8+8],axis=1)[:,0]]
# the cat sits a little higher, as on the ColecoVision: room for the name below
t[15:87]=t[20:92].copy(); t[87:]=1
# the whiskers are strings one dot thick, which fall between the dots when shrunk: drawn again, three each side, the low right one gold
for y in range(52,96):
    t[y,0:38]=1; t[y,90:128]=1
for y0,y1,c in ((61,66,14),(68,68,14),(75,71,14)):
    for x in range(20,39): yy=int(y0+(y1-y0)*(x-20)/18)&~1; t[yy:yy+2,x]=c
for y0,y1,c in ((66,61,14),(68,68,14),(71,76,11)):
    for x in range(90,110): yy=int(y0+(y1-y0)*(x-90)/19)&~1; t[yy:yy+2,x]=c
for name,im in zip(('bg0','bg1','bg2','bg3','bgt'),[z['arr_%d'%i] for i in range(4)]+[t]):
    h=im[::2].copy()
    if name!='x':     # calm lone dots: a lone dot takes its neighbours' colour
        for y in range(48):
            for x in range(1,127):
                if h[y,x-1]==h[y,x+1]!=h[y,x]: h[y,x]=h[y,x-1]
    n,c=split(h,two,DD); T[name+'n']=lz(n.ravel()); T[name+'c']=lz(c.ravel()); print(name,len(T[name+'n'])+len(T[name+'c']))
def sp(m):  # 16 by 16 bits -> the chip's 32 bytes
    out=[]
    for x0 in (0,8):
        for y in range(16): out.append(sum(1<<(7-x) for x in range(8) if m[y,x0+x]))
    return out
def cells(rgba,x,y,w,h,nx,ny):
    """box of the picture (w by h dots) to nx by ny sprites of 16 by 16: body and black"""
    a=rgba[y:y+h,x:x+w].astype(float)
    im=Image.fromarray(np.ascontiguousarray(rgba[y:y+h,x:x+w])).resize((nx*16,ny*16),0)
    p=np.array(im); on=p[...,3]>127; dark=on&(p[...,:3].sum(2)<130); body=on&~dark
    B_=[];K_=[]
    for j in range(ny):
        for i in range(nx): B_+=sp(body[j*16:j*16+16,i*16:i*16+16]); K_+=sp(dark[j*16:j*16+16,i*16:i*16+16])
    return B_,K_
def box(a,which):
    m=a[...,3]>127; seen=np.zeros(m.shape,bool); L=[]
    for y,x in zip(*np.where(m)):
        if seen[y,x]: continue
        st=[(y,x)]; seen[y,x]=1; ys=[];xs=[]
        while st:
            p,q=st.pop(); ys.append(p);xs.append(q)
            for c in range(max(0,p-1),min(192,p+2)):
                for d in range(max(0,q-1),min(256,q+2)):
                    if m[c,d] and not seen[c,d]: seen[c,d]=1; st.append((c,d))
        L.append((len(ys),min(xs),min(ys),max(xs)-min(xs)+1,max(ys)-min(ys)+1))
    L.sort(reverse=True); return L[which][1:]
P=[]
def add(name,pat):
    T.setdefault('spat',[]); T['P_'+name]=len(T['spat'])//32; T['spat']+=pat
ch=raw(0,0,B(1,5),HOLD=1,LOOPK=2,CT=1)
link=cells(ch,82,64,64,64,2,2); add('link',link[0]); add('linkk',link[1])

from common import CAR
# cars and kittens are drawn by hand on the sprite's own dots: that reads far better than converting
def art(rows): return sp(np.array([[c not in '. ' for c in r] for r in rows]))
BIG=['................','................','....########....','...##########...','..##........##..','..##........##..','.##############.','################','################','##..########..##','################','################','.###........###.','.###........###.','................','................']
SMALL=['................']*5+['......####......','.....#....#.....','....########....','....#.####.#....','....########....','....##....##....']+['................']*5
add('car',art(BIG)); add('carf',art(SMALL))
wk=raw(2,540,B(3),CT=1); x,y,w,h=box(wk,0); c=cells(wk,x-6,y,w+12,h,1,1); add('walk',c[0]); add('walkk',c[1])
add('kit0',art(['................','..##........##..','..###......###..','..############..','.##############.','.##############.','.###..####..###.','.###..####..###.','.##############.','.######..######.','..############..','...##.####.##...','....########....','................','................','................']))
m=np.zeros((16,16),bool); m[7:9,7:9]=1; add('spark',sp(m))
m=np.zeros((16,16),bool); m[6:8,4:6]=1; m[6:8,10:12]=1; add('eyes',sp(m))
print('sprites',len(T['spat']))
A=np.load('../crv/arr2.npz'); f=A['f']
def per(x): return max(1,min(1023,round(2000000/32/x))) if x>0 else 0
mus=[]
for t0 in (0,4,14.5,25,35.5):
    for v,mul in ((0,4),(2,2)):
        for i in range(16):
            d=per(f[v,int((t0+1+i*4/50)*12)]*mul); mus+=[d&15,d>>4] if d else [0,255]
T['mus']=mus
used=sorted(set(ord(ch)-32 for ch in "PURMARK EMULATION BENCHMARKS CREATIVISION YOU ARE BEING MEASURED VERSION 3 HAVE BEEN SCENE GAME FPS LOWEST FLIGHT RACE CROWD BATTLE SPEED = 4200/SECONDS THAT IS ALL OF YOU. SAME RUN CHECK AS IT SHOULD BE NOT, 0123456789ABCDEF"))
T['fmap']=[used.index(i) if i in used else 0 for i in range(64)]; T['font']=[v for i in used for v in font8(1)[i*8:i*8+8]]
LOW={'bg3n','bg3c','bg1c','bgtn'}
with open('../crv/g/tables.c','w') as o:
    h=['typedef unsigned char u8;']
    for k,v in T.items():
        if k.startswith('P_'): h.append('#define %s %d'%(k,v*4)); continue
        o.write(('__attribute__((section(".low"))) ' if k in LOW else '')+'const unsigned char %s[%d]={%s};\n'%(k,len(v),','.join(str(int(q)&255) for q in v)))
        h.append('extern const unsigned char %s[];'%k)
    h.append('#define SPATN %d'%len(T['spat']))
    open('../crv/g/tables.h','w').write('\n'.join(h[1:])+'\n')
print({k:len(v) for k,v in T.items() if not k.startswith('P_')})
