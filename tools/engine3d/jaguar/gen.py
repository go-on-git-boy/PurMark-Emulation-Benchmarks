# gen.py: everything the game shows that is calculated before it runs: data.h (tables and the things in the scenes) and cry.bin, sky.bin, music.bin, logo.bin.
# The things are the ones of models.py (the Dreamcast's, with fewer corners, shared with the PlayStation version); here they get the Jaguar's colors and triangles. Needs numpy and Pillow
import math,re,sys,wave,numpy as np
import models,logo
o=[]
def arr(n,t,v): o.append(f"static const {t} {n}[] __attribute__((aligned(4)))={{"+",".join(str(int(x)) for x in v)+"};")
# ---- color: 16 by 16 colors and 8 bits of brightness. Gouraud shading changes the brightness only
def square(c,r):
    st=17+2.15*min(c,15-c); a=max(0,255-34*(15-c)); b=max(0,255-34*c)
    return min(255,34*c,a+(15-r)*st),min(255,r*st),min(255,34*(15-c),b+(15-r)*st)
SQ=np.array([square(c,r) for c in range(16) for r in range(16)],float); SF=SQ.max(1); SF[SF==0]=1; SN=SQ*255/SF[:,None]; memo={}
def chroma(rgb): # which of the 256 colors, and how bright its brightest part is
    r=[max(0,min(255,float(v))) for v in rgb]; m=max(r)
    if m<3: return 0x88,255.
    k=tuple(int(v*31/m) for v in r)
    if k not in memo: e=((SN-np.array(k)*255/31)**2).sum(1); e[SQ.max(1)==0]=1e18; i=int(np.argmin(e)); memo[k]=(i,float(SF[i]))
    return memo[k]
def bright(rgb,f): return max(0,min(255,int(max(0,max(rgb))*255/f)))
def cry(rgb): i,f=chroma(rgb); return i<<8|max(1,bright(rgb,f))
# ---- tables, as in the PlayStation version
arr("sint","s16",[round(4096*math.sin(i*2*math.pi/1024)) for i in range(1280)])
def hsh(x,y): M=0xffffffff; h=(x*374761393+y*668265263)&M; h=((h^(h>>13))*1274126177)&M; return ((h^(h>>16))&0xffff)/65536
T=[]
for k in range(40):
    for i in range(13):
        x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10; s_=3+hsh(i+60,k)*2.6; gy=2.6*math.sin((x*.0143+.159)*2*math.pi)*math.cos(wz*.0127*2*math.pi)+1.2*math.sin((x*.0334+wz*.0207)*2*math.pi)
        T+=[round(v) for v in (x*80,wz*80,-(gy-.3)*80,s_*80,hsh(i+90,k)*1024,(hsh(i,k+50)-.5)*.17*1024,(.85+hsh(i+7,k)*.5)*4096,(hsh(i+3,k)-.5)*.3*4096)]
arr("grow","s16",[4096*2**(i/64*.73697) for i in range(66)]); arr("push","s16",[(i-127)/16*.0004/(((i-127)/16)**2+.2)*2**20 for i in range(255)]); arr("boxes","s16",T); arr("dice","u8",[int(hsh(i,j)*256) for j in range(16) for i in range(64)])
T=[]
for r in range(13):
    for i in range(-16,17):
        x=(i+(r&1)*.5)*1.02; z=r*1.05-7.4; d=z-8
        if x*x+d*d<49 or z>10 or abs(x)>(z+11.2)*.711+4.7: continue
        k=(i+20)*31+r*17; T+=[round(x*160),round((.05+r*.03-(.2 if r==0 else 0))*-160),round(z*160),(1+k%6 if (k*7>>3)%5==0 else 0)|(k%24)<<3|r<<8]
arr("seats","s16",T)
# ---- the things. The pictures that the other consoles lay over them become colors and, for the eyes and the guitar, more pieces
FUR,EYE,MOUTH,GRID,FRET,WOOD,TAPE=models.FUR,models.EYE,models.MOUTH,models.GRID,models.FRET,models.WOOD,models.TAPE
TEX={FUR:(.95,.95,.95),MOUTH:(.2,.07,.14),GRID:(.72,.72,.76),FRET:(.3,.17,.14),WOOD:(.85,.55,.42),TAPE:(1.0,.88,.5),EYE:(1.0,.84,.8)}
def decorate(s):
    V=s.v; new=[]; caps={}
    def disc(C,ex,ey,n,k,off,col,like):
        P=[C+(ex*math.cos(i*math.pi/4)+ey*math.sin(i*math.pi/4))*k+n*off for i in range(8)]
        if np.cross(P[1]-P[0],P[2]-P[0])@like<0: P=P[::-1]
        o0=len(V); V.extend(P); new.extend([((o0,o0+i,o0+i+1),col,None,None,1) for i in range(1,7)])
    def iris(C,ex,ey,n,r,like):
        disc(C,ex,ey,n,1.0,r*.05,(92,178,132),like); disc(C,ex,ey,n,.56,r*.09,(10,6,14),like); disc(C+(-ex*.34+ey*.34),ex,ey,n,.17,r*.13,(255,255,255),like)
    for f in list(s.f):
        i,c,cell,u,br=f
        if cell==EYE:
            if len(i)==4 and u and not any(abs(a-.5)<.01 and abs(b-.5)<.01 for a,b in u): # a flat eye
                p=[V[k] for k in i]; C=sum(p)/4; ex=(p[1]-p[0])/2; ey=(p[3]-p[0])/2; n=np.cross(ex,ey); l=np.linalg.norm(n)
                if l>1e-9: n=n/l; h=np.linalg.norm(ey); iris(C,ex/np.linalg.norm(ex)*h*.55,ey/h*h*.55,n,h,n)
            else:
                for k,(a,b) in zip(i,u):
                    if abs(a-.5)<.01 and abs(b-.5)<.01: caps.setdefault(tuple(np.round(V[k],4)),[V[k],[],None]); e=caps[tuple(np.round(V[k],4))]; e[1]+=[V[q] for q in i if q!=k]; p=[V[q] for q in i]; e[2]=np.cross(p[1]-p[0],p[2]-p[0])
        if cell==FRET: # seven strings
            p=[V[k] for k in i]; n=np.cross(p[1]-p[0],p[2]-p[0]); n=n/(np.linalg.norm(n) or 1)
            for k in range(7):
                a,b=.08+k*.135,.08+k*.135+.035; q=[p[0]+(p[1]-p[0])*a,p[0]+(p[1]-p[0])*b,p[3]+(p[2]-p[3])*b,p[3]+(p[2]-p[3])*a]; o0=len(V); V.extend([x+n*.015 for x in q]); new.append(((o0,o0+1,o0+2,o0+3),(255,206,70) if k==0 else (232,232,240),None,None,1))
    for P,ring,like in caps.values():
        R=[]; [R.append(x) for x in ring if not any(np.allclose(x,y) for y in R)]
        if len(R)<3: continue
        C=sum(R)/len(R); ax=P-C; n=like/np.linalg.norm(like); n=n if n@ax>=0 else -n; n=ax/(np.linalg.norm(ax) or 1)
        r=sum(np.linalg.norm(x-C) for x in R)/len(R); ex=R[0]-C; ex=ex-n*(ex@n); ex/=np.linalg.norm(ex); ey=np.cross(n,ex)
        iris(P-n*.0,ex*r*.62,ey*r*.62,n,r,like)
    s.f+=new
def emit(name,s,scale,out,light,haze=0,front=0,cells=None,sh=0,flat=0):
    decorate(s); V=[p*scale for p in s.v]; mp={}; pts=[]; idx=[]
    for p in V:
        q=(round(p[0]),round(-p[1]),round(-p[2]))
        if q not in mp: mp[q]=len(pts); pts.append(q)
        idx.append(mp[q])
    N=[np.zeros(3) for _ in pts]; F=[]
    for f in s.f:
        i=[idx[k] for k in f[0]]; u=f[3]; keep=[k for k in range(len(i)) if i[k] not in i[:k]]
        if len(keep)<3: continue
        i=[i[k] for k in keep]; p=[V[f[0][k]] for k in keep]; n=np.cross(p[1]-p[0],p[2]-p[0])+(np.cross(p[2]-p[0],p[3]-p[0]) if len(p)>3 else 0)
        for k in i: N[k]=N[k]+n
        F.append((i,f[1],f[2],f[4],n))
    N=[n/(np.linalg.norm(n) or 1) for n in N]; L=np.array(light[2])/np.linalg.norm(light[2])
    def col(k,c,cell,br,fn,nf):
        n=N[k]; n=n if n@fn>.55*np.linalg.norm(fn) else fn/(np.linalg.norm(fn) or 1); l=1. if br==1 else max(0,min(1,.40+.58*(n@L))); v=[]
        t=TEX.get(cell,(1,1,1))
        for q in range(3):
            x=c[q]*(light[0][q]+(light[1][q]-light[0][q])*l); x=x+((200,112,88)[q]-x)*haze; x*=t[q]
            if cell==GRID and nf&1: x*=.72
            v.append(max(0,min(255,x)))
        return v
    parts=[]; todo=F[:]
    while todo:
        use={}; now=[]; rest=[]
        for f in todo:
            new=[k for k in dict.fromkeys(f[0]) if k not in use]
            if len(use)+len(new)<=120:
                for k in new: use[k]=len(use)
                now.append(f)
            else: rest.append(f)
        parts.append((use,now)); todo=rest
    T=[]; nf=0
    for pn,(use,fs) in enumerate(parts):
        W=[]
        for i,c,cell,br,n in fs:
            nf+=1; cs=[col(k,c,cell,br,n,nf) for k in i]
            if flat or br==2: cs=[[sum(x[q] for x in cs)/len(cs) for q in range(3)]]*len(i)
            # the color of the whole face is the mean of its corners (their sum would run bright ones to yellow and white)
            ch,f=chroma([sum(x[q] for x in cs)/len(cs) for q in range(3)]); l=[bright(x,f) for x in cs]; v=[use[k] for k in i]
            for a,b,d in (((0,3,1),(1,3,2)) if len(i)==4 else ((0,2,1),)):
                W+=[v[a]<<24|v[b]<<16|v[d]<<8|l[a], ch<<24|l[b]<<16|l[d]<<8]
        ks=list(use); vs=[pts[k] for k in ks]
        out.append(f"static const V3 {name}_v{pn}[] __attribute__((aligned(4)))={{"+",".join("{%d,%d,%d,0}"%p for p in vs)+"};"); out.append(f"static const u32 {name}_f{pn}[] __attribute__((aligned(4)))={{"+",".join("%du"%w for w in W)+"};"); T.append("{%d,%d,%s_v%d,%s_f%d}"%(len(vs),len(W)//2,name,pn,name,pn))
    rad=int(max(np.linalg.norm(p) for p in pts))+1; out.append(f"static const Part {name}_p[]={{"+",".join(T)+f"}}; static const Thing {name}={{{len(T)},{sh},{rad>>sh},{name}_p}};"); print(name,"points",len(pts),"faces",len(F),"parts",len(T),file=sys.stderr)
models.emit=emit
defs="typedef struct { s16 x,y,z,pad; } __attribute__((aligned(4))) V3; typedef struct { u16 nv,nt; const V3* v; const u32* f; } Part; typedef struct { u8 n; s8 sh; u16 reach; const Part* p; } Thing;"
things=models.everything(lambda n:None)
# ---- the 16-bit color for every color that the program mixes while it runs
t=bytearray()
for b in range(32):
    for g in range(32):
        for r in range(32): t+=cry((r*255//31,g*255//31,b*255//31)).to_bytes(2,'big')
open('cry.bin','wb').write(t)
# ---- the two skies with clouds, the same as in the PlayStation version, 320 points wide, twice side by side so that they can move on
def fr(w,h,px,py,seed):
    r=np.random.RandomState(seed).rand(py,px); y,x=np.mgrid[0:h,0:w]; a=x*px/w; b=y*py/h; i=a.astype(int); j=b.astype(int); a=a-i; b=b-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    g=lambda p,q:r[q%py,p%px]; return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b
bay=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47,(32,64)); YY,XX=np.mgrid[0:128,0:256]
def sky(a,b,c,k):
    P=[tuple(a[j]+(b[j]-a[j])*i/64 if i<64 else b[j]+(c[j]-b[j])*(i-64)/63 for j in range(3)) for i in range(128)]; v=.08+.84*YY/127; t=np.where(v<.55,v/.55*.5,.5+(v-.55)/.9); n=(fr(256,128,8,13,60+k)*.6+fr(256,128,32,32,61+k)*.4-.5)*.22; br=np.array([sum(p)+.02 for p in P]); want=np.interp(t*127,np.arange(128),br)*(1+n*1.25)
    I=np.clip(np.minimum(np.interp(want,br,np.arange(128)),np.maximum(t*127+3,50))+bay*2,0,127).astype(int); C=np.array([cry([x*255 for x in p]) for p in P]); im=C[I]
    big=im[np.arange(200)*127//240][:,np.arange(320)*4//5]; return np.hstack([big,big])
open('sky.bin','wb').write(np.vstack([sky((.165,.047,.18),(.63,.235,.314),(.91,.63,.41),0),sky((.08,.03,.094),(.353,.11,.267),(.94,.44,.376),3)]).astype('>u2').tobytes())
# ---- the music: the Dreamcast's cut with the quiet farts, one channel, as fast as the sound processor gives it out, a little softer (-20 LUFS)
w=wave.open('music.wav'); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).astype(float).mean(1); a=np.convolve(a,[.25,.5,.25],'same')
RATE=26590906/1216; n=int(len(a)/w.getframerate()*RATE); a=np.interp(np.arange(n)*w.getframerate()/RATE,np.arange(len(a)),a)
GAIN=float(sys.argv[1]) if len(sys.argv)>1 else 1.2
open('music.bin','wb').write(np.clip(a*10**(GAIN/20),-32767,32767).astype('>i2').tobytes()+bytes(64))
# ---- the name
lg=logo.picture(); P=[0]+[cry([x*255 for x in c]) for c in logo.PAL(lambda c:c)[1:]]
open('logo.bin','wb').write(np.array(P)[lg].astype('>u2').tobytes())
# ---- letters: 5 by 7, one square thicker
src=open("letters.py").read(); L={m.group(1) or m.group(2):m.group(3) for m in re.finditer(r"(?:'(.)'|\"(.)\"):\"([0-9A-F ]+)\"",src)}
F=[]
for c in range(32,96):
    v=[int(x,16) for x in L[chr(c)].split()] if chr(c) in L else [0]*7; g=[0]*12
    for y,r in enumerate(v):
        for x in range(5):
            if r>>(4-x)&1: g[y+1]|=0x60>>x
    F+=g
arr("font","u8",F)
open('data.h','w').write("/* made by gen.py */\n"+defs+f"\n#define LOGO_W {lg.shape[1]}\n#define LOGO_H {lg.shape[0]}\n"+"\n".join(o)+"\n"+things)
