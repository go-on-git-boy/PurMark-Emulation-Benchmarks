"""make_lynx.py : the part of make.py for the Atari Lynx. 64 KB of memory and a cartridge of 512 KB are far too little for a film of whole pictures, so, as on the Neo Geo CD:
the Dreamcast program itself draws the backdrops, grounds and every figure apart (neocd_cut/), this program brings them down to 160 x 102 with 16 colours a scene, and puts the whole show
into one stream: for every picture the sound that goes with it, the sprites that are not in memory yet, and where to draw which. console_lynx.c only reads, draws and counts."""
import os,sys,re,json,math,shutil,subprocess,tempfile,numpy as np
from PIL import Image,ImageFilter
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,H); sys.path.insert(0,H+'/engine')
import make_neocd as N
E=H+'/engine'
W,HT=160,102
# the Dreamcast screen (640 x 480) in the cut pictures: columns 104 to 408, lines 0 to 224. Of it, lines 16 to 464 of 480 are shown
X0,X1,Y0,Y1=104,408,7.5,216.5
SX,SY=W/(X1-X0),HT/(Y1-Y0)
POOL=0x7C00            # bytes of memory for sprites
M=40                   # points around the screen that pictures of things may reach into
def say(*a): print(*a,flush=True)

# ---------------------------------------------------------------- pictures
def down(a,margin=M):
    """a cut picture (224 x 512 x 4) as the Lynx sees it, with a margin: float RGBA, colours weighted with alpha"""
    f=np.asarray(a,np.float32).copy(); f[...,:3]*=f[...,3:4]/255
    w,h=W+2*margin,HT+2*margin; bx0=X0-margin/SX; by0=Y0-margin/SY; bx1=X1+margin/SX; by1=Y1+margin/SY
    pad=128; g=np.zeros((224+2*pad,512+2*pad,4),np.float32); g[pad:pad+224,pad:pad+512]=f
    chans=[np.asarray(Image.fromarray(g[...,c],'F').resize((w,h),Image.BOX,box=(bx0+pad,by0+pad,bx1+pad,by1+pad))) for c in range(4)]
    o=np.stack(chans,2); al=o[...,3:4]
    o[...,:3]=np.where(al>1,o[...,:3]*255/np.maximum(al,1),0)
    return o
def crisp(o,amount=.6):
    """a little sharper: at this size the faces would otherwise be lost"""
    im=Image.fromarray(np.clip(o[...,:3],0,255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1,percent=int(amount*100),threshold=1))
    r=o.copy(); r[...,:3]=np.asarray(im,np.float32); return r

# ---------------------------------------------------------------- colours
W3=np.array([.9,1.2,.7],np.float32)
def q12(c): return np.round(np.clip(c,0,255)/17)*17
def kmeans(px,wt,n,fixed=(),seed=1,rounds=25):
    px=px.astype(np.float32)*W3; fixed=[np.array(f,np.float32)*W3 for f in fixed]; r=np.random.RandomState(seed)
    C=list(fixed)
    d=np.full(len(px),1e12,np.float32)
    for c in C: d=np.minimum(d,((px-c)**2).sum(1))
    while len(C)<len(fixed)+n:
        p=d*wt; p=p/p.sum() if p.sum()>0 else None
        c=px[r.choice(len(px),p=p)]; C.append(c); d=np.minimum(d,((px-c)**2).sum(1))
    C=np.array(C,np.float32)
    for _ in range(rounds):
        a=((px[:,None]-C[None])**2).sum(2).argmin(1)
        for j in range(len(fixed),len(C)):
            m=a==j
            if m.any(): C[j]=(px[m]*wt[m,None]).sum(0)/wt[m].sum()
    return q12(C[len(fixed):]/W3)
class Palette:
    """index 0: black (see-through in sprites), 1: the sky (changes from line to line), 2: the gold of the bar, 3..15: chosen for the scene"""
    def __init__(s,samples,fixed=((17,0,17),),sky=True,n=13):
        px=np.concatenate([p for p,w in samples]); wt=np.concatenate([np.full(len(p),w/max(1,len(p)),np.float32) for p,w in samples])
        r=np.random.RandomState(0); i=r.choice(len(px),min(len(px),12000),replace=False); px,wt=px[i],wt[i]
        gold=np.array((255,204,68),np.float32)
        C=kmeans(px,wt,n-len(fixed),fixed=[gold]+list(fixed))
        s.c=np.zeros((16,3),np.float32); s.c[2]=gold; s.sky=sky
        rest=list(fixed)+list(C); k=3 if sky else 1
        if not sky: s.c[2]=gold; rest=[s.c[1]]+rest
        idx=[i for i in range(1,16) if i!=2 and (i!=1 or not sky)]
        cols=list(fixed)+list(C)
        if not sky: idx=[i for i in range(1,16) if i!=2]
        for i,c in zip(idx,cols): s.c[i]=q12(np.array(c,np.float32))
        s.use=[i for i in range(1,16) if not(sky and i==1)]
    def index(s,rgb):
        p=np.asarray(rgb,np.float32).reshape(-1,3)*W3; c=s.c[s.use]*W3
        d=(p*p).sum(1)[:,None]-2*p@c.T+(c*c).sum(1)[None]
        return np.array(s.use,np.uint8)[d.argmin(1)].reshape(np.asarray(rgb).shape[:-1])
    def bytes(s):
        c=(s.c/17).round().astype(int); return bytes([g for r,g,b in c])+bytes([b<<4|r for r,g,b in c])

# ---------------------------------------------------------------- sprites in the chip's packed form, 4 bits a point
def line(row):
    bits=[]
    def put(v,n): bits.extend((v>>(n-1-i))&1 for i in range(n))
    n=len(row)
    while n and row[n-1]==0: n-=1
    i=0
    while i<n:
        run=1
        while i+run<n and row[i+run]==row[i] and run<16: run+=1
        if run>=3: put(0,1); put(run-1,4); put(int(row[i]),4); i+=run; continue
        j=i
        while j<n and j-i<16 and not (j+2<n and row[j]==row[j+1]==row[j+2]): j+=1
        put(1,1); put(j-i-1,4)
        for v in row[i:j]: put(int(v),4)
        i=j
    if len(bits)%8==0: put(0,8)     # the chip loses the very last bit of a line
    while len(bits)%8: bits.append(0)
    b=bytes(sum(bits[k+m]<<(7-m) for m in range(8)) for k in range(0,len(bits),8))
    if not b: b=b'\0'
    assert len(b)<255
    return bytes([len(b)+1])+b
def pack(a):
    return b''.join(line(r) for r in a)+b'\0'
class Spr:
    """data of a sprite and where its first point goes (Lynx points, relative to the screen)"""
    def __init__(s,a,x,y): s.raw=a.astype(np.uint8).tobytes(); s.d=pack(a); s.x=x; s.y=y; s.w=a.shape[1]; s.h=a.shape[0]
def cut_index(idx,x=0,y=0):
    ys,xs=np.where(idx>0)
    if not len(ys): return None
    return Spr(idx[ys.min():ys.max()+1,xs.min():xs.max()+1],x+int(xs.min()),y+int(ys.min()))
def figure(o,P,margin=M,thr=120):
    """float RGBA from down() -> sprite"""
    on=o[...,3]>thr
    if not on.any(): return None
    idx=np.where(on,P.index(o[...,:3]),0).astype(np.uint8)
    return cut_index(idx,-margin,-margin)

# ---------------------------------------------------------------- the stream and what is in memory
class Stream:
    def __init__(s): s.b=bytearray(); s.at={}; s.used={}; s.frame=0; s.loaded=0; s.peak=0
    def op(s,*v): s.b.extend(v)
    def w(s,v): s.b.extend((int(v)&0xffff).to_bytes(2,'little'))
    def room(s,n):
        """a free place of n bytes: the first gap, else the things not used for the longest time go"""
        while True:
            last=0
            for a,l in sorted((v[0],v[1]) for v in s.at.values()):
                if a-last>=n: return last
                last=a+l
            if POOL-last>=n: return last
            s.drop()
    def drop(s):
        old=[k for k in s.at if s.used[k]<s.frame]
        assert old,f'one picture needs more than the {POOL} bytes of sprite memory'
        del s.at[min(old,key=lambda k:s.used[k])]
    def need(s,items):
        """items: (key, bytes). Makes all of them present and gives their numbers. The same bytes are one thing"""
        for k,d in items:
            if d in s.at: s.used[d]=s.frame
        for k,d in items:
            if d not in s.at:
                while len(s.at)>=250: s.drop()
                a=s.room(len(d)); i=min(set(range(256))-{v[2] for v in s.at.values()}); s.at[d]=(a,len(d),i); s.used[d]=s.frame; s.op(2,i); s.w(a); s.w(len(d)); s.b.extend(d); s.loaded+=len(d)
        return [s.at[d][2] for k,d in items]
    def forget(s): s.at={}; s.used={}
    def draw(s,L):
        """L: dicts key, data, x, y; hs, vs (8.8), tilt, pen, col, flip, back"""
        L=[i for i in L if i]
        adr=s.need([(i['key'],i['data']) for i in L])
        for c in range(0,len(L),255):
            s.op(5,len(L[c:c+255]))
            for i,a in zip(L[c:c+255],adr[c:c+255]):
                hs,vs=i.get('hs',256),i.get('vs',256); tilt=i.get('tilt',0); pen=i.get('pen',0); col=i.get('col')
                wide=(hs|vs)&3 or max(hs,vs)>=1024
                f=((64 if wide else 1) if (hs,vs)!=(256,256) else 0)|(2 if tilt else 0)|(4 if pen else 0)|(8 if i.get('flip') else 0)|(16 if i.get('back') else 0)|(32 if col is not None else 0)
                x,y=i['x']+64,i['y']+64
                if not (0<=x<256 and 0<=y<256): x,y,f=255,255,f
                s.op(f,a,x,y)
                if f&1: s.op(hs>>2,vs>>2)
                if f&64: s.w(hs); s.w(vs)
                if f&2: s.w(tilt)
                if f&4: s.op(pen)
                if f&32: s.op(col)
    def dots(s,L,col):
        a=s.need([('dot',DOT)])[0]; s.op(16,a,col,len(L))
        for x,y in L: s.op(x+64,y+64)
    def lines(s,L,col):
        """thin lines: the dot, stretched and slanted by the chip"""
        a=s.need([('dot',DOT)])[0]; s.op(15,a,col,len(L))
        for x,y,w,h,t in L: s.op(x+64,y+64,w,h); s.w(t)

def item(key,sp,dx=0,dy=0,**kw):
    if sp is None: return None
    x,y=sp.x+int(round(dx)),sp.y+int(round(dy))
    if x>=W or y>=HT or x+sp.w<=0 or y+sp.h<=0: return None
    return dict(key=key,data=sp.d,x=x,y=y,**kw)
DOT=bytes([3,0x80,0x80,0])          # one point of colour 1, made any size by the chip
def box(x,y,w,h,col): return dict(key='dot',data=DOT,x=x,y=y,hs=w<<8,vs=h<<8,col=col,back=col==0)   # colour 0 is see-through unless the sprite is a background one
def seg(x0,y0,x1,y1):
    """a thin line -> x, y, w, h, tilt"""
    if y1<y0: x0,y0,x1,y1=x1,y1,x0,y0
    if max(x0,x1)<0 or min(x0,x1)>=W or y1<0 or y0>=HT: return None
    if y0<0 and y1>y0: x0,y0=x0+(x1-x0)*-y0/(y1-y0),0     # the part above the picture is not drawn: it costs time
    dy=int(round(y1-y0))+1
    if abs(x1-x0)<=abs(y1-y0): x,w,t=int(round(x0)),1,int(round((x1-x0)/max(1,dy)*256))
    else:
        st=(x1-x0)/dy; w=max(1,int(round(abs(st)))); x,t=int(round(x0 if st>0 else x0-w)),int(round(st*256))
    y=int(round(y0))
    if not (-64<=x<190 and -64<=y<190): return None
    return (x,y,min(255,w),min(255,dy),t&0xffff)

# ---------------------------------------------------------------- the recording
def step_tables():
    base=np.array([-64,-44,-30,-20,-12,-7,-3,-1,0,1,3,7,12,20,30,44],float)
    T=[]
    for k in (.12,.25,.45,.7,1.0,1.4,2.0,2.8):
        t=np.clip(np.round(base*k),-128,127).astype(int); t[8]=0
        if t[7]==0: t[7]=-1
        if t[9]==0: t[9]=1
        T.append(t)
    return T
def encode_sound(x):
    """8 bit samples (signed) -> blocks of 32: the number of the best table and 32 steps of 4 bits"""
    T=np.array(step_tables()); out=[]; v=0; x=x.astype(int).tolist(); tl=[list(map(int,t)) for t in T]
    for b in range(0,len(x),32):
        blk=x[b:b+32]; blk+=[0]*(32-len(blk)); best=None
        for n,t in enumerate(tl):
            u=v; err=0; code=[]
            for s in blk:
                c=min(range(16),key=lambda i:abs(u+t[i]-s) if -128<=u+t[i]<=127 else 999); u+=t[c]; err+=(u-s)**2; code.append(c)
                if best and err>best[0]: break
            else:
                if best is None or err<best[0]: best=(err,n,code,u)
        _,n,code,v=best; out.append(bytes([n])+bytes(code[i]<<4|code[i+1] for i in range(0,32,2)))
    return out
def music(L,secs=46.0):
    w=os.environ.get('MUSIC') or H+'/show/out/music.wav'; assert os.path.exists(w),'the recording is missing: show/build.sh puts it at show/out/music.wav'
    rate=L['sound']['rate']; G=L['sound']['gain']
    r=subprocess.run(['ffmpeg','-v','error','-i',w,'-t',str(secs),'-ac','1','-ar',str(rate),'-af','highpass=f=60','-f','s16le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,'<i2').astype(float)/256
    for k,(a,b) in enumerate(((0,14.5),(14.5,25),(25,35.5),(35.5,secs+1))): x[int(a*rate):int(b*rate)]*=G[k]
    lim=L['sound'].get('limit',110.0); kn=lim*.7; big=np.abs(x)>kn
    x=np.where(big,np.sign(x)*(kn+(lim-kn)*np.tanh((np.abs(x)-kn)/(lim-kn))),x)
    return encode_sound(np.round(x))
class Sound:
    """gives each picture the blocks of sound it needs, a little ahead"""
    LEAD=900
    def __init__(s,L,S):
        s.S=S; s.rate=1e6/round(1e6/L['sound']['rate']); s.blocks=music(L); s.sent=0
    def until(s,tick):
        want=min(len(s.blocks),int(math.ceil((tick*.016695*s.rate+s.LEAD)/32)))
        while s.sent<want:
            n=min(want-s.sent,48); s.S.op(1,n)
            for b in s.blocks[s.sent:s.sent+n]: s.S.b.extend(b)
            s.sent+=n

# ---------------------------------------------------------------- the Dreamcast's camera and paths
class Cut:
    def __init__(s,O): s.O=O
    def frames(s,n): return np.memmap(f'{s.O}/{n}.rgba','u1','r').reshape(-1,224,512,4)
    def path(s,part): return np.fromfile(f'{s.O}/{part}/path.s16','<i2').reshape(600,48,3).astype(float)
    def cam(s,part): return np.fromfile(f'{s.O}/{part}/cam.f32','<f4').reshape(600,3,4).astype(float)
def screen(sx,sy):
    """a point of the Neo Geo's 320 wide screen (cut column minus 96) as a Lynx point"""
    return (sx-8)*SX,(sy-Y0)*SY
def project(cam,step,x,y,z):
    v=cam[step]@np.array([x,y,z,1.])
    if v[2]<=.5: return None
    return screen(v[0]/v[2],v[1]/v[2])

# ---------------------------------------------------------------- figures
class Figures:
    """one figure: a picture every few steps, in between it follows its way"""
    def __init__(s,C,part,name,anchor,first,every,cut_every,P,path,key):
        a=C.frames(f'{part}/{name}'); s.first=first; s.every=every; s.path=path; s.anchor=anchor; s.key=key
        step=max(1,every//cut_every); s.every=cut_every*step
        s.sp=[figure(crisp(down(a[k])),P) for k in range(0,len(a),step)]
    def at(s,t,wrap=None):
        k=min(len(s.sp)-1,max(0,(t-s.first)//s.every))
        made=s.first+k*s.every
        if wrap is not None and t>=wrap and made<wrap and k+1<len(s.sp): k+=1; made+=s.every
        made=min(made,599)
        dx=(s.path[t,s.anchor,0]-s.path[made,s.anchor,0])/16*SX; dy=(s.path[t,s.anchor,1]-s.path[made,s.anchor,1])/16*SY
        if abs(dx)>40 or abs(dy)>40: dx=dy=0
        return item((s.key,k),s.sp[k],dx,dy)

def layer_index(o,P,thr=128,sharp=False):
    """grounds: the noise of their skins taken out. Rooms and stages: their lines (truss, bricks, loudspeakers, eyes) kept sharp"""
    im=Image.fromarray(np.clip(o[...,:3],0,255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1,90,2) if sharp else ImageFilter.MedianFilter(3))
    return np.where(o[...,3]>thr,P.index(np.asarray(im,np.float32)),0).astype(np.uint8)
def sky_table(a):
    """the colour of the sky for every line of the screen"""
    o=down(a,0); col=q12(o[...,:3].mean(1))
    c=(col/17).round().astype(int)
    return bytes(g for r,g,b in c),bytes(b<<4|r for r,g,b in c)
def samples(pics,weight,n=12):
    px=[]
    for o in pics:
        on=o[...,3]>128
        if on.any(): px.append(o[on][:,:3])
    return (np.concatenate(px),weight)

SPARK=[(255,204,170),(255,153,170),(255,221,187),(255,170,68)]
# ---------------------------------------------------------------- the four scenes. Each gives: palette, sky, and picture(t) -> list of sprites
def hsh(x,y):
    h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
def faint(P,rgb):
    """the nearest colour for dust: never the gold of the bar"""
    return min((i for i in P.use if i!=2),key=lambda i:float((((P.c[i]-np.array(rgb))*np.array((.9,1.2,.7)))**2).sum()))
def flight(C,L,info):
    say('FLIGHT'); E_=L['every_figure']; path=C.path(0); cam=C.cam(0)
    skyrows=sky_table(C.frames('0/sky')[0])
    lands=C.frames('0/land0')  # one file for each step of the loop
    nl=L['frames']['land']; land=[down(C.frames(f'0/land{int(i*30/nl)}')[0],0) for i in range(nl)]
    cats=[C.frames(f'0/h{i}') for i in range(6)]
    T=C.frames('things')
    sp3=[]
    for k in (0,2,4):
        on=T[k][...,3]>110; ys,xs=np.where(on); sp3.append(np.array(T[k][ys.min():ys.max()+1,xs.min():xs.max()+1],np.float32))
    far=down(C.frames('0/far')[0])
    scr=C.frames('0/screen')
    spk=np.concatenate([i[i[...,3]>110][:,:3] for i in sp3])
    P=Palette([samples([down(c[k]) for c in cats for k in range(5,len(c),9)],4),samples(land,2),samples([far],.7),samples([down(scr[k]) for k in range(0,len(scr),8)],.5),(spk,1.2)],fixed=((17,0,17),(238,204,170),(34,17,34),(85,153,119)))
    hz=np.array((200,112,88),np.float32)
    # loudspeakers: three turns, two sizes, three distances (the same data, other colours)
    spr=[]
    for im in sp3:
        for wide in (28,11):
            hh=max(3,round(wide*im.shape[0]/im.shape[1]*SY/SX))
            q=np.stack([np.asarray(Image.fromarray(im[...,c],'F').resize((wide,hh),Image.BOX)) for c in range(4)],2)
            spr.append(Spr(np.where(q[...,3]>110,P.index(np.clip(q[...,:3]*1.05,0,255)),0).astype(np.uint8),0,0))
    pens=[]
    for h in (.22,.45):
        m=[0]+[int(P.index((P.c[i]*(1-h)+hz*h)[None])[0]) if i!=0 else 0 for i in range(1,16)]
        pens.append(bytes(m[2*i]<<4|m[2*i+1] for i in range(8)))
    info['pens']={1:pens[0],2:pens[1]}
    def hill(x): return 2.6*math.sin((x*.0143+.159)*6.2832)+1.2*math.sin(x*.0334*6.2832)
    def speakers(t,far_=False):
        T_=t/60; travel=T_*4; base=int(travel/6); near=[]; farr=[]
        for j in range(17):
            k=j+base
            for i in range(13):
                x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10; z=wz-travel
                if abs(x)<6 and z<22: continue
                if z<-12 or z>75 or (z>34)!=far_: continue
                size=3+hsh(i+60,k)*2.6
                y=hill(x)-.3-((14-z)*.42 if z<14 and abs(x)<14 else 0)
                v=cam[t]@np.array([x,y,z,1.])
                if v[2]<3: continue
                sx,sy=screen(v[0]/v[2],v[1]/v[2]); w=size*(.95+.0)*370*.475*SX/v[2]*1.0
                if sx<-20 or sx>180 or sy<20 or sy>150 or w<4.5: continue
                kind=(i*7+k*3)%3; big=0 if w>14 else 1; q=spr[kind*2+big]
                hs=int(round(w*256/q.w)); vs=int(round(w*256/q.w*(.85+hsh(i+7,k)*.5)))
                if hs<40: continue
                high=q.h*vs/256
                it=dict(key=('amp',kind,big),data=q.d,x=int(round(sx-w/2)),y=int(round(sy-high)),hs=hs,vs=vs,pen=0 if v[2]<32 else 1 if v[2]<55 else 2)
                if -60<it['x']<W and -60<it['y']<HT: (near if j<5 else farr).append((z,it))
        near.sort(key=lambda a:-a[0]); farr.sort(key=lambda a:-a[0])
        return [i for z,i in farr],[i for z,i in near]
    heads=figure(far,P)
    figs=[Figures(C,0,f'h{i}',i,i,E_['cats'],6,P,path,f'h{i}') for i in range(6)]
    sc=Figures(C,0,'screen',6,3,E_['screen'],12,P,path,'screen')
    behind=speakers(300,True)[0]; landsp=[]
    for o in land:
        idx=layer_index(o,P); under=np.zeros_like(idx)
        for it in behind:
            q=next(q for q in spr if q.d==it['data']); a=np.frombuffer(q.raw,np.uint8).reshape(q.h,q.w)
            w,h=max(1,round(q.w*it['hs']/256)),max(1,round(q.h*it['vs']/256)); a=np.asarray(Image.fromarray(a).resize((w,h),Image.NEAREST))
            if it['pen']: a=np.array([x for b in info['pens'][it['pen']] for x in (b>>4,b&15)],np.uint8)[a]
            x,y=it['x'],it['y']; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(HT,y+h)
            if x1>x0 and y1>y0: t=under[y0:y1,x0:x1]; s_=a[y0-y:y1-y,x0-x:x1-x]; t[s_>0]=s_[s_>0]
        landsp.append(cut_index(np.where(under>0,under,idx).astype(np.uint8)))
    info['early']=[l.d for l in landsp]
    say(f"  land pictures {sum(len(l.d) for l in landsp)} bytes, cats {sum(len(s.d) for f in figs for s in f.sp if s)} bytes")
    thin=faint(P,(150,88,100))
    def hung(t):
        """the strings the far heads hang from, up out of the picture, as the Dreamcast places them"""
        o=[]
        for i in (0,1,2,3,5,6):
            x=(i-3)*21; h=math.sin(t/60*1.3+i*.4)*1.5
            a=project(cam,t,x,8+i,105); b=project(cam,t,x*.6+h,50,70)
            if a and b: o.append(seg(a[0],a[1],b[0],b[1]))
        return ('lines',[(thin,[v for v in o if v])])
    def picture(t):
        farsp,nearsp=speakers(t)
        o=project(cam,t,0,0,100); b=project(cam,300,0,0,100)
        L_=[box(0,0,W,HT,1)]
        if o and b: L_.append(item('heads',heads,o[0]-b[0],o[1]-b[1]))
        L_.append(hung(t))
        L_.append(item(('land',int((t%60)*nl/60)),landsp[int((t%60)*nl/60)]))
        L_+=farsp
        L_.append(sc.at(t))
        L_+=[figs[i].at(t,375) for i in range(5,-1,-1)]
        L_+=nearsp
        return L_
    return P,skyrows,picture

def race(C,L,info):
    say('RACE'); E_=L['every_figure']; path=C.path(1); cam=C.cam(1)
    skyrows=sky_table(C.frames('1/sky')[0])
    ng=L['frames']['ground']; ids=[int(i*15/ng) for i in range(ng)]
    ground=[down(C.frames(f'1/ground{k}')[0],28) for k in ids]
    cars=[C.frames(f'1/t{i}') for i in range(6)]; scr=C.frames('1/screen'); gate=C.frames('1/gate')
    P=Palette([samples([down(c[k]) for c in cars for k in range(5,len(c),13)],3),samples(ground[::2],3),samples([down(scr[k]) for k in range(0,len(scr),8)],.3),samples([down(gate[k]) for k in range(0,len(gate),8)],.6)],fixed=((17,0,17),(238,221,187),(34,17,17)))
    grs=[cut_index(layer_index(o,P,sharp=True),-28,-28) for o in ground]
    say(f"  ground pictures {sum(len(g.d) for g in grs)} bytes"); info['early']=[g.d for g in grs]
    figs=[Figures(C,1,f't{i}',i,i%3,E_['cars'],6,P,path,f't{i}') for i in range(6)]
    sc=Figures(C,1,'screen',6,5,E_['screen'],12,P,path,'screen'); gt=Figures(C,1,'gate',7,11,E_['gate'],12,P,path,'gate')
    ref=project(cam,40,0,0,-6)
    def picture(t):
        q=(t*11)//15; r=q%15; g=min(ng-1,int(r*ng/15+.5))%ng
        L_=[box(0,0,W,HT,1)]
        o=project(cam,t,0,0,-6); off=max(-26,min(26,(o[0]-ref[0]))) if o else 0
        it=item(('gr',g),grs[g])
        if it and abs(off)>=1: it['tilt']=int(round(off*256/grs[g].h))
        L_.append(it)
        L_+=[gt.at(t),sc.at(t)]
        for i in (0,1):
            px,py=screen(path[t,i,0]/16,path[t,i,1]/16)
            for k in range(5):
                u=(t/60*1.7+k*.2+i*.1)%1
                x=int(round(px+(math.sin(k*2.3+i)*8*u-8)*SX+3)); y=int(round(py+(-4+u*30-8)*SY+2)); s=2 if u>.4 else 1
                if 0<=x<W and 0<=y<HT: L_.append(box(x,y,s,s,int(P.index(np.array([[216,160,168]]))[0])))
        L_+=[figs[i].at(t) for i in range(5,-1,-1)]
        return L_
    return P,skyrows,picture

def crowd(C,L,info):
    say('CROWD'); E_=L['every_figure']; path=C.path(2); cam=C.cam(2)
    room=C.frames('2/room'); cats=C.frames('2/cats'); com=C.frames('2/com'); laugh=C.frames('2/laugh')
    every_room=30
    def mir(o): return o
    rs=max(1,E_['room']//every_room); rooms=[down(room[max(k,1)],5) for k in range(0,len(room),rs)]
    cstep=max(1,E_['crowd']//12); crows=[down(cats[k]) for k in range(0,len(cats),cstep)]
    P=Palette([samples(rooms,3),samples(crows[::3],2.5),samples([down(com[k]) for k in range(0,len(com),9)],1.2),samples([down(laugh[k]) for k in range(10,len(laugh),9)],1),(np.array([[255,255,255],[200,60,80]]*20,np.float32),.15)],fixed=((17,0,17),(170,153,170),(204,119,119)),sky=False,n=14)
    rsp=[cut_index(layer_index(o,P,1,True),-5,-5) for o in rooms]; csp=[figure(crisp(o,.8),P) for o in crows]
    say(f"  room {sum(len(s.d) for s in rsp)} bytes, audience {sum(len(s.d) for s in csp)} bytes")
    mike=Figures(C,2,'com',0,1,E_['mike'],6,P,path,'com'); lf=Figures(C,2,'laugh',1,180,E_['laugh'],5,P,path,'laugh')
    white=faint(P,(255,240,240))
    dust=int(P.index(np.array([[255,221,187]]))[0]); mote=faint(P,(200,150,160))
    def way(t,a,x): return path[t,2,x]/16
    def picture(t):
        k=min(len(rsp)-1,t//(every_room*rs)); made=max(1,k*every_room*rs)
        d=(path[t,2,0]-path[made,2,0])/16*SX; u=(path[t,2,1]-path[made,2,1])/16*SY
        L_=[box(0,0,W,HT,0),item(('room',k),rsp[k],d,u,back=False)]
        L_.append(mike.at(t))
        if t>=180: L_.append(lf.at(t))
        if 198<t<300 or t>552:
            for i in range(14):
                n=(int(t*32/60)+int(i*64/14))&63
                if n<58:
                    w=lambda a,amp:math.sin((a&1023)*math.pi/512)*amp
                    v=cam[t]@np.array([(487-9*n+w(i*379,192))/64,(295+5*n+w(i*717+t*3,64))/64,(320-4*n)/64,1.])
                    if v[2]>1:
                        x,y=screen(v[0]/v[2],v[1]/v[2]); x,y=int(round(x)),int(round(y))
                        if 0<=x<W-2 and 0<=y<HT: L_.append(box(x,y,2 if n>16 else 1,1,white))
        k=min(len(csp)-1,max(0,(t-2)//(12*cstep))); made=min(599,2+k*12*cstep)
        d=max(-3,min(3,(path[t,2,0]-path[made,2,0])/16*SX)); u=(path[t,2,1]-path[made,2,1])/16*SY
        if 192<t<234 or t>552: u+=-abs(math.sin(t/60*2.2*math.pi*1.0))*1.6
        L_.append(item(('aud',k),csp[k],d,u))
        # the dust that rises in the light, as the Dreamcast places it (every second mote: the others are under a point wide)
        T_=t/60; mo=[]
        for i in range(0,40,3):
            v_=(T_*.05+hsh(i,7))%1.0
            p=cam[t]@np.array([(hsh(i,8)-.5)*7+math.sin(T_*.1+i*.1),v_*9,3+hsh(i,9)*5,1.])
            if p[2]>1:
                x,y=screen(p[0]/p[2],p[1]/p[2]); x,y=int(round(x)),int(round(y))
                if 0<=x<W and 0<=y<HT: mo.append((x,y))
        L_.append(('dots',[(mote,mo)]))
        return L_
    return P,None,picture

def battle(C,L,info):
    say('BATTLE'); E_=L['every_figure']; path=C.path(3); cam=C.cam(3)
    back=C.frames('3/back'); pit=C.frames('3/pit'); fire=C.frames('3/fire')
    bs=max(1,E_['stage']//50); stages=[down(back[max(k,1) if k<len(back) else -1],5) for k in range(0,len(back),bs)]
    ps=max(1,E_['pit']//12); pits=[down(pit[k]) for k in range(0,len(pit),ps)]
    fires=[down(fire[k],0) for k in range(len(fire))]
    kit=[C.frames(f'3/k{i}') for i in range(7)]; pl=[C.frames(f'3/p{i}') for i in range(4)]
    P=Palette([samples(stages,5),samples([down(c[k]) for c in kit for k in range(5,len(c),23)],2),samples([down(c[k]) for c in pl for k in range(5,len(c),23)],1),samples(pits[::6],.4),samples(fires[::6],.5)],fixed=((17,0,17),(238,204,187),(85,153,102),(221,85,153),(119,85,153)),sky=False,n=14)
    bsp=[cut_index(layer_index(o,P,1,True),-5,-5) for o in stages]; psp=[figure(o,P) for o in pits]
    fsp=[cut_index(np.where((o[...,3]>100),P.index(o[...,:3]),0).astype(np.uint8)) for o in fires]
    say(f"  stage {sum(len(s.d) for s in bsp)} bytes, pit {sum(len(s.d) for s in psp)} bytes, fire {sum(len(s.d) for s in fsp)} bytes")
    ks=[Figures(C,3,f'k{i}',i,i%6,E_['kittens'],6,P,path,f'k{i}') for i in range(7)]
    ps_=[Figures(C,3,f'p{i}',7+i,i,E_['players'],6,P,path,f'p{i}') for i in range(4)]
    c=lambda r,g,b:int(P.index(np.array([[r,g,b]]))[0])
    string=c(170,120,150); gold=c(196,156,92); first_fire=100; fe=6
    def pt(t,a): return screen(path[t,a,0]/16,path[t,a,1]/16)
    def strings(t):
        o=[]; og=[]
        for i in range(7):
            a,b,cc=(np.array(pt(t,20+i*3+q)) for q in range(3)); last=a
            for k in range(1,4):
                m=(3-k)/3; u=k/3; p=a*m*m+b*2*m*u+cc*u*u
                (og if i==0 else o).append(seg(last[0],last[1],p[0],p[1])); last=p
            if path[t,20+i*3,2]>300 and not i&1:
                e=[np.array(pt(t,q)) for q in range(41,45)]; q=i*171/1024; o.append(seg(*(e[0]+(e[2]-e[0])*q),*(e[1]+(e[3]-e[1])*q)))
        return [(string,[s for s in o if s]),(gold,[s for s in og if s])]
    def picture(t):
        k=min(len(bsp)-1,t//(50*bs)); made=max(1,k*50*bs)
        d=lambda made:((path[t,11,0]-path[made,11,0])/16*SX,(path[t,11,1]-path[made,11,1])/16*SY)
        L_=[box(0,0,W,HT,0),item(('stage',k),bsp[k],*d(made))]
        f=(t//fe)%len(fsp); L_.append(item(('fire',f),fsp[f],*d(min(599,first_fire+f*4))))
        L_.append(('lines',strings(t)))
        L_+=[p.at(t) for p in ps_[::-1]]
        L_+=[p.at(t) for p in ks[::-1]]
        k=min(len(psp)-1,max(0,(t-1)//(12*ps))); made=min(599,1+k*12*ps); x,y=d(made)
        h=math.sin(t/60*2*math.pi*1.0)
        L_.append(item(('pit',k),psp[k],x,abs(h)*1.2+y*0))
        return L_
    return P,None,picture

# ---------------------------------------------------------------- words
FONT={}
def _font():
    # 3 x 5 letters, row after row
    g={'A':'010101111101101','B':'110101110101110','C':'011100100100011','D':'110101101101110','E':'111100110100111','F':'111100110100100','G':'011100101101011','H':'101101111101101','I':'111010010010111','J':'001001001101010','K':'101101110101101','L':'100100100100111','M':'101111111101101','N':'110101101101101','O':'010101101101010','P':'110101110100100','Q':'010101101110011','R':'110101110101101','S':'011100010001110','T':'111010010010010','U':'101101101101111','V':'101101101101010','W':'101101111111101','X':'101101010101101','Y':'101101010010010','Z':'111001010100111',
       '0':'111101101101111','1':'010110010010111','2':'110001010100111','3':'110001010001110','4':'101101111001001','5':'111100110001110','6':'011100111101111','7':'111001010010010','8':'111101111101111','9':'111101111001110','.':'000000000000010','%':'101001010100101',' ':'000000000000000',',':'000000000010100',':':'000010000010000'}
    for k,v in g.items(): FONT[k]=np.array([int(c) for c in v],np.uint8).reshape(5,3)
_font()
def write(a,x,y,s,col,scale=1,gap=1):
    for ch in s:
        g=np.kron(FONT[ch],np.ones((scale,scale),np.uint8))
        a[y:y+g.shape[0],x:x+g.shape[1]][g>0]=col; x+=(3+gap)*scale
def width(s,scale=1,gap=1): return len(s)*(3+gap)*scale-gap*scale

# the result page's places
RY=dict(title=7,head=17,row0=25,step=7,score=55,thanks=64,check=73,verdict=81,version=91)
R_FPS,R_LOW,R_SPEED=78,104,136
def pages(C,L):
    say('pages')
    a=np.array(C.frames('page4')[0]); a[...,3]=255
    o=down(a,0)
    # the name and the cat, each cut out and placed with clear gaps between them and the words
    A=a.astype(np.float32)
    def piece(box_,w,h): return np.stack([np.asarray(Image.fromarray(A[...,c],'F').resize((w,h),Image.BOX,box=box_)) for c in range(3)],2)
    bg=A[:,105:109,:3].mean(1)
    def bbox(y0,y1):
        d=np.abs(A[y0:y1,110:402,:3]-bg[y0:y1,None]).sum(2)>45; ys,xs=np.where(d); return (110+xs.min(),y0+ys.min(),111+xs.max(),y0+ys.max()+1)
    logo=bbox(0,50); cat=bbox(50,224)
    lw=64; lh=max(8,round(lw*(logo[3]-logo[1])/(logo[2]-logo[0])))
    ch=47; cw=round(ch*(cat[2]-cat[0])/(cat[3]-cat[1]))
    lp=crisp(np.dstack([piece(logo,lw,lh),np.zeros((lh,lw))]),.6)[...,:3]; cp=crisp(np.dstack([piece(cat,cw,ch),np.zeros((ch,cw))]),1.0)[...,:3]
    def mask(p,y): return np.abs(p-y).sum(2)>40
    ly=2; cy=lh+ly+11
    bgl=np.array([bg[int(np.clip(Y0+y/SY,0,223))] for y in range(HT)])
    px=[(lp[mask(lp,bgl[ly:ly+lh][:,None])],1.5),(cp[mask(cp,bgl[cy:cy+ch][:,None])],5),(np.array([[240,228,200],[224,112,140],[184,168,176]]*30,np.float32),.3)]
    P=Palette(px,fixed=((17,0,17),(238,221,204),(221,119,136),(187,170,170)),sky=True)
    img=np.zeros((HT,W),np.uint8)
    def stamp(p,x,y,h):
        m=mask(p,bgl[y:y+h][:,None]); img[y:y+h,x:x+p.shape[1]][m]=P.index(p)[m]
    stamp(lp,(W-lw)//2,ly,lh); stamp(cp,(W-cw)//2,cy,ch)
    bone,rose,grey=(int(P.index(np.array([c],np.float32))[0]) for c in ((240,228,200),(224,112,140),(184,168,176)))
    def middle(y,s,col): write(img,(W-width(s))//2,y,s,col)
    middle(ly+lh+3,'EMULATION BENCHMARKS',bone)
    y=cy+ch+3
    middle(y,'ATARI LYNX',bone); middle(y+8,'YOU ARE BEING MEASURED',rose)
    write(img,3,HT-6,f"VERSION {L['version']}",grey)
    assert y+8+5<HT-6-1,(y,lh,ch)
    title=(P,sky_table_of(bgl),cut_index(img),img)
    # the result page: inside the mouth, the numbers on a dark panel
    a=np.array(C.frames('page5')[0]); a[...,3]=255; o=down(a,0)
    px=[(o[...,:3].reshape(-1,3),2),(np.array([[240,228,200],[255,208,64],[224,112,140],[184,168,176],[26,10,18]]*40,np.float32),.5)]
    P=Palette(px,fixed=((17,0,17),(34,0,17),(238,221,204),(255,204,68),(221,119,136),(187,170,170)),sky=False,n=14)
    img=np.maximum(P.index(o[...,:3]).astype(np.uint8),1)
    c=lambda *v:int(P.index(np.array([v],np.float32))[0])
    panel,bone,gold,rose,grey=c(34,0,17),c(238,221,204),2,c(221,119,136),c(187,170,170)
    img[3:99,12:148]=panel; img[3,12:148]=rose; img[98,12:148]=rose
    def middle(y,s,col): write(img,(W-width(s))//2,y,s,col)
    middle(RY['title'],'YOU HAVE BEEN MEASURED',gold)
    write(img,20,RY['head'],'SCENE',grey); write(img,R_FPS-width('FPS'),RY['head'],'FPS',grey); write(img,R_LOW-width('LOWEST'),RY['head'],'LOWEST',grey); write(img,R_SPEED-width('SPEED'),RY['head'],'SPEED',grey)
    for i,n in enumerate(('FLIGHT','RACE','CROWD','BATTLE')): write(img,20,RY['row0']+i*RY['step'],n,bone)
    write(img,76,RY['score'],'OF 1000',gold)
    middle(RY['thanks'],'THAT IS ALL OF YOU.',rose)
    write(img,28,RY['check'],'SAME RUN CHECK',grey)
    middle(RY['version'],f"ATARI LYNX, VERSION {L['version']}",grey)
    def words(s,col):
        v=np.zeros((5,width(s)),np.uint8); write(v,0,0,s,col); return Spr(v,0,0)
    good=words('AS IT SHOULD BE',bone); bad=words('NOT AS IT SHOULD BE',rose)
    glyphs=[]
    for k in "0123456789.%ABCDEF":
        d=pack(FONT[k]); glyphs.append(d)
    return title,(P,cut_index(img),good,bad,glyphs,img,bone)
def sky_table_of(col):
    c=(q12(col)/17).round().astype(int)
    return bytes(g for r,g,b in c),bytes(b<<4|r for r,g,b in c)

# ----------------------------------------------------------------
def main(L,limits,O,draft):
    O=os.path.abspath(O); os.makedirs(O+'/src',exist_ok=True)
    E_=L['every_figure']
    C=Cut(N.cut(dict(cats=6,screen=12,cars=6,mike=6,crowd=12,room=30,kittens=6,players=6,pit=12,fire=6)))
    info={'pens':{}}
    title,result=pages(C,L)
    scenes=[]
    for k,f in enumerate((flight,race,crowd,battle)):
        inf={'pens':{}}; scenes.append(f(C,L,inf)+(inf,))
    S=Stream(); say('sound ...'); snd=Sound(L,S)
    gold=2; every=L['show']['every'][0]; steps=600
    def end(dt): S.op(0,dt)
    def pal(P): S.op(3); S.b.extend(P.bytes())
    def sky(rows):
        S.op(4)
        if rows: S.b.extend(rows[0]+rows[1]); S.op(1)
        else: S.b.extend(bytes(204)); S.op(0)
    # ---- the title, 240 pictures of the display
    P,rows,sp,titleimg=title; S.frame+=1
    Image.fromarray(np.where(titleimg[...,None]==0,0,P.c[titleimg]).astype(np.uint8)).save(O+'/title_art.png')
    snd.until(3); S.forget()
    pal(P); sky(rows)
    S.draw([box(0,0,W,HT,1),item('title',sp)]); S.op(11); end(3)
    for f in range(1,80):
        S.frame+=1; snd.until((f+1)*3)
        if f==79: S.draw([box(0,0,W,HT,0)]); S.op(11)
        end(3)
    glyph_items=[('g%d'%i,d) for i,d in enumerate(result[4])]
    for k,(P,rows,picture,inf) in enumerate(scenes):
        base=240+630*k
        if k==0: S.forget()
        pal(P); sky(rows)
        for n,v in inf['pens'].items(): S.op(10,n); S.b.extend(v)
        before=S.loaded; start=len(S.b); most=0
        for p in range(steps//every):
            t=p*every; S.frame+=1
            snd.until(base+t+every)
            if p==0: S.op(6,k)
            S.op(8,every)
            L_=[i for i in picture(t) if i]
            most=max(most,len(L_))
            assert len(L_)<=72,len(L_)
            cut_=next((n for n,i in enumerate(L_) if isinstance(i,tuple)),None)
            if cut_ is None: S.draw(L_)
            else:
                S.draw(L_[:cut_])
                for col,segs in L_[cut_][1]:
                    if segs: (S.lines if L_[cut_][0]=='lines' else S.dots)(segs,col)
                S.draw(L_[cut_+1:])
            S.op(9,faint(P,SPARK[k]),max(1,min(29,29*(t+every)//steps))); S.op(11); end(every)
        say(f"{('FLIGHT','RACE','CROWD','BATTLE')[k]}: {(len(S.b)-start)//1024} KB of stream, {(S.loaded-before)//1024} KB of it sprites, at most {most} sprites a picture")
        S.op(7)
        early=[]
        if k<3:
            nxt=scenes[k+1]; S.forget(); early=[i['data'] for i in nxt[2](0) if isinstance(i,dict)]+nxt[3].get('early',[])
        # ---- as on the Dreamcast the last picture stands for half a second; black only for the moment in which the colours change
        for f in range(10):
            S.frame+=1; snd.until(base+600+(f+1)*3)
            n=0
            while early and n<3600: d=early.pop(0); S.need([(None,d)]); n+=len(d)
            if f==9: S.draw([box(0,0,W,HT,0)]); S.op(11)
            end(3)
        sky(None)
    # ---- the result page
    P,sp,good,bad,glyphs,img,bone=result; S.frame+=1; S.forget()
    Image.fromarray(P.c[img].astype(np.uint8)).save(O+'/result_art.png')
    pal(P); sky(None); snd.until(240+2520+30)
    stride=max(len(d) for d in glyphs)
    a=S.need([('glyphs',b''.join(d+bytes(stride-len(d)) for d in glyphs))])[0]; S.op(12,a)
    ga,ba=S.need([('good',good.d),('bad',bad.d)])
    S.draw([item('result',sp,back=True)])
    S.op(13,ga,ba); S.op(11); end(3)
    for f in range(1,200):
        S.frame+=1; snd.until(240+2520+f*3); end(3)
        if snd.sent>=len(snd.blocks) and f>10: break
    for f in range(70): end(3)      # what is still in the ring plays out
    S.op(255)
    say(f'stream {len(S.b)//1024} KB (sound {len(snd.blocks)*17//1024} KB, sprites {S.loaded//1024} KB)')
    FIRST=6
    room=512*1024-FIRST*2048
    if len(S.b)>room and not draft: sys.exit(f'TOO BIG: {len(S.b)//1024} KB for {room//1024}: raise [every_figure]')
    open(O+'/data.bin','wb').write(S.b)
    open(O+'/src/data.bin','wb').write(S.b)
    num=check_number()
    period=round(1e6/L['sound']['rate'])
    D=[f'#define STREAM_BLOCK {FIRST}',f'#define EXPECT 0x{num}ul',f'#define SOUND_PERIOD {period}',f'#define RATE {60//every}',f'#define POOL_SIZE {POOL}',
       f'#define GLYPH_BYTES {stride}','#define R_GOLD 2',f'#define R_BONE {result[6]}',f"#define R_ROW0 {RY['row0']}",f"#define R_STEP {RY['step']}",f'#define R_FPS {R_FPS}',f'#define R_LOW {R_LOW}',f'#define R_SPEED {R_SPEED}',
       f"#define R_SCORE_X {72}",f"#define R_SCORE_Y {RY['score']}",f"#define R_CHECK_X {100}",f"#define R_CHECK_Y {RY['check']}",f"#define R_VERDICT_X {(W-good.w)//2}",f"#define R_VERDICT_Y {RY['verdict']}",
       '__attribute__((used)) const signed char STEPS[128]={'+','.join(str(int(v)) for t in step_tables() for v in t)+'};','static const unsigned char SPY[256]={'+','.join(str(min(101,(y*122)>>8)) for y in range(256))+'};']
    open(O+'/src/data.h','w').write(f'/* data.h : made by make_lynx.py from {os.path.basename(limits)} and the Dreamcast show, don\'t change it */\n'+'\n'.join(D)+'\n')
    for n in os.listdir(E):
        if re.fullmatch(r'(console|start|build|link|boot)_lynx\..*|logic\.h',n): shutil.copy(E+'/'+n,O+'/src/'+n)
    s=open(O+'/src/build_lynx.sh').read().replace('@NAME@',L['file']); open(O+'/src/build_lynx.sh','w').write(s)
    open(O+'/build.sh','w').write('#!/bin/bash\n# build.sh : makes the game from src/\nset -e; cd "$(dirname "$0")/src"; bash build_lynx.sh\n'); os.chmod(O+'/build.sh',0o755)
    shutil.copy(limits,O+'/limits.toml')
    json.dump(dict(name=L['name'],file=L['file'],group=L.get('group'),core=L['core'],check=num,every=L['show']['every'],version=L.get('version',1),film=len(S.b),music=len(snd.blocks)*17,camera='moves'),open(O+'/made.json','w'),indent=1)
    say(f"{L['name']}: check number will be {num}; {O}")
def check_number():
    t=tempfile.mkdtemp(); open(t+'/a.c','w').write('#include <stdio.h>\ntypedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;\n#define ZP\n#define NB 10\n#include "logic.h"\nint main(void){ck=ch=0; for (int k=0;k<4;k++){logic_start(k); while(step<600) logic();} printf("%04X%04X",ch,ck);}')
    subprocess.run(['gcc','-w','-fwrapv','-I',E,t+'/a.c','-o',t+'/a'],check=True); r=subprocess.run([t+'/a'],capture_output=True,text=True,check=True).stdout; shutil.rmtree(t); return r
if __name__=='__main__':
    import tomllib; main(tomllib.load(open(sys.argv[1],'rb')),sys.argv[1],sys.argv[2],False)
