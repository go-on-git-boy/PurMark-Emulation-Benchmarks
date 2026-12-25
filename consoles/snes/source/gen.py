# gen.py : makes everything the game reads: pictures, colours, tables, sound. The pictures and places come out of the Dreamcast version (dc.py runs its source). Writes assets.bin (the banks after the program) and assets.h
import math,re,subprocess,sys,os,time
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("build",exist_ok=True); sys.path.insert(0,os.environ.get("DC","dreamcast"))
import dc,gsu
from core import *
T0=time.time(); say=lambda *a: print("%5.1f"%(time.time()-T0),*a)
WANT=os.environ.get("ONLY","0123"); SCENES={}; MISC={}
bank() # 1: tables and the program of the Super FX chip
atlas=Atlas()
def glow(r,col): # a soft point of light, hard edged
    a=np.zeros((16,16,4),np.float32)
    for y in range(8):
        for x in range(8):
            d=math.hypot(x-3.5,y-3.5)/r
            if d<1: a[y,x]=(*[min(255,c*(1.25-d*.55)) for c in col],255)
    return a
class Bar(Pic): # how far the scene is: the small bar at the top right. Colours 14 and 15 of the last palette of every scene are its own
    def __init__(s,fr): s.a=np.zeros((16,48,4),np.float32); s.a[2:7,1:47]=(20,8,16,255); s.pal=7; s.i=np.zeros((17,49),np.uint8); s.i[2:7,1:47]=14; n=round(fr*44/600); s.i[3:6,2:2+n]=15; s.at=atlas.add(s.i)
BARS={}; TWO=[(20,8,16),(255,208,64)]
def tiles(p): # number picture 16 high -> two rows of tiles
    return [planes(p[y:y+8,x:x+8],4) for y in (0,8) for x in range(0,p.shape[1],8)]
def smoke_tiles(seed,size=64):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(size)*size; k=np.hypot(f[:,None]*2.6,f[None]); k[0,0]=1; z=np.fft.ifft2(np.fft.fft2(r.normal(size=(size,size)))*k**-1.9*(k>.9)).real; z=(z-z.min())/(z.max()-z.min()); q=(z*4.2-1.6+np.tile(BAYER,(size//4,size//4))).clip(0,3).round().astype(np.uint8); return b"".join(planes(q[y:y+8,x:x+8],2) for y in range(0,64,8) for x in range(0,64,8))
def thick(m): # without lines that are only one or two points wide
    e=m.copy()
    for d in ((0,1),(0,-1),(1,0),(-1,0)): e&=np.roll(m,d,(0,1))
    o=e.copy()
    for a in (-1,0,1):
        for b in (-1,0,1): o|=np.roll(e,(a,b),(0,1))
    return o&m
class Scene:
    def __init__(s): s.fig=Figures(); s.ground=None; s.dots=[]; s.vals=[]; s.pals={}; s.gpal=None
def soft(v): # even areas with clean edges
    for _ in range(3): v=(v*2+np.roll(v,1,0)+np.roll(v,-1,0))/4; v=(v*2+np.roll(v,1,1)+np.roll(v,-1,1))/4
    return v
def crop(keep,box,m=1.0,**k):
    """the Dreamcast's picture of what keep names, m times as large as on this console, box in points of this console (whole numbers)"""
    x0,y0,x1,y1=box; w,h=int(round((x1-x0)*m)),int(round((y1-y0)*m)); return dc.draw(keep,w,h,x0/SX,y0/SY,(x1-x0)/SX,(y1-y0)/SY,**k)
def dots_of(part,colour,n=22,every=2,ok=lambda x,y:True): # the sparks of the scene: list for every step
    o=[]
    for fr in range(0,602):
        if fr%every==0:
            dc.at(part,min(599,fr)); b=dc.bits(); b=b[np.argsort(-b[:,2]*(.3+b[:,3]))]; l=[]
            for x,y,z,life in b:
                X,Y=x*SX-4,y*SY-5
                if 0<=X<248 and 8<=Y<216 and ok(X,Y) and life>.12 and len(l)<n: l.append((int(X),int(Y),(0 if z*life>.045 else 1)))
        o.append(bytes([len(l)])+b"".join(bytes(v) for v in l))
    return o

class Track: # a part of the Dreamcast's picture that is drawn at some steps and in between follows its place and size
    def __init__(s,part,keep,own,pal,cut=.4,flat=False,m=1.0): s.part=part; s.keep=keep; s.own=own; s.pal=pal; s.cut=cut; s.flat=flat; s.art={}; s.box={}; s.m=m; s.pick=None
    def look(s,st): # the Dreamcast stands at step st now
        if st not in s.box: s.box[st]=dc.box(s.own)
        return s.box[st]
    def key(s,st):
        q=s.look(st)
        if q is None: return
        m=s.m; bx=[max(-10,math.floor(q[0]*SX)-1),max(-12,math.floor(q[1]*SY)-1),min(266,math.ceil(q[2]*SX)+1),min(226,math.ceil(q[3]*SY)+1)]; bx[1]-=getattr(s,'grow',0)
        if bx[3]-bx[1]<3 or bx[2]-bx[0]<3: return
        a=crop(s.keep,bx,m)
        if hasattr(s,'grow'): v=a[...,:3].max(2); a[...,3]=np.maximum(a[...,3],v>.45)
        if (a[...,3]>=s.cut).any(): v=shades(a,s.cut); v[...,:3]=np.clip(v[...,:3]+np.array(getattr(s,'add',(0,0,0))),0,255); p=Pic(v,s.pal); p.bx=bx; p.box=q; s.art[st]=p
    def at(s,st,k0):
        b=s.box.get(st); p=s.art.get(k0)
        if b is None or p is None or b[3]*SY<8 or b[1]*SY>223 or b[2]<0 or b[0]>640: return None
        q=p.box; fw,fh=(b[2]-b[0])/(q[2]-q[0]),(b[3]-b[1])/(q[3]-q[1]); mag=max(fw,.4) if s.flat else max(math.sqrt(fw*fh),.4); cx,cy=(b[0]+b[2])/2*SX,(b[1]+b[3])/2*SY; px,py=(q[0]+q[2])/2*SX,(q[1]+q[3])/2*SY; return p,mag/s.m,cx+(p.bx[0]-px)*mag,cy+(p.bx[1]-py)*mag
def cells_of(p,mag,x,y): return sum(1 for j in range(-(-int(p.a.shape[0]*mag)//16)) for z in range(-(-int(p.a.shape[1]*mag)//16)) if (p.a[int(j*16/mag):int((j+1)*16/mag),int(z*16/mag):int((z+1)*16/mag),3]>0).sum()>3 and -16<x+z*16<256 and -9<y+j*16<224)
def share_out(l): # every picture of a figure is cut at the same places of the body, so that its pieces fit when they are drawn anew one after the other
    l=list(l); n={}
    for k,p in l: h,w=p.a.shape[:2]; n[k]=max(n.get(k,1),-(-h//(29 if w>72 else 44)))
    for k,p in l: p.parts=p.cut(-(-p.a.shape[0]//n[k]))
def cast_(s,tracks,steps,keys,extra=0,every=9,most=16):
    """tracks: from front to back. Shares the pieces out so that no group needs more than two rows of 8 cells, each group at its own step"""
    chain={}; keyof=lambda st:max(k for k in keys if k<=st); share_out((o,p) for o,t in enumerate(tracks) for p in t.art.values())
    for n,st in enumerate(steps):
        l=[]; n2=steps[n+1] if n+1<len(steps) else None
        for o,t in enumerate(tracks):
            k0=t.pick(st) if t.pick else keyof(st); p=t.at(st,k0)
            if p is None: continue
            p2=t.at(n2,k0) if n2 else None; pic,mag,x,y=p; v=(0,0) if p2 is None else tuple(round((b-a)/(n2-st)*64)/64 for a,b in zip(p[2:],p2[2:]))
            for j,(k,q) in enumerate(pic.parts):
                Y=y+max(0,k-2)*mag; cc=cells_of(q,mag,x,Y)
                if cc: l.append(((o,j),q,mag,x,Y,v,cc))
        chain[st]=l
    ks=sorted({e[0] for l in chain.values() for e in l}); bins=[[]]
    for k in ks:
        if max(sum(e[6] for e in l if e[0] in bins[-1]+[k]) for l in chain.values())>most: bins.append([])
        bins[-1].append(k)
    print("  groups",len(bins)); ph=every/len(bins)
    for gi,ks in enumerate(bins):
        g=s.fig.group()
        for st in steps:
            es=[e for e in chain[st] if e[0] in ks]; d=0 if st==0 else int(gi*ph); s.fig.event(g,st+d,[(e[1],e[2],e[3]+e[5][0]*d,e[4]+e[5][1]*d,extra) for e in es],[e[5] for e in es])
def objcolours(s,c,pals,extra={}):
    pics=[p for g in s.fig.g for ev in g[1] for p in ev[1]]
    for k in pals: q={id(p[0]):p[0].a for p in pics if p[0].pal==k and not isinstance(p[0],Bar)}.values(); q=np.concatenate([a[a[...,3]>0][:,:3] for a in list(q)+extra.get(k,[])]); s.pals[k]=kmeans(q,15) if k<7 else np.vstack([kmeans(q,13),TWO]); c.obj(k,s.pals[k])
def bargroup(s): # how far the scene is
    g=s.fig.group()
    for st in range(0,600,12): BARS.setdefault(st,None) or BARS.update({st:Bar(st)}); s.fig.event(g,st+(7 if st else 0),[(BARS[st],1.0,199,10,0)],[(0,0)])
def sheetmap(s,use,y0,pal,maps,nil=768,share=(1/3,2/3)):
    """which tiles of the painted sheet are sent: use[row][column]. -> maps of both halves, lists of pieces for the three sends"""
    H,_=use.shape; runs=[]
    for half in (0,1):
        for r in range(H):
            x=np.flatnonzero(use[r,half*16:half*16+16])
            if len(x): runs.append([half*8192+r*512+x[0]*32,(x[-1]-x[0]+1)*32])
    m=[runs[0]]
    for a,n in runs[1:]:
        if a-(m[-1][0]+m[-1][1])<=160 and (a<8192)==(m[-1][0]<8192): m[-1][1]=a+n-m[-1][0]
        else: m.append([a,n])
    total=sum(n for a,n in m); out=[[],[],[]]; to=0; k=0; have=0; where={}
    for a,n in m:
        while n:
            room=max(32,int((total*share[k]-to)//32*32)) if k<2 else n; q=min(n,room)
            out[k].append((a,to//2,q))
            for z in range(0,q,32): where[(a+z)//32]=(to+z)//32
            a+=q; n-=q; to+=q
            if k<2 and to>=total*share[k]-31: k+=1
    print(f"  sheet: {total//32} tiles, pieces {[len(o) for o in out]}"); s.send=out; s.tiles=total//32; s.fig.sheet=[sum(q+24 for *_,q in out[(p+1)%3]) for p in range(3)]
    for b in range(2):
        fm=np.full((32,32),nil)
        for r in range(H):
            for x in range(32):
                q=where.get((x//16*8192+r*512+x%16*32)//32)
                if q is not None and use[r,x]: fm[y0+r,x]=(b*(total//32)+q)|pal<<10|0x2000
        put(maps[b],screens(fm))

# ---- FLIGHT: a cat falls upward out of its own mouth
def flight():
    s=Scene(); c=Colours(); FY=136; dc.freeze(20)
    REF=300; dc.at(0,REF); far=lambda m,a,t,l:((m<=1)|((m==2)&(dc.at.box[:,4]<1/72))|(m==3)|((m==4)&(a<=1))|((m==9)&(a>=3)&(a<=7)))
    W=320; a=dc.draw(far,W,224,-32/SX,0,W/SX,480); a[...,3]=1; sky=shades(a); t,m,P=back(sky,5,2,440,dither=3); put("FLIGHT_T",t); put("FLIGHT_M",screens(over(m))); [c.bg(2+k,P[k]) for k in range(5)]
    # how the camera turns moves everything far away
    dc.camera(0,REF/60); r=dc.spot(0,8,100); hx=[]; hy=[]
    for f in range(640): dc.camera(0,min(f,600)/60); q=dc.spot(0,8,100); hx.append(round(32-(q[0]-r[0])*SX)); hy.append(round(-(q[1]-r[1])*SY)-1)
    s.vals=[hx,hy]
    # mist over the land
    put("SMOKE_T",smoke_tiles(4)); mm=np.full((32,32),512)
    for y in range(15,20):
        for x in range(32): mm[y,x]=384+(y&7)*8+(x&7)
    put("SMOKE_M",screens(mm)); c.put(1,[(8,4,6),(16,9,12),(24,14,18)])
    # the ground: loudspeakers, and the largest cat between them
    say("  loudspeakers"); FONT=48; pics={}
    def ampic(turn,near): # seen straight ahead at this angle
        k=round(turn*28)
        if (k,near) not in pics:
            z=4 if near else 34; dc.amp(REF/60,cam[0],0,z,k/28+yaw,4,1,0,.22); u=4*370/(z+17)*SX; q=dc.spot(cam[0],0,z); X,Y=q[0]*SX,q[1]*SY; h=44 if near else 26; m=h/(4*370/(z+17)*SY); bx=(X-u*.95,Y-u*1.75,X+u*.95,Y+u*.55); a=crop(None,bx,m); pic=Pic(shades(a,.45),0); pic.c=((X-bx[0])*m,(Y-bx[1])*m); pic.u=u*m; pics[k,near]=pic
        return pics[k,near]
    cats={}; rows=[]
    neck0=lambda m,a,t,l:np.where((m==5)&(a==3),1,np.where((m==5)&(a==1),2,np.where((m==1)&(l==0),2,0)))
    def cat0(step,k0):
        if k0 not in cats:
            dc.at(0,k0); keep=lambda m,a,t,l:(m==5)&((a==1)|(a==3)); b=dc.box(lambda m,a,t,l:(m==5)&(a==1)); m=1.0; bx=[max(-8,math.floor(b[0]*SX)-1),max(FY-6,math.floor(b[1]*SY)-1),min(264,math.ceil(b[2]*SX)+1),224]; a=crop(keep,bx,m); p=Pic(shades(a,.42),0); p.bx=bx; p.box=b; cats[k0]=p;
        dc.at(0,step); b=dc.box(lambda m,a,t,l:(m==5)&(a==1)); p=cats[k0]; q=p.box; mag=math.sqrt((b[2]-b[0])*(b[3]-b[1])/(q[2]-q[0])/(q[3]-q[1])); cx,cy=(b[0]+b[2])/2*SX,(b[1]+b[3])/2*SY; px,py=(q[0]+q[2])/2*SX,(q[1]+q[3])/2*SY; return (p,mag,cx+(p.bx[0]-px)*mag,cy+(p.bx[1]-py)*mag-FY,min([255]+[r[1]*SY for r in (dc.spot(-2.2,dc.hills(-2.2,q+step/15),q) for q in np.arange(-12,10,1.)) if r])-FY+3)
    s.ground=Ground(88); land={}
    def ridge(x,z): # how high the land in front of something hides it: the picture of the land is that of step REF
        k=(round(x),round(z))
        if k not in land: l=[dc.spot(x,dc.hills(x,q+20),q) for q in np.arange(-12,z-1.5,1.)]; land[k]=min([255]+[p[1]*SY for p in l if p])
        return land[k]
    for F in range(201):
        st=min(F*3+6,600); T=st/60; cam=(3+math.sin(2*math.pi*T*.05)*3,7,-17); yaw=-.03-math.sin(2*math.pi*T*.05)*.014; travel=T*4; dc.camera(0,T); L=[]
        for k in range(int(travel/6)-1,int(travel/6)+14):
            for i in range(13):
                x=(i-6)*8.5+(dc.hash_(i,k)-.5)*7; wz=k*6+dc.hash_(i+30,k)*4-10; z=wz-travel
                if z<-11 or z>56 or abs(x)<6 and z<22: continue
                S=3+dc.hash_(i+60,k)*2.6; bow=(14-z)*.42 if z<14 and abs(x)<14 else 0; q=dc.spot(x,dc.hills(x,z+20)-.3-bow,z)
                if q is None: continue
                u=S*370*q[2]*SX; X,Y=q[0]*SX,q[1]*SY-FY
                if X+u<0 or X-u>256 or Y<0: continue
                e=(dc.hash_(i,k+50)-.5)*.17+math.atan2(x-cam[0],z+17)/(2*math.pi)-yaw*0; pic=ampic(max(-.3,min(.3,e)),z<16); mag=u/pic.u; L.append((z,(pic,mag,X-pic.c[0]*mag,Y-pic.c[1]*mag,ridge(x,z)-FY)))
        L.sort(key=lambda t:-t[0]); near=[t[1] for t in L if t[0]<8]; fa=[t[1] for t in L if t[0]>=8]
        cs=st if st>=378 else min(st,374); k0=cs-(cs%75) if cs<375 else 375+(cs-375)//75*75; big=cat0(cs,k0)
        n=len(fa); s.ground.paint([fa[:n*2//3],fa[n*2//3:]+[big][:0],[big]+near])
    # the tower: heads and necks above it, front to back
    say("  tower"); names=[]
    for i in range(1,6): names+= [("neck",i-1),("head",i)]
    def keepof(kind,i):
        if kind=="head": return lambda m,a,t,l:np.where((m==5)&(a==3*i+1),1,0)
        return lambda m,a,t,l:np.where((m==5)&(a==3*i+3),1,np.where((m==5)&(a==3*i+1),2,np.where((m==1)&(l==0),2,0)))
    K=[k*75 for k in range(5)]+[375+k*75 for k in range(3)]+[999]; steps=list(range(0,375,6))+[375]+list(range(378,600,6)); art={}
    def boxes(st): dc.at(0,min(st,599)); return {n:dc.box(lambda m,a,t,l:(m==5)&(a==3*n[1]+(1 if n[0]=="head" else 3))) for n in names}
    B={st:boxes(st) for st in sorted(set(steps+[374]+K[:-1]))}
    def piece(n,st,k0):
        b=B[st][n]
        if b is None or b[3]<4 or b[1]*SY>223: return None
        if (n,k0) not in art:
            dc.at(0,k0); q=B[k0][n]; bx=[max(-10,math.floor(q[0]*SX)-1),max(-12,math.floor(q[1]*SY)-1),min(264,math.ceil(q[2]*SX)+1),min(226,math.ceil(q[3]*SY)+1)]
            if bx[3]-bx[1]<3: return None
            idn=n[1]+(1 if n[0]=="neck" else 0)+int(k0/60*.16+1e-6); p=Pic(shades(crop(keepof(*n),bx),.40),idn%7); p.bx=bx; p.box=q; art[n,k0]=p
        p=art[n,k0]; q=p.box; mag=max((b[2]-b[0])/(q[2]-q[0]),.5) ; cx,cy=(b[0]+b[2])/2*SX,(b[1]+b[3])/2*SY; px,py=(q[0]+q[2])/2*SX,(q[1]+q[3])/2*SY; return p,mag,cx+(p.bx[0]-px)*mag,cy+(p.bx[1]-py)*mag
    # pieces of at most three rows of cells, in order from front to back, shared out so that no group needs more than two rows of 8 cells
    order=[("head",5),("neck",4),("head",4),("neck",3),("head",3),("neck",2),("head",2),("neck",1),("head",1),("neck",0)]; steps=list(range(0,370,11))+[378]+list(range(389,600,11)); nxt=lambda st:steps[steps.index(st)+1] if st!=steps[-1] else None; s.fig.cut=377; s.fig.free=(377,378,379); B.update({st:boxes(st) for st in steps if st not in B}); nxt=lambda st:steps[steps.index(st)+1] if st!=steps[-1] else None
    count=lambda p,mag,x,y:sum(1 for j in range(-(-int(p.a.shape[0]*mag)//16)) for z in range(-(-int(p.a.shape[1]*mag)//16)) if (p.a[int(j*16/mag):int((j+1)*16/mag),int(z*16/mag):int((z+1)*16/mag),3]>0).sum()>3 and -16<x+z*16<256 and -9<y+j*16<224)
    chain={}; [piece(n,st,max(k for k in K if k<=st)) for st in steps for n in order]; share_out((n,p) for (n,_),p in art.items() if n in order)
    for st in steps:
        k0=max(k for k in K if k<=st); n2=nxt(st); l=[]
        for n in order:
            p=piece(n,st,k0)
            if p is None: continue
            cross=n2==378; p2=piece(n,374 if cross else n2,k0) if n2 else None; d=(n2 or 600)-st if not cross else 374-st; v=(0,0) if p2 is None or p2[0] is not p[0] else ((p2[2]-p[2])/d,(p2[3]-p[3])/d); v=tuple(round(x*64)/64 for x in v); pic,mag,x,y=p
            for j,(k,q) in enumerate(pic.parts):
                Y=y+max(0,k-2)*mag; cc=count(q,mag,x,Y)
                if cc and (n!=("neck",0) or Y<140): l.append(((order.index(n),j),q,mag,x,Y,v,cc))
        chain[st]=l
    keys=sorted({e[0] for l in chain.values() for e in l}); bins=[[]]
    for k in keys:
        if max(sum(e[6] for e in l if e[0] in bins[-1]+[k]) for l in chain.values())>16: bins.append([])
        bins[-1].append(k)
    print("  groups of the tower",len(bins)); ph=11/len(bins)
    for gi,ks in enumerate(bins):
        g=s.fig.group()
        for st in steps:
            es=[e for e in chain[st] if e[0] in ks]; when=st+(0 if st==0 else gi//3-1 if st==378 else int(gi*ph)); s.fig.event(g,when,[(e[1],e[2],e[3]+e[5][0]*(when-st),e[4]+e[5][1]*(when-st),0) for e in es],[e[5] for e in es])
    # the screen with the eye, and the bar
    say("  eye"); g=s.fig.group(); s.fig.stay=(g,)
    for st in range(0,600,8):
        dc.at(0,st); keep=lambda m,a,t,l:((m==4)&(a>=2))|((m==9)&(a==2)); b=dc.box(lambda m,a,t,l:(m==4)&(a>=2)); bl=math.sin(2*math.pi*st/60*.23)>.95; key=st if bl else st-st%40
        if key not in art: q=[math.floor(b[0]*SX)-1,math.floor(b[1]*SY)-1,math.ceil(b[2]*SX)+1,math.ceil(b[3]*SY)+1]; dc.at(0,key); b0=dc.box(lambda m,a,t,l:(m==4)&(a>=2)); q=[math.floor(b0[0]*SX)-1,math.floor(b0[1]*SY)-1,math.ceil(b0[2]*SX)+1,math.ceil(b0[3]*SY)+1]; p=Pic(shades(crop(keep,q)),7); p.off=(q[0]-b0[0]*SX,q[1]-b0[1]*SY); art[key]=p
        p=art[key]; kb=st-st%12
        if kb not in BARS: BARS[kb]=Bar(kb)
        dc.at(0,min(599,st+8)); b2=dc.box(lambda m,a,t,l:(m==4)&(a>=2)); s.fig.event(g,st,[(p,1.0,b[0]*SX+p.off[0],b[1]*SY+p.off[1],0),(BARS[kb],1.0,199,10,0)],[((b2[0]-b[0])*SX/8,(b2[1]-b[1])*SY/8),(0,0)])
    dc.freeze(-1); say("  dots"); s.dots=dots_of(0,None)
    # colours
    for k in range(7): q=[p.a for p in art.values() if p.pal==k]; q=np.concatenate([a[a[...,3]>0][:,:3] for a in q]) if q else np.zeros((1,3)); s.pals[k]=kmeans(q,15); c.obj(k,s.pals[k])
    gl=[glow(3.2,(255,214,190)),glow(2.0,(236,170,150))]; q=np.concatenate([p.a[p.a[...,3]>0][:,:3] for p in art.values() if p.pal==7]+[a[a[...,3]>0][:,:3] for a in gl]*4); s.pals[7]=np.vstack([kmeans(q,13),TWO]); c.obj(7,s.pals[7])
    q=[p.a for p in pics.values()]; q=np.concatenate([a[a[...,3]>0][:,:3] for a in q]); r=np.concatenate([p.a[p.a[...,3]>0][:,:3] for p in cats.values()]); s.gpal=np.vstack([kmeans(q,5),kmeans(r,10)]); c.bg(1,s.gpal)
    sheetmap(s,np.ones((11,32),bool),17,1,("FIELD_M","FIELD_M2"),share=(.18,.59))
    fix=[index(a,s.pals[7]) for a in gl]; put("FLIGHT_S",b"".join(tiles(np.hstack(fix))[k] for k in range(4)).ljust(1024,b"\0"))
    c.put(0,[(20,8,26)]); put("FLIGHT_P",c.b); return s
W_={}; NIL=768
def over(m): return np.vstack([m[:28],m[27:28],m[27:28],m[:1],m[:1]])

# ---- RACE: a road made of tongue between teeth. Every car is driven by a smaller car
def race():
    s=Scene(); c=Colours(); dc.calm(2); dc.at(1,0); W=320; TOP=96; P7=3.5
    # what the camera does to the points of the road: from points that are asked for
    q=[]; r=[]
    for x,y,z in [(a,b,d) for a in (-9.,0.,7.) for b in (-1.,2.) for d in (-5.,4.,20.,60.)]: v=dc.spot(x,y,z); q.append((x,y,z,1.)); r.append((v[0]/v[2],v[1]/v[2],1/v[2]))
    M=np.linalg.lstsq(np.array(q),np.array(r),rcond=None)[0]; two=math.pi*2
    cxz=lambda z:7*np.sin(two*z*.00557)+z*z*.0011
    cyz=lambda z:1.4*np.sin(two*z*.0119)
    say("  road"); u=np.linspace(-1,1,161); rz=np.zeros((224,W)); ru=np.zeros((224,W)); top=np.full(W,224.); z=-10.5; xs=np.arange(W)+.5
    while z<95:
        g=np.stack([cxz(z)+u*7.5,cyz(z)+1.2*(1-u*u)-.75*np.maximum(0,1-abs(u)*7)-1*np.maximum(0,abs(u)*7-6),np.full_like(u,z),np.ones_like(u)],1)@M; X=g[:,0]/g[:,2]*SX+32; Y=g[:,1]/g[:,2]*SY; y=np.interp(xs,X,Y,left=999,right=999); uu=np.interp(xs,X,u)
        for k in np.flatnonzero(y<top): a,b=int(math.ceil(y[k]-.5)),int(math.ceil(top[k]-.5)); a=max(a,0); rz[a:b,k]=z; ru[a:b,k]=uu[k]; top[k]=y[k]
        z+=.02+max(0,z+8)*.004
    on=np.zeros((224,W),bool)
    for k in range(W): on[int(math.ceil(top[k]-.5)):,k]=top[k]<224
    base=0; n=0
    for st in range(20,600,45): dc.at(1,st); base=base+dc.draw(lambda m,a,t,l:(m==1)|((m==9)&(a==4)),W,224,-32/SX,0,W/SX,480,shadow=False); n+=1
    base=base/n*255; base[...,3]=255
    # the teeth that are far away stand still
    dc.at(1,240); far=dc.draw(lambda m,a,t,l:np.where((m==2)&(dc.at.box[:,4]<1/50),1,np.where(m==1,2,0)),W,224,-32/SX,0,W/SX,480); fr=shades(far,.5); isfar=fr[...,3]>0
    # colours of the road: five palettes, in each two shades of seven colours that change places
    rows=range(TOP//8,28); T=[(y,x) for y in rows for x in range(W//8) if on[y*8:y*8+8,x*8:x*8+8].any()]; vis={}
    mod=np.array([1.04,1.05,1.02,.98,.90,.96,1.0]); rng=np.random.default_rng(3); w=sum(a*np.sin(ru*f+p) for a,f,p in ((.9,5.1,.4),(.5,11.7,1.9),(.45,29.,4.),(.4,67.,2.2))); jig=np.clip((rz-12)/22,0,1); ph=np.floor((rz+w)*7/P7+(np.tile(BAYER,(56,80))*7*jig)).astype(int)%7
    mean=np.array([base[y*8:y*8+8,x*8:x*8+8][on[y*8:y*8+8,x*8:x*8+8]][:,:3].mean(0) for y,x in T]); cen=kmeans(mean,5,wp=1); cen=cen[np.argsort(cen.sum(1))]; pk=((mean[:,None]-cen[None])**2).sum(2).argmin(1); lev=[]
    for k in range(5): q=np.concatenate([base[y*8:y*8+8,x*8:x*8+8][on[y*8:y*8+8,x*8:x*8+8]][:,:3] for (y,x),p in zip(T,pk) if p==k]); l=np.percentile(q@np.array([.3,.6,.1]),[22,78]); lum=q@np.array([.3,.6,.1]); lev.append(np.array([q[abs(lum-v)<=np.partition(abs(lum-v),min(len(q)-1,60))[min(len(q)-1,60)]].mean(0) for v in l]))
    # the sky with everything far away: its own palette
    dc.at(1,300); sk=dc.draw(lambda m,a,t,l:(m==1)&(l==0)&(dc.at.box[:,4]<.001),W,224,-32/SX,0,W/SX,480); sk=np.dstack([sk[...,:3]*255,np.full((224,W),255.)]); sk[isfar]=fr[isfar]; full=sk.copy(); full[on&~isfar]=base[on&~isfar]
    use=np.zeros((16,32),bool); return_=[]
    # teeth: painted again and again
    say("  teeth"); s.ground=Ground(128); pics={}; F0=TOP
    def tooth(kind,side,z):
        zz=min((-10,-8.6,-7,-5,-2.5,1,6,13,24),key=lambda v:abs(math.log((v+13.5)/(z+13.5)))); key=(kind,side,zz)
        if key not in pics:
            dc.calm(2); dc.camera(1,0); dc.tooth(kind,side,zz); b=dc.box(lambda m,a,t,l:a>0)
            if b is None: return None
            bx=[max(-24,math.floor(b[0]*SX)-1),math.floor(b[1]*SY)-1,min(280,math.ceil(b[2]*SX)+1),min(250,math.ceil(b[3]*SY)+1)]
            if bx[2]-bx[0]<2 or bx[3]-bx[1]<2: pics[key]=None; return None
            p=Pic(shades(crop(None,bx),.45),0); v=dc.spot(float(cxz(zz))+side*8.6,float(cyz(zz)),zz); p.o_=(v[0]*SX-bx[0],v[1]*SY-bx[1],v[2]); pics[key]=p if p.a[...,3].any() else None
        return pics[key]
    sway=[]; bob=[]; skyx=[]
    for f in range(640):
        T_=min(f,600)/60; shake=.9**(f%20) if f else 0; sway.append(round(math.sin(two*T_*.13)*1.2*64)); bob.append(round((math.sin(two*T_*.4)*.12+shake*.05)*75)); skyx.append(32+round(T_*.006*640*SX))
    s.vals=[sway,bob,skyx,[(f*11//15)%7*160 for f in range(640)]]; todo=[]
    dc.calm(1)
    for F in range(201):
        T_=min(F*3+6,600)/60; travel=T_*22; f=int(travel/2.5); L=[]
        for i in range(24):
            k=i+f; z=i*2.5-12-(travel-f*2.5)
            if z<-10.5 or z>36.5: continue
            for side in (-1,1): L.append((z,side,k%3))
        todo.append((T_,sorted(L,reverse=True)))
    for T_,L in todo:
        o=[]; put_=[]
        for z,side,kind in L: tooth(kind,side,z)
        dc.calm(1); dc.camera(1,T_)
        for z,side,kind in L:
            p=tooth(kind,side,z)
            if p is None: continue
            v=dc.spot(float(cxz(z))+side*8.6,float(cyz(z)),z)
            if v is None: continue
            mag=v[2]/p.o_[2]; x,y=v[0]*SX-p.o_[0]*mag,v[1]*SY-p.o_[1]*mag-F0; h,w_=p.a.shape[:2]
            if x>255 or x+w_*mag<1 or y>127 or y+h*mag<1: continue
            o.append((p,mag,x,y)); yy=np.arange(128); xx=np.arange(256); sy=((yy-y)/mag).astype(int); sx=((xx-x)/mag).astype(int); oy=(yy>=y-1)&(sy<h+1); ox=(xx>=x-1)&(sx<w_+1); a=np.zeros((128,256),bool); a[np.ix_(oy,ox)]=p.a[sy[oy].clip(0,h-1)][:,sx[ox].clip(0,w_-1),3]>0; use|=a.reshape(16,8,32,8).any((1,3)); put_.append(a)
        n=len(o); s.ground.paint([o[:n*3//4],o[n*3//4:n*9//10],o[n*9//10:]])
    q=np.concatenate([p.a[p.a[...,3]>0][:,:3] for p in pics.values() if p]); s.gpal=kmeans(q,15); c.bg(1,s.gpal)
    # tiles of the background
    which={t:k for t,k in zip(T,pk) if (on[t[0]*8:t[0]*8+8,t[1]*8:t[1]*8+8]&~isfar[t[0]*8:t[0]*8+8,t[1]*8:t[1]*8+8]).sum()>=20}; rest=full.copy(); tl=[]; seen={}
    for y,x in which: rest[y*8:y*8+8,x*8:x*8+8,3]=0
    st,mp,sp=back(rest,1,7,640-len(which)-4,dither=2); n0=len(st)//32; c.bg(7,sp[0])
    for (y,x),k in which.items():
        Y,X=slice(y*8,y*8+8),slice(x*8,x*8+8); o=on[Y,X]&~isfar[Y,X]; l=lev[k]; lum=base[Y,X,:3]@np.array([.3,.6,.1]); lv=l@np.array([.3,.6,.1]); t=(lum-lv[0])/max(1,lv[1]-lv[0]); b=(t+np.tile(BAYER,(2,2))*.9>.5).astype(int); i=1+ph[Y,X]*2+b
        if (~o).any(): i=np.where(o,i,np.where(full[Y,X,:3].sum(-1)<300,9,3))
        i=i.astype(np.uint8); key=i.tobytes()
        if key not in seen: seen[key]=n0+len(tl); tl.append(i)
        mp[y,x]=seen[key]|(2+k)<<10
    tl=[None]*n0+tl
    print("  tiles of road and sky",len(tl),"road",len(which),"of them far",sum(1 for y,x in which if y<14)); s.back=len(tl); put("RACE_T",st+b"".join(planes(t,4) for t in tl[n0:])); put("RACE_M",screens(over(mp)))
    cyc=b""
    for t in range(7):
        b=b""
        for k in range(5): b+=b"\0\0"+bgr([(lev[k][v]*mod[(p+t)%7]).clip(0,255) for p in range(7) for v in range(2)])+b"\0\0"
        cyc+=b
    b_,a_=place(cyc); s.cyc=(b_,a_)
    # how far one step to the side moves every line
    iz=[]
    for y in range(TOP,224):
        z=rz[min(223,y),160] if on[y,160] else 95; iz.append(384/(z+13.5)*SX)
    W_["t_iz"]=[round(v*1024) for v in iz]
    sheetmap(s,use,TOP//8,1,("TEETH_M","TEETH_M2"))
    # cars, gate and screen
    say("  cars"); dc.calm(1); N=[4,4,3,3,2,2]; o=0; tr=[]
    for i in range(6):
        for k in range(N[i]): f=(lambda a0:lambda m,a,t,l:(m==3)&(a>=a0)&(a<a0+6))(o+2+6*k); tr.append(Track(1,f,f,(i+k)%3,.4))
        o+=1+6*N[i]
    gate=lambda m,a,t,l:m==4
    g1=Track(1,gate,gate,3,.35); tr.insert(16,g1); a0=o+1; tr.append(Track(1,lambda m,a,t,l:((m==3)&(a>=a0))|((m==9)&(a<=2)),lambda m,a,t,l:(m==3)&(a>=a0),7,.5))
    steps=list(range(0,600,8)); keys=list(range(0,600,120))
    for st in steps:
        dc.at(1,st)
        for t in tr: t.look(st)
        if st in keys: [t.key(st) for t in tr]
    cast_(s,tr,steps,keys,0x1000,8); bargroup(s)
    s.dots=dots_of(1,None,n=8); gl=[glow(1.8,(240,160,170)),glow(1.1,(200,120,140))]; objcolours(s,c,[0,1,2,3,7],{7:gl*3})
    fix=[index(a,s.pals[7]) for a in gl]; put("RACE_S",b"".join(tiles(np.hstack(fix))[k] for k in range(4)).ljust(1024,b"\0")); c.put(0,[(20,8,26)]); put("RACE_P",c.b); dc.calm(0); return s

# ---- CROWD: the microphone tells the jokes, the comedian is its stand, one cat sits there many times
SEATS=[0]*429; NOW=[0]; two=math.pi*2
def crowd():
    s=Scene(); c=Colours(); REF=250; W=320; TOP=144
    dc.at(2,REF); t=dc.at.tags; n=np.arange(len(t)); rays=n[(t[:,0]==9)&(t[:,1]==5)][:6]
    a=dc.draw(lambda m,a,t,l:(m==1)|np.isin(n,rays[:4]),W,224,-32/SX,0,W/SX,480); a[...,3]=1; pl=shades(a); pl[184:,:,3]=0
    st,mp,P=back(pl,6,2,460,dither=2); put("CROWD_T",st); put("CROWD_M",screens(over(mp))); [c.bg(2+k,P[k]) for k in range(6)]
    # smoke and the ray that wanders: light that is added
    sm=dc.draw(lambda m,a,t,l:((m==9)&(a>=2)&(a<=4)),W,224,-32/SX,0,W/SX,480)[...,:3]; b=dc.draw(lambda m,a,t,l:np.isin(n,rays[4:]),W,224,-32/SX,0,W/SX,480)[...,:3]; b*=np.clip((84-np.arange(224))/24,0,1)[:,None,None]; sm*=np.clip((np.arange(224)-78)/8,0,1)[:,None,None]; v=(sm+b)[:,32:288]; f=np.clip(np.arange(256)/24,0,1)[None,:,None]; v=v*f+np.roll((sm+b)[:,32-0:288],0,1)[:,::-1]*(1-f)*.0; lum=soft(v.max(2)); top=np.percentile(lum[lum>.01],97); q=np.clip(lum/top*3,0,3); q=np.floor(q+.5).clip(0,3).astype(int); col=(v[q==3].mean(0)*255); im=np.zeros((224,256,4)); L3=np.array([col*k/3 for k in (1,2,3)]); im[q>0]=np.concatenate([L3[q[q>0]-1],np.full((int((q>0).sum()),1),255.)],1)
    bt,bm,_=back(im,1,0,220,bpp=2,dither=0,tile0=416); c.put(1,_[0]); put("VEIL_T",bt); put("VEIL_M",screens(bm,fill=416))
    # the camera
    def cam(st): dc.camera(2,min(st,600)/60)
    cam(REF); r=dc.spot(0,3.5,9.5); hx=[]; hy=[]; sh=[]; dr=[]
    ap=dc.spot(0,14,9); foot=lambda T:dc.spot(math.sin(two*T*.1)*6,0,-4); slope=lambda p,q:(q[0]-p[0])*SX/((q[1]-p[1])*SY); s0=slope(ap,foot(REF/60)); ay=ap[1]*SY; ax=ap[0]*SX
    for f in range(640):
        cam(f); T_=min(f,600)/60; q=dc.spot(0,3.5,9.5); hx.append(round(32-(q[0]-r[0])*SX)); hy.append(round(-(q[1]-r[1])*SY)-1); p=dc.spot(0,14,9); d=slope(p,foot(T_))-s0; sh.append(round(-d*4096)); dr.append(round(-(p[0]*SX-ax)+0))
    s.vals=[hx,hy,sh,dr,[round(f/60*7) for f in range(640)]]; W_["t_ray"]=[round((y-ay)*16) for y in range(127)]
    # the audience, seen from behind: every row has its place, its size and how high it hops
    say("  audience"); s.ground=g=Ground(80); lod=lambda r:0 if r<2 else 1 if r<5 else 2; RZ=(-6.9,-4.3,1.); have={}
    for r in range(13):
        for i in range(-16,17):
            x=(i+(r&1)*.5)*1.02; z=r*1.05-7.4
            if x*x+(z-8)**2<49 or abs(x+.8)*180/(z+11.2)>128+62+40/(z+11.2)*3: continue
            k=(i+20)*31+r*17; fur=1+k%6 if (k*7>>3)%5==0 else 0; have.setdefault((lod(r),fur),[]).append((r*33+i+16,k%24))
    s.seatpics=[]; MASK={}
    for (l,fur),where in sorted(have.items()):
        z=RZ[l]
        for e in (0,1): 
            dc.camera(2,0); q=dc.spot(-.8,.05,z); dc.seat(0,l,fur,z,0); b=dc.box(lambda m,a,t,l:a>=0); bx=[math.floor(b[0]*SX)-1,math.floor(b[1]*SY)-1,math.ceil(b[2]*SX)+1,math.floor(b[1]*SY)+int((b[3]-b[1])*SY)+1]; dc.seat(0,l,fur,z,e*(fur>=0)); mm=1.2 if l==0 else 1.6; sh_=shades(crop(None,bx,mm),.4); br=thick(sh_[...,3]>0) if fur==0 else None; MASK.setdefault(l,br); sh_[...,3]*=MASK[l]; ys,xs=np.flatnonzero(MASK[l].any(1)),np.flatnonzero(MASK[l].any(0)); y0,x0=ys[0],xs[0]; p=Pic(sh_[y0:ys[-1]+1,x0:xs[-1]+1],0); p.o_=((q[0]*SX-bx[0])*mm-x0,(q[1]*SY-bx[1])*mm-y0,q[2]*mm); p.whole=1; s.seatpics.append(p)
        for a_,n_ in where: SEATS[a_]=(s.seatpics[-2],n_)
    g.extra=s.seatpics; out=[]
    for F in range(201):
        T_=min(F*3+6,600)/60; dc.camera(2,T_); rec=[]
        laugh=(3.2<T_<3.9) or T_>9.2; hop=bytes(round(abs(math.sin(two*(T_*2.2+n_*.13)))*255) if laugh else 0 for n_ in range(24)); eyes=1 if T_>8.05 else 0
        for r in range(12,-1,-1):
            z=r*1.05-7.4; y=.05+r*.03-(.2 if r==0 else 0); A,B=dc.spot(-16*1.02+(r&1)*.51,y,z),dc.spot(16*1.02+(r&1)*.51,y,z); p=next(q for q in s.seatpics if q.a.shape and q is SEATS_PIC(s,r,have,lod)); iz=(A[2]+B[2])/2; mag=iz/p.o_[2]; k=max(0,min(255,round(math.log2(1/mag)*32)+128)); mag=2**(-(k-128)/32)
            rec.append(le(round((A[0]*SX-p.o_[0]*mag)*32),round((B[0]-A[0])*SX/32*32))+bytes([max(0,min(255,round((A[1]+B[1])/2*SY-p.o_[1]*mag-TOP+16))),k,min(255,round(.16*451*iz*SY)) if iz<1 else 9,r]))
        out.append((b"\1"+hop+bytes([eyes])+b"".join(rec)))
    # what the rows in front hide isn't drawn: how far down every row is seen, in steps of 8 lines
    area=[0,0,0,0]; lim=np.zeros((201,13),int); shapes={}
    def shape(p,k):
        if (id(p),k) not in shapes:
            m=2**(-(k-128)/32); h,w=p.a.shape[:2]; H=max(1,round(h*m)); W0=max(1,round(w*m)); shapes[id(p),k]=p.a[(np.arange(H)/m).astype(int).clip(0,h-1)][:,(np.arange(W0)/m).astype(int).clip(0,w-1),3]>0
        return shapes[id(p),k]
    for F,o in enumerate(out):
        seen=np.zeros((80,256),bool); hop=o[1:25]
        for q in range(12,-1,-1):
            u=o[26+q*8:34+q*8]; X=int.from_bytes(u[:2],"little",signed=True); D=int.from_bytes(u[2:4],"little",signed=True); L=0; a_=[]
            for i in range(33):
                v=SEATS[u[7]*33+i]; x=X+D*i>>5
                if v and -60<x<256:
                    y=max(0,u[4]-16-(hop[v[1]]*u[6]>>8)); m=shape(v[0],u[5]); m=m[:max(0,80-y),max(0,-x):256-x]; x=max(0,x)
                    if not m.size: continue
                    z=seen[y:y+m.shape[0],x:x+m.shape[1]]; w=(m&~z).any(1); a_.append((y,m.shape))
                    if w.any(): L=max(L,y+int(np.flatnonzero(w)[-1])+2)
            for i in range(33): # they are entered after the row is looked at: nothing of one's own row counts as hidden
                v=SEATS[u[7]*33+i]; x=X+D*i>>5
                if v and -60<x<256:
                    y=max(0,u[4]-16-(hop[v[1]]*u[6]>>8)); m=shape(v[0],u[5]); m=m[:max(0,80-y),max(0,-x):256-x]; x=max(0,x); seen[y:y+m.shape[0],x:x+m.shape[1]]|=m
            l8=min(10,-(-L//8)); lim[F,q]=l8*8; j=0 if q<7 else 1 if q<10 else 2; area[3]+=sum(h*w for y,(h,w) in a_); area[j]+=sum(max(0,min(h,l8*8-y))*w for y,(h,w) in a_); o=o[:33+q*8]+bytes([u[7]|l8<<4])+o[34+q*8:]
        assert not area[2]; out[F]=o[:26+80] # the three nearest rows are below the picture
    print("  points painted a step, by thirds; before",[a//201 for a in area],lim[0].tolist(),lim[150].tolist())
    s.raw=out; put_=np.ones((10,32),bool); sheetmap(s,put_,TOP//8,1,("SEATS_M","SEATS_M2")); q=np.concatenate([np.concatenate([p.a[p.a[...,3]>0][:,:3]]*(4 if f==0 else 1)) for p,(l,f) in zip(s.seatpics,[k for k in sorted(have) for e in (0,1)])]); s.gpal=kmeans(q,15); c.bg(1,s.gpal)
    # the figures
    say("  figures"); WO=[int(v) for v in re.search(r"WIDE_OPEN\[\d*\]=\{([^}]*)\}",open("jokes.h").read())[1].split(",") if v.strip()]; wo=lambda st:WO[min(299,st//2)]
    tg=lambda m0,a0:(lambda m,a,t,l:(m==m0)&(a==a0)); lit=lambda k:lambda m,a,t,l:k(m,a,t,l)|((m==9)&(a==(6 if NOW[0]>474 else 5))); mouth=Track(2,lit(tg(2,4)),tg(2,4),1,.4,True); mic=Track(2,lit(tg(2,3)),tg(2,3),0); man=Track(2,lit(tg(2,1)),tg(2,1),0); lk=[min(range(20,590),key=lambda st:abs(wo(st)-v)) for v in (0,50,100,150,200,250)]; mouth.pick=lambda st:min(lk,key=lambda k:abs(wo(k)-wo(st)))
    ls=[0]+list(range(200,600,6)); ms=list(range(0,600,4)); fs=list(range(0,600,10)); keys=list(range(0,600,100))
    op=lambda st:.7+.4*abs(math.sin(two*st/60*2.3)); body=Track(2,tg(3,1),tg(3,1),2); bk=[min(range(470,560),key=lambda st:abs(op(st)-v)) for v in (.7,.78,.86,.94,1.02,1.1)]; body.pick=lambda st:min(bk,key=lambda k:abs(op(k)-op(st))); legs=[]; body.flat=True
    for j,ph in ((2,.0),(3,.5)):
        f=(lambda ph:lambda st:math.sin(two*(st/60*1.6+ph)) if st<480 else 0)(ph); t=Track(2,tg(3,j),tg(3,j),2); lg=[min(range(432,479),key=lambda st:abs(f(st)-v)) for v in (-1,-.5,0,.5,1)]; t.pick=(lambda f,lg:lambda st:min(lg,key=lambda k:abs(f(k)-f(st))))(f,lg); t.k_=lg; legs.append(t)
    for st in sorted(set(ms+fs+ls+lk+bk+legs[0].k_+legs[1].k_+keys)):
        NOW[0]=st; dc.at(2,st); [t.look(st) for t in [mouth,mic,man,body]+legs]
        if st in lk: mouth.key(st)
        if st in bk: body.key(st)
        for t in legs:
            if st in t.k_: t.key(st)
        if st in keys: mic.key(st); man.key(st)
    cast_(s,[mouth],ms,keys,0,4); cast_(s,[mic,man],fs,keys,0,10); cast_(s,legs+[body],ls,keys,0,6); bargroup(s)
    # dust, and eyes that fly
    s.dots=dots_of(2,None,n=7); dc.at(2,590); a=max(dc.at.tags[dc.at.tags[:,0]==9][:,1])-1; n=np.arange(len(dc.at.tags)); w=n[(dc.at.tags[:,0]==9)&(dc.at.tags[:,1]==a)]; j=max(w[::2],key=lambda i:dc.at.box[i][2]-dc.at.box[i][0]); b=dc.at.box[[j,j+1]]; x0,y0,x1,y1=b[:,0].min(),b[:,1].min(),b[:,2].max(),b[:,3].max(); eyes=[]
    for z in (8,6): e=np.zeros((16,16,4),np.float32); d=dc.draw(lambda m,a,t,l:np.isin(n,[j,j+1]),z,z,x0,y0,x1-x0,y1-y0); q=shades(d/d[...,3].max(),.35); q[...,:3]=q[...,:3]*.5+np.array((110,40,40))*.5; e[:z,:z]=q; eyes.append(e) # half see-through on the Dreamcast
    for f in range(602):
        T_=min(f,600)/60
        if not (3.3<T_<5 or T_>9.2): continue
        dc.camera(2,T_); l=[]
        for i in range(14):
            t=(T_*.5+i/14)%1; e=.12+t*.16; q=dc.spot(7.6-t*9+math.sin(two*i*.37)*3,4.6+t*5+math.sin(two*(i*.7+T_*.2)),5-t*4); X,Y=q[0]*SX-4,q[1]*SY-5
            if 0<=X<250 and 8<=Y<216 and t<.93: l.append(bytes([int(X),int(Y),2 if e>.2 else 3]))
        o=s.dots[f]; s.dots[f]=bytes([o[0]+len(l)])+b"".join(l)+o[1:]
    gl=[glow(1.3,(230,170,130)),glow(.8,(190,120,90))]+eyes; objcolours(s,c,[0,1,2,7],{7:gl*3}); fix=[index(a,s.pals[7]) for a in gl]; put("CROWD_S",b"".join(tiles(np.hstack(fix))[k] for k in range(8)).ljust(1024,b"\0")); c.put(0,[(8,3,12)]); put("CROWD_P",c.b); return s

# ---- BATTLE: a band plays its own funeral. The guitar is as tall as a church, its strings hold seven small cats
def battle():
    s=Scene(); c=Colours(); REF=0; W=320; TOP=184
    def cam(st): dc.camera(3,min(st,600)/60)
    dc.at(3,REF); t=dc.at.tags; n=np.arange(len(t)); ray=n[(t[:,0]==9)&(t[:,1]==11)]; swing=np.concatenate([ray[4*i:4*i+2] for i in (1,3,5,7,9)]); fl_=n[(t[:,0]==9)&(t[:,1]==10)][-42:]; swing=np.concatenate([swing,fl_]); still=lambda m,a,t,l:((m<=4)|((m==6)&((a<=3)))|((m==9)&(a<=11)))&~np.isin(n,swing)
    a=dc.draw(still,W,224,-32/SX,0,W/SX,480); a[...,3]=1; pl=shades(a); lim=640
    st,mp,P=back(pl,6,2,lim,dither=1); put("BATTLE_T",st); put("BATTLE_M",screens(over(mp))); [c.bg(2+k,P[k]) for k in range(6)]
    hot=max(range(6),key=lambda k:np.sort(np.minimum(P[k][:,0],P[k][:,1])-P[k][:,2])[-5:].mean()); fl=b""; r=np.random.default_rng(5); print("  palette of the fire",hot)
    for k in range(8):
        q=P[hot].copy(); w=np.clip((np.minimum(q[:,0],q[:,1]*1.3)-q[:,2]-20)/90,0,1)[:,None]; g=np.array([1.12,.86,1.0,1.2,.8,1.05,.92,1.15])[k]; q=(q*(1-w)+w*np.clip(q*np.array([1.0,g,g*.9])*(.6+.4*g),0,255)); fl+=b"\0\0"+bgr(q)
    s.cyc=place(fl); s.cycat=(2+hot)*16
    # the beams that swing
    b=dc.draw(lambda m,a,t,l:np.isin(n,swing[:-42]),W,224,-32/SX,0,W/SX,480)[:,32:288,:3]; b=b*np.clip((168-np.arange(224))/40,0,1)[:,None,None]; b=b*np.clip((abs(np.arange(256)-126)[None,:]-10)/24+np.clip((90-np.arange(224))/30,0,1)[:,None],0,1)[...,None]; lum=soft(b.max(2)); top=np.percentile(lum[lum>.01],92); q=np.floor(np.clip(lum/top*3,0,3)+.5).clip(0,3).astype(int); col=b[q==3].mean(0)*255*.9; im=np.zeros((224,256,4)); im[q>0]=np.concatenate([np.array([col*k/3 for k in (1,2,3)])[q[q>0]-1],np.full((int((q>0).sum()),1),255.)],1); bt,bm,bp=back(im,1,0,250,bpp=2,dither=0,tile0=128); c.put(1,bp[0]); put("BEAM_T",bt); put("BEAM_M",screens(bm,fill=128))
    # the camera
    cam(REF); r0=dc.spot(0,5,10.5); f0=dc.spot(0,0,2.6); y0=r0[1]*SY; hx=[]; hy=[]; df=[]; sw_=[]
    for f in range(640): cam(f); q=dc.spot(0,5,10.5); w=dc.spot(0,0,2.6); hx.append(round(32-(q[0]-r0[0])*SX)); hy.append(round(-(q[1]-r0[1]+w[1]-f0[1])/2*SY)-1); df.append(round(-((w[0]-f0[0])-(q[0]-r0[0]))*SX*64)); T_=min(f,600)/60; sw_.append(round(math.sin(two*(T_*.23+.3))*.35*4096-math.sin(two*.3)*.35*4096))
    s.vals=[hx,hy,df,sw_,[(f//4*5+f//12)%8*32 for f in range(640)]]; fy_=dc.spot(0,0,9.5) if cam(REF) is None else 0; ya,yb=fy_[1]*SY,f0[1]*SY; W_["t_deck"]=[round(1024*max(0,min(1,(y-ya)/(yb-ya)))) for y in range(97,224)]; W_["t_beam"]=[max(0,y-30)*16 for y in range(127)]
    # the pit
    say("  pit"); s.ground=Ground(40); pics={}
    for fur in range(7):
        cam(0); q=dc.spot(0,-1.5,-3.2); dc.pit(0,fur,0,-3.2); b=dc.box(lambda m,a,t,l:a>=0); bx=[math.floor(b[0]*SX)-1,math.floor(b[1]*SY)-1,math.ceil(b[2]*SX)+1,math.ceil(b[3]*SY)+1]; sh_=shades(crop(None,bx,1.3),.42); own_=thick(sh_[...,3]>0) if fur==0 else own_; sh_[...,3]*=own_; p=Pic(sh_,0); p.o_=((q[0]*SX-bx[0])*1.3,(q[1]*SY-bx[1])*1.3,q[2]*1.3); pics[fur]=p
    todo=[]
    for F in range(201):
        st=min(F*3+6,599); T_=st/60; dc.at(3,st); g=dc.state()[0].copy(); L=[]; cam(st)
        for r in range(3,-1,-1): pass
        for r in range(4):
            for i in range(-10,11):
                k=(i+10)*13+r*29; n_=k%24; x=(i+(r&1)*.5)*1.7+g[n_]*.3; z=-.2-r*1.55; j=abs(math.sin(two*(T_*2+n_*.11))); y=-1.5+j*.55*(.5+dc.hash_(i+20,r))-r*.12; q=dc.spot(x,y,z)
                if q is None: continue
                p=pics[0 if k%5 else 1+k%6]; mag=q[2]/p.o_[2]; X,Y=q[0]*SX-p.o_[0]*mag,q[1]*SY-p.o_[1]*mag-TOP
                if X<256 and X+p.a.shape[1]*mag>0 and Y<40: L.append((p,mag,X,max(0,Y)))
        m_=len(L); s.ground.paint([L[:m_//2],L[m_//2:m_*3//4],L[m_*3//4:]])
    q=np.concatenate([np.concatenate([p.a[p.a[...,3]>0][:,:3]]*(4 if f==0 else 1)) for f,p in pics.items()]); s.gpal=kmeans(q,15); c.bg(1,s.gpal); sheetmap(s,np.ones((5,32),bool),TOP//8,1,("PIT_M","PIT_M2"))
    # small cats, the band, the eyes
    say("  figures"); lit=lambda k:lambda m,a,t,l:k(m,a,t,l)|((m==9)&(a==11)); tg=lambda m0,*A:(lambda m,a,t,l:(m==m0)&np.isin(a,A)); kit=[]; KP=[0,1,2,0,1,2,0]
    for i in range(7): kit.append(Track(3,tg(5,2*i+1),tg(5,2*i+1),0)); kit[-1].add=(24,12,14)
    band=[Track(3,tg(6,*A),tg(6,*A),3+j) for j,A in enumerate(((4,5,6),(7,8,9),(10,11),(12,13,14)))]; eyes=[Track(3,(lambda i:lambda m,a,t,l:((m==2)&(a==29+i))|((m==9)&(a==2+i)))(i),tg(2,29+i),7) for i in range(4)]
    cand=[]
    for i in range(7): f=(lambda i:lambda m,a,t,l:(m==6)&(a==15+i))(i); t=Track(3,lambda m,a,t,l:((m==6)&(a>=15))|((m==9)&(a==10)),f,7,.45); t.pick=lambda st:0; t.flat=True; t.grow=9; cand.append(t)
    ph=lambda i,st:(st/60*2+i*.1)%1; bk=[[min(range(20,140),key=lambda st:abs(ph(i,st)-v)) for v in (.05,.15,.25,.35,.45,.75)] for i in range(4)]
    for t in band: t.add=(40,16,28) # the light in front of them changes: they get its middle, else their clothes would flicker
    for i,t in enumerate(band): t.pick=(lambda i:lambda st:min(bk[i],key=lambda k:min(abs(ph(i,k)-ph(i,st)),1-abs(ph(i,k)-ph(i,st)))))(i); t.flat=True
    ks=list(range(0,600,10)); bs=list(range(0,600,5)); keys=list(range(0,600,100)); es=list(range(0,600,12)); ek=[k for k in range(0,600,60)]
    for st in sorted(set(ks+bs+es+ek+sum(bk,[]))):
        dc.at(3,st); [t.look(st) for t in kit+band+eyes+cand]; st==0 and [t.key(0) for t in cand]
        if st in keys: [t.key(st) for t in kit]
        for i,t in enumerate(band):
            if st in bk[i]: t.key(st)
    mean=np.array([np.mean([p.a[p.a[...,3]>0][:,:3].mean(0) for p in t.art.values()],0) for t in kit]); ce=kmeans(mean,3,wp=1); g=((mean[:,None]-ce[None])**2).sum(2).argmin(1)
    for t,k in zip(kit,g):
        t.pal=int(k)
        for p in t.art.values(): p.pal=int(k)
    order=sorted(range(7),key=lambda i:i&1); cast_(s,[kit[i] for i in order],ks,keys,0,10); cast_(s,cand,ks,keys,0,10); cast_(s,[band[1],band[2],band[0],band[3]],bs,keys,0,5); bargroup(s)
    s.dots=dots_of(3,None,n=8); gl=[glow(1.6,(255,180,80)),glow(1.0,(220,130,60))]; objcolours(s,c,list(range(8)),{7:gl*3}); fix=[index(a,s.pals[7]) for a in gl]; put("BATTLE_S",b"".join(tiles(np.hstack(fix))[k] for k in range(4)).ljust(1024,b"\0")); c.put(0,[(6,2,8)]); put("BATTLE_P",c.b); return s
def SEATS_PIC(s,r,have,lod): return s.seatpics[2*sorted(have).index((lod(r),0))]

# ---- the title and the numbers
BONE,GOLD,GREY,ROSE=(240,224,196),(255,208,64),(168,152,164),(224,112,140); DIGITS="0123456789ABCDEF.-/ "
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import letters
def rows_(ch): # one letter: 12 rows, thick, 7 wide; or thin, 6 wide
    return [[v>>i&1 for i in range(7)] for v in letters.rows(ch)]
def page(lines,shadow): # words of 2 bits: tiles and map. The signs that change come first
    a=np.zeros((224,256),np.uint8); pal=np.zeros((28,32),int)
    for x,y,col,small,t in lines:
        w=6 if small else 7; t=t.upper(); x=round(x-len(t)*w/2)+1 if x<0 or small==2 else x
        for n,ch in enumerate(t):
            g=rows_(ch) if not small else [[int(h,16)>>(4-i)&1 if i<5 else 0 for i in range(6)] for h in ("0 0 "+letters.L[ch]+" 0 0 0").split()]
            for j in range(12):
                for i in range(w):
                    if g[j][i]:
                        if shadow and a[y+j+1,x+n*w+i+1]==0: a[y+j+1,x+n*w+i+1]=2; pal[(y+j+1)//8,(x+n*w+i+1)//8]=col
                        a[y+j,x+n*w+i]=1; pal[(y+j)//8,(x+n*w+i)//8]=col
    tl=[np.zeros((8,8),np.uint8)]
    for ch in DIGITS: g=np.zeros((8,8),np.uint8); g[0:8,0:7]=np.array(rows_(ch))[1:9]; tl.append(g)
    m=np.zeros((28,32),int); seen={}
    for y in range(28):
        for x in range(32):
            t=a[y*8:y*8+8,x*8:x*8+8]
            if t.any(): k=seen.setdefault(t.tobytes(),len(tl)); k==len(tl) and tl.append(t); m[y,x]=k|pal[y,x]<<10|0x2000
    print("  words:",len(tl),"tiles"); return b"".join(planes(t,2) for t in tl),m
def words(c,s2=(16,6,16)):
    for k,v in enumerate((BONE,GOLD,GREY,ROSE)): c.put(k*4+1,[v,s2,v])
def middle_(y,col,t,small=0): return (128-round(len(t)*(6 if small else 7)/2),y,col,small,t)
def title():
    c=Colours(); words(c); dc.at(4,100); a=dc.draw(lambda m,a,t,l:(l==0)&(a>0),256,224); pl=shades(a,.45); t,m,P=back(pl,5,3,560,dither=1); put("CAT_T",t); put("CAT_M",screens(m)); [c.bg(3+k,P[k]) for k in range(5)]
    b=dc.draw(lambda m,a,t,l:l==2,256,224); b[36:]=0; t,m,P=back(shades(b,.4),2,1,120,dither=1); put("LOGO_T",t); put("LOGO_M",screens(m)); [c.bg(1+k,P[k]) for k in range(2)]
    t,m=page([middle_(35,0,"EMULATION BENCHMARKS"),middle_(188,0,"SUPER NINTENDO"),middle_(201,3,"YOU ARE BEING MEASURED"),(9,211,2,1,"VERSION 4")],True); put("TW_T",t); put("TW_M",screens(m)); c.put(0,[(0,0,0)]); put("TITLE_P",c.b)
    v=[[],[]]
    for f in range(640):
        T_=min(f,300)/60; v[0].append(round(-1.25*math.sin(two*math.sin(two*T_*.07)*.02)*697/7.7*SX+1.25*math.sin(two*math.sin(two*100/60*.07)*.02)*697/7.7*SX)); v[1].append(round((math.sin(two*T_*.09)-math.sin(two*100/60*.09))*.006*two*4096))
    W_["t_roll"]=[(y-124)*16 for y in range(60,187)]; return v
def result():
    c=Colours(); words(c); dc.at(5,200); a=dc.draw(lambda m,a,t,l:l==0,256,224); a[...,3]=1; pl=shades(a); pl[74:166,42:214,3]=0; t,m,P=back(pl,6,2,740,dither=1); put("JAW_T",t); put("JAW_M",screens(m)); [c.bg(2+k,P[k]) for k in range(6)]
    b=np.zeros((224,256),np.uint8); b[30:209,40:216]=1; b[30:32,40:216]=2; b[207:209,40:216]=2; tl=[np.zeros((8,8),np.uint8)]; mp=np.zeros((28,32),int); seen={tl[0].tobytes():0}
    for y in range(28):
        for x in range(32): q=b[y*8:y*8+8,x*8:x*8+8]; k=seen.setdefault(q.tobytes(),len(tl)); k==len(tl) and tl.append(q); mp[y,x]=k|1<<10
    put("PANEL_T",b"".join(planes(t,4) for t in tl)); put("PANEL_M",screens(mp)); c.bg(1,[(26,10,18),ROSE])
    L=[middle_(34,1,"YOU HAVE BEEN MEASURED"),(52,49,2,1,"SCENE"),(108,49,2,1,"GAME FPS"),(170,49,2,1,"LOWEST")]+[(52,63+k*16,0,0,n) for k,n in enumerate(("FLIGHT","RACE","CROWD","BATTLE"))]+[middle_(127,1,"THAT IS ALL OF YOU."),(52,143,2,1,"FULL SPEED"),(162,143,2,1,"SECONDS"),(52,159,2,1,"YOUR SPEED"),(158,159,1,1,"/ SECONDS"),(52,175,2,1,"SAME RUN CHECK"),middle_(187,2,"PURMARK EMULATION BENCHMARKS",1),middle_(196,2,"SUPER NINTENDO, VERSION 4",1)]
    t,m=page(L,False); put("RW_T",t); put("RW_M",screens(m)); c.put(0,[(72,16,26)]); put("RESULT_P",c.b)

DO=[flight,race,crowd,battle]
for k,f in enumerate(DO):
    if str(k) in WANT: say(f.__name__.upper()); SCENES[k]=f()
say("pages"); TV=title(); result()
say("lists"); t_scene=[0]*64; t_heads=[0]*256
for k,s in SCENES.items(): # these need banks that follow each other
    if s.ground: s.ground.prepare(None,s.gpal)
allp=list(Ground.mine)
for k,s in SCENES.items(): q=s.fig.build(None,s.pals,k); allp+=q; print(f"  scene {k}: {sum(p.i.size for p in q)//1000} thousand points of figures")
print(f"  ground {sum(p.i.size for p in Ground.mine)//1000} thousand")
for p in sorted(allp,key=lambda p:-p.i.shape[0]*1000-p.i.shape[1]): p.at=atlas.add(p.i)
Ground.enter(None,atlas)
for k,s in SCENES.items():
    pass
for k,s in SCENES.items():
    if s.ground: t_scene[k*8+2],t_scene[k*8+7]=s.ground.build(getattr(s,"raw",None))
W_["t_seat"]=[0 if v==0 else (Ground.num[id(v[0])]+1)|v[1]<<8 for v in SEATS]
Ground.close()
for k,s in SCENES.items():
    eb,h=s.fig.build(atlas,s.pals,k); assert len(h)<=16; ps=k*8; t_scene[ps]=eb; t_scene[ps+1]=len(h); t_heads[ps*4:ps*4+len(h)]=h
    b,a=place(b"".join(s.dots) or b"\0"); t_scene[ps+3]=b; t_scene[ps+4]=a
    v=b"".join(np.array(v+[v[-1]]*(640-len(v)),dtype="<i2").tobytes() for v in s.vals) or b"\0"; b,a=place(v); t_scene[ps+5]=b; t_scene[ps+6]=a
v=b"".join(np.array(v,dtype="<i2").tobytes() for v in TV); b,a=place(v); t_scene[32+5]=b; t_scene[32+6]=a
atlas.close()

# ---- sound: the song in pieces for every picture of the television, and the effects
say("sound"); RATE=22116.4
import wave
w=wave.open("music.wav"); x=np.frombuffer(w.readframes(w.getnframes()),"<i2").reshape(-1,2).astype(np.float64).mean(1)
def resample(x,a,b,cut=.46): # with a window of 32 points
    n=int(len(x)*b/a); t=np.arange(n)*a/b; k=np.floor(t).astype(int); o=np.zeros(n); f=min(1,b/a)*cut*2
    for d in range(-24,25): i=k+d; u=t-i; o+=np.where((i>=0)&(i<len(x)),x[np.clip(i,0,len(x)-1)],0)*np.sinc(u*f)*f*np.where(abs(u)<24.5,.5+.5*np.cos(np.pi*u/24.5),0)
    return o
LEAD=20; RING=40
if not (os.environ.get("QUICK") and os.path.exists("build/music.brr")):
    y=resample(x,44100,RATE); y=np.append(y,np.zeros(368*3000))[:368*3000]; y=y+.75*(y-np.append(0,y[:-1])) # the sound chip makes high notes softer
    pk=np.abs(y).max(); y*=min(1.0,30000/pk); y.round().clip(-32768,32767).astype("<i2").tofile("build/music.s16")
    subprocess.run(["gcc","-O2","-w","-o","build/brr","brr.c"],check=True); subprocess.run(["build/brr","build/music.s16","build/music.brr",str(23*RING)],check=True)
B=open("build/music.brr","rb").read(); N=len(B)//207; print("  pictures of music",N)
FX=[("meow",16000,.8),("mew2",16000,.7),("growl",16000,.6),("giggle",16000,.6)]; dirs=[]; blob=b""; FXAT=0x3000
for k,(n,r,g) in enumerate(FX):
    v=np.frombuffer(open(f"snd/{n}.raw","rb").read(),"i1").astype(float)*200*g; v=resample(v,r,11025)[:11025]; v[-400:]*=np.linspace(1,0,400); v=np.append(np.zeros(16),v); v.round().clip(-32768,32767).astype("<i2").tofile("build/fx.s16"); subprocess.run(["build/brr","build/fx.s16","build/fx.brr","0"],check=True); dirs.append(FXAT+len(blob)); blob+=open("build/fx.brr","rb").read()
import spc
drv=spc.driver(dirs,B[:207*LEAD],LEAD,RING); put("DRIVER",drv); put("EFFECTS",blob)
MB=[]; PER=118; silent=bytes([2]+[0]*8)*23
for f in range(LEAD,N+RING+5):
    d=B[f*207:f*207+207] if f<N else bytes((b|(3 if (f%RING==RING-1 and i==22*9) else 0)) if i%9==0 else b for i,b in enumerate(silent)); o=bytearray()
    for k in range(69): o+=bytes([3*k+1])+d[3*k:3*k+3]
    MB.append(bytes(o))
first=len(banks)+1
for k in range(0,len(MB),PER): bank(b"".join(MB[k:k+PER]))
head+=[f"#define MUSIC_BANK {first}",f"#define MUSIC_N {len(MB)}",f"#define LEAD {LEAD}",f"#define RING {RING}",f"#define FXAT {FXAT}"]

# ---- tables and the program of the Super FX chip
say("program"); W={}
W["t_mod3"]=[k%3 for k in range(660)]; W["t_par"]=[k//3&1 for k in range(660)]; W["t_scene"]=t_scene; W["t_heads"]=[(v+32768)%65536-32768 for v in t_heads]
W.update(W_); W["t_gs"]=[]; W["t_gd"]=[]; W["t_gn"]=[]; W["t_si"]=[0]*32; W["t_tb"]=[0]*8
for k,sc in SCENES.items():
    for j in range(4):
        W["t_si"][k*8+j]=len(W["t_gs"])
        if j<3 and hasattr(sc,"send"): W["t_gs"]+=[p[0] for p in sc.send[j]]; W["t_gd"]+=[p[1] for p in sc.send[j]]; W["t_gn"]+=[p[2] for p in sc.send[j]]; assert len(sc.send[j])<=13,[len(v) for v in sc.send]
    W["t_tb"][k]=getattr(sc,"tiles",0)*16
W.setdefault("t_iz",[0]); W.setdefault("t_ray",[0]); W.setdefault("t_deck",[0]); W.setdefault("t_beam",[0]); cyc=lambda k:getattr(SCENES.get(k),"cyc",(0,0))
OBJFIX=0x7E00; con=dict(CY_B=cyc(1)[0],CY_A=cyc(1)[1],FI_B=cyc(3)[0],FI_A=cyc(3)[1],FI_C=0x8000+getattr(SCENES.get(3),'cycat',0),HB=0x780,LST=0x200,A_gr=0x1800,SP_DOT=(256+224)|0x3000|7<<9)
arrays={"mw":(0,"w"),"mb":(0,"b"),"hp":(0x1900,"b")}
for n in W: arrays[n]=(n,"W")
g=gsu.Gsl(arrays,con,2); g.V["fr"]=0
for n in "srp srn srk srm sw obj objend half out snd c1 c2 rp ra rv nr nd dp dv ds db dn wa wn pb pa pv pu zx zy zw zh aret ng gi gp jl jp due evb dt pn attr scl bk cn keep4 mo jret gret fb fa fnn fy sb_ sa_ scb h1 h2 h3 lt ix iy in_ ik ih sx_ sd_ sy hs rr eyes".split(): g.var(n)
fast=open("gfx.gsu").read(); src=open("scenes.gsl").read(); com=g.compile(src,{"oam":[],"reg":["ra","rv"],"dma":[],"wipe":[],"peek":[],"act":[],"jobs":[],"gnd":[],"dots":[],"hlin":[],"item":[],"seat":[],"hops":[],"nextb":[],"nextw":[]})
open('build/vars.txt','w').write(repr(dict(g.V))); syms=dict(g.V); syms.update(con); syms.update(T_BANK=1,OBJV=0x6000,MIRROR=0x6000)
tab=b""
for n,v in W.items(): syms[n]=0x8000+len(tab); tab+=b"".join(w16(x).to_bytes(2,"little") for x in v)
entry=[f.name for f in __import__("ast").parse(src).body if f.name.startswith("main_")]
code,L=gsu.assemble(fast+"\n"+com,0x8000+len(tab),syms); print("  tables",len(tab),"program",len(code)); assert len(tab)+len(code)<=32768; banks[0][:]=tab+code; open("build/gsu.lst","w").write("\n".join(f"{v:04x} {k}" for k,v in sorted(L.items(),key=lambda t:t[1]) if isinstance(v,int)))
for e in entry: head.append(f"#define {e.upper()} {L[e]}")
for n in "fr snd c1 c2 out scb".split(): head.append(f"#define V_{n} {g.V[n]}")
head.append(f"#define OBJFIX {OBJFIX}"); open("assets.h","w").write("/* made by gen.py */\n"+"\n".join(head)+"\n")
say("banks",len(banks)+1); assert len(banks)<=63; open("assets.bin","wb").write(b"".join(bytes(b).ljust(32768,b"\0") for b in banks).ljust(63*32768,b"\0"))
