"""make_cdi.py OUT [scene ...] : PurMark for the Philips CD-i. The Dreamcast program draws backgrounds and figures apart (the cutter of the Neo Geo CD, neocd_cut/);
here they are turned into what the CD-i can show, and laid on the disc in the order the console needs them, between the sound.
Plane B: backgrounds (the picture chip reads them; a new start address for every line bends and moves them). Plane A: figures, drawn by the processor.
The console has 1 MB: each sector of the disc says where its bytes go, and this file plans when each thing comes and when its place is free again."""
import sys,os,math,struct,hashlib,zipfile,shutil,subprocess,tomllib,numpy as np
from PIL import Image
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E=H+'/engine'; sys.path[:0]=[H,E]
import make_vsmile as V, make_neocd as N
import cdi_disc
P=tomllib.load(open(H+'/consoles/vsmile.toml','rb'))['every_figure']
LEFT,PW,PH=N.LEFT,N.PW,N.PH; K=1.2          # a cut picture has 320 points to the screen, the CD-i 384
STEP=3; PICS=200; RATE=75                    # a new picture every 3 steps (20 a second), 75 sectors a second
AUDIO_EVERY=16                               # one sector in 16 is sound (18.9 kHz, one channel)
BW=512; X0=round(LEFT*K)-48                  # backgrounds: 512 points wide; point X0 of them is the screen's left edge
A_RING=(0x4D000,0x80000); B_RING=(0x20B000,0x280000)
BE=lambda f,*a:struct.pack('>'+f,*a)
def say(*a): print(*a,flush=True)
# ---------- colours and sprites
def quant(px,n):
    px=np.clip(np.asarray(px).reshape(-1,3),16,252).astype(np.uint8)
    if len(px)>400000: px=px[::len(px)//400000+1]
    q=Image.fromarray(px[None]).quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=2,dither=Image.Dither.NONE); p=np.array(q.getpalette()[:n*3]).reshape(-1,3)&0xfc
    return np.concatenate([p,np.zeros((n-len(p),3),int)])
def near(rgb,pal,dither=0):
    s=np.asarray(rgb,float).copy()
    if dither: y,x=np.mgrid[0:s.shape[0],0:s.shape[1]]; b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; s+=(b[y&3,x&3]*dither)[...,None]
    f=s.reshape(-1,3); o=np.zeros(len(f),int); Q=pal.astype(float)
    for i in range(0,len(f),65536): o[i:i+65536]=((f[i:i+65536,None]-Q[None])**2).sum(-1).argmin(1)
    return o.reshape(s.shape[:2]).astype(np.uint8)
def words(p): return b''.join(BE('BBBB',0,*map(int,c)) for c in p)
def enc(ix,m):
    """a sprite as draw_rows reads it"""
    h,w=ix.shape; rows=[]; d=b''
    for y in range(h):
        rows.append(len(d)); x=0; r=b''
        while x<w:
            if x&1==0 and x+1<w and m[y,x] and m[y,x+1]:
                e=x
                while e+1<w and m[y,e] and m[y,e+1]: e+=2
                n=(e-x)//2; L=n//2; B=bytes(ix[y,x:e])
                if L: r+=BE('HH',x,4+(33-L)*2)+B[:L*4]
                if n&1: r+=BE('HH',x+L*4,0)+B[L*4:]
                x=e
            else:
                if m[y,x]: r+=BE('HBB',x,0x80,ix[y,x])
                x+=1
        d+=r+b'\xff\xff'
    o=BE('hhhh',w,h,0,0)+b''.join(BE('H',v) for v in rows)+d; return o+b'\0'*(-len(o)%4)

class Scene:
    """one scene: its background, its colours, its figures, and for every picture what stands where"""
    def __init__(s): s.things={}; s.pics=[]; s.bg=b''; s.palA=None; s.palB=None; s.raw={}; s.last={}; s.cache={}
    def picture(s,key,owner,rgb,m,x,y,same=250):
        """a figure's picture, its left upper corner at x,y on the CD-i's screen; one that looks like the one before is that one again"""
        p=s.last.get(owner)
        if p and p[1].shape==m.shape and m.any() and ((p[0][m].astype(float)-rgb[m])**2).mean()<same and (p[1]!=m).mean()<.08: s.cache[key]=(p[2],x,y)
        else: s.raw[key]=(rgb,m); s.last[owner]=(rgb,m,key); s.cache[key]=(key,x,y)
        return s.cache[key]
    def cut(s,key,owner,frame,lo=-30,hi=350,same=250):
        """frame: a picture of the cutter (320 points to the screen)"""
        if key not in s.cache:
            f=np.array(frame); f[:,:max(0,LEFT+lo),3]=0; f[:,LEFT+hi:,3]=0
            if not (f[...,3]>110).any(): s.cache[key]=None
            else:
                ys,xs=np.where(f[...,3]>110); x0=max(0,xs.min()-2)//5*5; x1=min(f.shape[1],(xs.max()+7)//5*5); f=f[:,x0:x1]
                g=np.array(Image.fromarray(f,'RGBA').resize((round((x1-x0)*K),PH),Image.BICUBIC)); on=g[...,3]>127; ys,xs=np.where(on); a,b,c,d=int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1
                s.picture(key,owner,g[b:d,a:c,:3],on[b:d,a:c],a+round((x0-LEFT)*K),b,same)
        return s.cache[key]
    def encode(s):
        px=np.concatenate([p[m] for p,m in s.raw.values()]); s.palA=np.concatenate([[(252,0,252)],quant(px,126),[(16,16,16)]])
        for key,(rgb,m) in s.raw.items():
            ix=near(rgb,s.palA[1:])+1; h,w=m.shape; L=[]
            for x in range(0,w,64):
                mm=m[:,x:x+64]
                if not mm.any(): continue
                ys=np.where(mm.any(1))[0]; mm=mm[ys[0]:ys[-1]+1]; ii=ix[ys[0]:ys[-1]+1,x:x+64]
                if mm.shape[1]&1: mm=np.pad(mm,((0,0),(0,1))); ii=np.pad(ii,((0,0),(0,1)))
                L.append((enc(ii,mm),x,int(ys[0])))
            s.things[key]=L

def bar(s,sc):
    """the Dreamcast's bar at the top right"""
    for n,st in enumerate(range(0,600,STEP)):
        fill=round(54*(st+1)/600); key=('bar',fill)
        if key not in sc.raw:
            v=np.zeros((5,56),int); v[:]=1; v[1:4,1:1+fill]=2; rgb=np.array([(0,0,0),(52,8,36),(255,200,56)],np.uint8)[v]
            rgb=np.array(Image.fromarray(rgb).resize((68,5),Image.NEAREST)); sc.raw[key]=(rgb,np.ones((5,68),bool))
        sc.pics[n][1].append((key,300,14))

# ---------------------------------------------------------------- RACE
def race():
    say('RACE'); sc=Scene(); c=V.Cut('1')
    F=[N.frames('1/'+n) for n in [f't{i}' for i in range(6)]+['screen','gate']]
    who=[(i,i%3,P['cars']) for i in range(6)]+[(6,5,P['screen']),(7,11,P['screen'])]
    EV=30
    sky=np.array(N.mirror(N.frames('1/sky')[0])); G=[np.array(N.frames(f'1/ground{k}')[0]) for k in (0,7)]
    def over(a,b): al=b[...,3:4]/255.; return (a[...,:3]*(1-al)+b[...,:3]*al).astype(np.uint8)
    def wide(a): return np.array(Image.fromarray(a).resize((round(PW*K),a.shape[0]),Image.BICUBIC))[:,X0:X0+BW]
    al=G[0][...,3]>127; top=int(np.argmax(al[:,LEFT+110:LEFT+210].any(1))); y0=int(np.argmax(al[:,LEFT-40:LEFT+360].any(1)))
    S=wide(sky[:,:,:3]); Gs=[wide(over(sky,g)[y0:]) for g in G]
    sc.palB=quant(np.concatenate([S[:y0+40].reshape(-1,3)]+[g.reshape(-1,3) for g in Gs]),128)
    sc.bg=near(S[:y0],sc.palB,7).tobytes()+b''.join(near(g,sc.palB,5).tobytes() for g in Gs); gl=PH-y0
    sc.wd=[0 if y<top else min(256,round((y-top+2)*256/(PH-top))) for y in range(PH)]
    D=V.dust_run(); ref=c.project(40,0,0,-6)[0]
    for s in range(0,600,STEP):
        o=[]
        for i in range(7,-1,-1):
            first,anchor,every=who[i]; k=min(len(F[i])-1,((s-first)//EV*EV)//every) if s>first else 0
            g=sc.cut((i,k),i,F[i][k])
            if not g: continue
            a=c.path[s,anchor]; b=c.path[first+k*every,anchor]; dx=int(a[0]-b[0]+8)>>4; dy=int(a[1]-b[1]+8)>>4
            if abs(dx)>90 or abs(dy)>90: dx=dy=0
            o.append((g[0],g[1]+round(dx*K),g[2]+dy))
        p=c.project(s,0,0,-6); off=max(-48,min(48,int(p[0]-ref))) if p else 0
        ph=(s*11//15)%15; ph=0 if ph<4 or ph>=11 else 1; sway=round(-V.wave_(s*1024//700,24)*K)
        bands=[(y0,BW,-sway,0),(gl,BW,y0*BW+ph*gl*BW,round(off*K))]     # (lines, bytes to the next line, where in the background, how much the road bends)
        sc.pics.append((bands,o))
    bar(0,sc); return sc

# ---------------------------------------------------------------- the disc's plan
class Ring:
    """places in a part of the memory, each taken from a sector until another"""
    def __init__(s,lo,hi): s.lo,s.hi=lo,hi; s.live=[]
    def take(s,n,now):
        """the first free place of n bytes at sector now; None: nothing free"""
        s.live=[v for v in s.live if v[2]>now]; at=s.lo
        for a,e,_ in sorted(s.live):
            if at+n<=a: break
            at=max(at,e)
        return at if at+n<=s.hi else None
    def mark(s,at,n,until): s.live.append((at,at+n,until))
    def next_free(s,now): return min(v[2] for v in s.live if v[2]>now)

def plan(chunks,sectors):
    """chunks: dicts (data, need, free, ring). They are sent in the order they are needed, each as early as there is room. Sets 'at' in each; returns the data sectors"""
    out=[b'' for _ in range(sectors)]; segs=[[] for _ in range(sectors)]; room=[2040]*sectors; cur=16; worst=10**9
    def skip(i): return i%AUDIO_EVERY==0
    for c in sorted(chunks,key=lambda c:(c['need'],c['free'])):
        n=len(c['data']); ring=c['ring']
        while True:
            at=ring.take(n,cur)
            if at is not None: break
            cur=max(cur+1,ring.next_free(cur))
        ring.mark(at,n,c['free']); c['at']=at; done=0
        while done<n:
            while skip(cur) or room[cur]<12: cur+=1
            m=min(n-done,room[cur]-8)&~3; segs[cur].append(BE('IHH',at+done,m//4,0)+c['data'][done:done+m]); room[cur]-=8+m; done+=m
        worst=min(worst,c['need']-cur)
        assert cur<c['need'],('the disc is too slow here',c['name'],cur,c['need'])
    say(f'    disc: the closest thing arrives {worst} sectors before it is needed')
    return [b''.join(s)+BE('I',0) for s in segs]

def main(O,names=('race',)):
    P_=V.P if hasattr(V,'P') else None
    CUT=N.cut(P); N.CUT=V.CUT=CUT; os.makedirs(O,exist_ok=True)
    start={'title':0,'flight':4.0,'race':14.5,'crowd':25.0,'battle':35.5,'result':46.0}
    MAKE={'race':race}; scenes=[]; t=4.0
    for name in names:
        sc=MAKE[name](); sc.encode(); sc.name=name; sc.start=int(t*RATE)+16; scenes.append(sc); t+=10.5
    END=int((t+4)*RATE)+16; chunks=[]; ringA=Ring(*A_RING); ringB=Ring(*B_RING)
    when=lambda sc,n: sc.start+n*RATE*STEP//60
    for sc in scenes:
        use={}
        for n,(bands,o) in enumerate(sc.pics):
            for key,x,y in o: use.setdefault(key,[n,n])[1]=n
        sc.chunk={}
        for key,(a,b) in use.items():
            if key not in sc.things:
                rgb,m=sc.raw[key]; sc.things[key]=[(enc(near(rgb,sc.palA[1:])+1,m),0,0)]
            data=b''.join(p[0] for p in sc.things[key]); c=dict(name=(sc.name,key),data=data,need=when(sc,a)-2,free=when(sc,b)+8,ring=ringA); sc.chunk[key]=c; chunks.append(c)
        sc.bgc=dict(name=(sc.name,'background'),data=sc.bg+b'\0'*(-len(sc.bg)%4),need=sc.start-2,free=when(sc,PICS)+8,ring=ringB); chunks.append(sc.bgc)
        assert len(sc.bg)<=(B_RING[1]-B_RING[0])//2,len(sc.bg)
        say(f'  {sc.name}: background {len(sc.bg)//1024} KB, figures {sum(len(c["data"]) for c in sc.chunk.values())//1024} KB in {len(sc.chunk)} pictures')
    data=plan(chunks,END)
    # ---- the film: in the start program. For each picture: its lines and its sprites
    film=b''; head=[]
    for sc in scenes:
        offs=[]
        for bands,o in sc.pics:
            offs.append(len(film)); items=[]
            for key,x,y in o:
                at=sc.chunk[key]['at']
                for d,dx,dy in sc.things[key]: items.append(BE('Ihh',at,(x+dx)&~1,y+dy)); at+=len(d)
            film+=BE('HH',len(bands),len(items))+b''.join(BE('HHIhh',l,pitch,sc.bgc['at']+X0*0+off,bend,0) for l,pitch,off,bend in bands)+b''.join(items)
        head.append((sc,offs))
    pals=b''.join(words(sc.palA)+words(sc.palB) for sc,_ in head)
    open(O+'/film.bin','wb').write(film); open(O+'/pals.bin','wb').write(pals)
    open(O+'/data.h','w').write('/* made by make_cdi.py */\n'+f'#define SCENES {len(head)}\n#define PICS {PICS}\n#define END_SECTOR {END}\n'+
      'static const long SCENE_AT[SCENES]={'+','.join(str(sc.start) for sc,_ in head)+'};\n'+
      'static const long FILM_AT[SCENES][PICS]={'+','.join('{'+','.join(map(str,offs))+'}' for _,offs in head)+'};\n'+
      'static const short WD[SCENES][240]={'+','.join('{'+','.join(map(str,sc.wd))+'}' for sc,_ in head)+'};\n')
    say('  sound'); snd=cdi_disc.sound(os.environ.get('MUSIC') or H+'/../consoles/32x/source/music.wav',(END-16)/RATE)
    disc=[]; a=0
    for i in range(END):
        if i<16: disc.append(('n',b''))
        elif i%AUDIO_EVERY==0: disc.append(('a',snd[a:a+2304])); a+=2304
        else: disc.append(('d',data[i]))
    pickle_=__import__('pickle'); pickle_.dump(disc,open(O+'/disc.pkl','wb'))
    for f in ('console_cdi.c','start_cdi.s','link_cdi.ld','build_cdi.sh','cdi_disc.py','logic.h'): shutil.copy(E+'/'+f,O)
    say(f'  film {len(film)//1024} KB, disc {END} sectors')

if __name__=='__main__': main(os.path.abspath(sys.argv[1]),sys.argv[2:] or ('race',))
