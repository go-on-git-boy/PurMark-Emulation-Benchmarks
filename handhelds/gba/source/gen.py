# gen.py CUTDIR : turns what dcut/cut.sh cut out of the Dreamcast benchmark into pictures for the Game Boy Advance and calculates the tables: build/assets.h, build/assets.s
import math,random,re,sys,subprocess,os,functools
from multiprocessing import Pool
import numpy as np
from PIL import Image
CUT=sys.argv[1]; os.makedirs("build",exist_ok=True); HEAD=[]; ASM=[]; OFF=(10,10,8,16) # how many of the 180 lines are above the picture, for each scene; the console shows 160
def blob(n,b,t="u32"):
    b=bytes(b); b+=bytes(-len(b)%4); open(f"build/{n}.bin","wb").write(b); HEAD.append(f"extern const {t} {n}[{len(b)//int(t[1:])*8}];"); ASM.append(f"\t.align 2\n\t.global {n}\n{n}:\t.incbin \"build/{n}.bin\"")
def arr(n,t,v): blob(n,np.asarray(list(v)).astype({"u8":"u1","s8":"i1","u16":"<u2","s16":"<i2","u32":"<u4","s32":"<i4"}[t]).tobytes(),t)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def hexs(s): return [rgb(x) for x in s.split()]
def col(p): p=np.clip(np.asarray(p)+4,0,255).astype(int)>>3; return (p[...,0]|p[...,1]<<5|p[...,2]<<10).astype("<u2").tobytes()
def say(*a): print(*a,file=sys.stderr,flush=True)
CLEAR=[(0,0,0)]
def near(px,pal): d=((px[:,None,:].astype(np.float32)-np.asarray(pal,np.float32)[None])**2*np.float32([3,5,2])).sum(-1); return d.argmin(1),d.min(1)
def fit(px,n=15,keep=()): # the best n colours
    px=px.reshape(-1,3); k=n-len(keep); u=len(np.unique(px,axis=0))
    q=Image.fromarray(px.reshape(1,-1,3).astype(np.uint8)).quantize(max(2,min(k,256)),Image.MEDIANCUT if n<200 else Image.MAXCOVERAGE); p=np.float32(q.getpalette()[:3*k]+[0]*(3*k))[:3*k].reshape(-1,3); s=px[::max(1,len(px)//20000)]
    for _ in range(8):
        full=np.vstack([p,np.float32(list(keep)).reshape(-1,3)]); i,_d=near(s,full)
        for j in range(k):
            m=i==j
            if m.any(): p[j]=s[m].mean(0)
    return [tuple(int(v) for v in c) for c in np.vstack([p,np.float32(list(keep)).reshape(-1,3)])]
def solid(*l): return np.concatenate([np.asarray(i)[np.asarray(i)[...,3]>127][:,:3] for i in l])
def nums(im,pal): a=np.asarray(im); i,_=near(a[...,:3].reshape(-1,3),pal); return np.where(a[...,3]>127,i.reshape(a.shape[:2])+1,0).astype(np.uint8)
def tile4(a): return (a[:,0::2]|a[:,1::2]<<4).astype(np.uint8).tobytes()
def tiles(a): h,w=a.shape; return b"".join(tile4(a[y:y+8,x:x+8]) for y in range(0,h,8) for x in range(0,w,8))
def tiles8(a): h,w=a.shape; return b"".join(a[y:y+8,x:x+8].astype(np.uint8).tobytes() for y in range(0,h,8) for x in range(0,w,8))

def grade(stops,n): x=np.linspace(0,1,n); return np.stack([np.interp(x,[s[0] for s in stops],[s[1][i] for s in stops]) for i in range(3)],1)
def cut(p,n): return np.memmap(f"{CUT}/{p}/{n}.rgba","u1","r").reshape(-1,180,320,4)
def small(a,h): # a square picture h points high
    im=Image.fromarray(a); b=im.getbbox(); im=im.crop(b); f=np.asarray(im).astype(np.float32); f[...,:3]*=f[...,3:]/255; p=np.stack([np.asarray(Image.fromarray(f[...,k]).resize((h,h),Image.BOX)) for k in range(4)],-1); p[...,:3]/=np.maximum(p[...,3:],1)/255; return p
def pals(d):
    r=np.zeros((16,16,3))
    for k,p in d.items(): r[k,:len(p)]=p
    return col(r)
BAYER=np.float32([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
# ---- figures: one picture of a figure is a few rectangles of tiles, with its own colours for every `block` pictures
SHAPES={(8,8):(0,0),(16,16):(0,1),(32,32):(0,2),(64,64):(0,3),(16,8):(1,0),(32,8):(1,1),(32,16):(1,2),(64,32):(1,3),(8,16):(2,0),(8,32):(2,1),(16,32):(2,2),(32,64):(2,3)}
def pieces(m): # m: which 8 by 8 places have something in them
    H,W=m.shape; M=np.zeros((H+8,W+8),bool); M[:H,:W]=m
    @functools.lru_cache(None)
    def best(x,y,w,h):
        if x>=W or y>=H or not M[y:y+h,x:x+w].any(): return 0,()
        o=(w*h+1.6,((x,y,w,h),)) if (w*8,h*8) in SHAPES else (1e9,())
        for a,b in (((x,y,w//2,h),(x+w//2,y,w//2,h)) if w>1 else 0,((x,y,w,h//2),(x,y+h//2,w,h//2)) if h>1 else 0) if w>1 and h>1 else ((((x,y,w//2,h),(x+w//2,y,w//2,h)),) if w>1 else (((x,y,w,h//2),(x,y+h//2,w,h//2)),) if h>1 else ()):
            p,q=best(*a),best(*b)
            if p[0]+q[0]<o[0]: o=(p[0]+q[0],p[1]+q[1])
        return o
    c,l=0,()
    for y in range(0,H,8):
        for x in range(0,W,8): p=best(x,y,8,8); c+=p[0]; l+=p[1]
    return l
class Figures: # 8 bits a point: all figures of a scene share 191 colours
    def __init__(s,part): s.part=part; s.t=[]; s.nt=0; s.p=[]; s.cel=[]; s.fig=[]; s.at=0; s.l=[]; s.path=np.fromfile(f"{CUT}/{part}/path.s16","<i2").reshape(600,48,3)
    def add(s,name,anchor,first,every,prio=2): s.l.append((name,anchor,first,every,prio)); a=cut(s.part,name); s.at+=2*s.make(s.l[-1],None)
    def make(s,f,P):
        name,anchor,first,every,prio=f; a=cut(s.part,name)[:,OFF[s.part]:OFF[s.part]+160]; n=len(a); most=mp=0; cel0=len(s.cel)
        for k in range(n):
            f=np.asarray(a[k]); on=f[...,3]>127; on[:,:28]=0; on[:,292:]=0
            if not on.any(): 
                if P: s.cel.append((0,0,0,0))
                continue
            ys=np.where(on.any(1))[0]; xs=np.where(on.any(0))[0]; y0,x0=ys[0],xs[0]; H=(ys[-1]-y0+8)//8; W=(xs[-1]-x0+8)//8; o=np.zeros((H*8,W*8),bool); q=on[y0:y0+H*8,x0:x0+W*8]; o[:q.shape[0],:q.shape[1]]=q; l=pieces(o.reshape(H,8,W,8).any((1,3))); nt=sum(w*h for _,_,w,h in l); most=max(most,nt); mp=max(mp,len(l))
            if not P: continue
            c=f[y0:y0+H*8,x0:x0+W*8]; I=np.zeros((H*8+64,W*8+64),np.uint8); v=np.zeros(c.shape[:2],np.uint8); v[q]=near(c[q][:,:3],P)[0]+1; I[:v.shape[0],:v.shape[1]]=v; p0=len(s.p); t0=s.nt; t=0
            for x,y,w,h in l: sh,si=SHAPES[w*8,h*8]; s.p+=[int(x0)-40+x*8,int(y0)+y*8,sh<<14|si<<12|h*8,t*2]; s.t.append(tiles8(I[y*8:(y+h)*8,x*8:(x+w)*8])); t+=w*h
            s.nt+=nt; s.cel.append((t0*64,nt*2,len(l),p0))
        if P: s.fig.append((first,every,n,s.at,0,0,anchor,cel0,prio)); say(f"  {s.part} {name}: {n} pictures, up to {most} tiles, {mp} pieces, at {s.at}")
        return most
    def done(s,anchors):
        S=[]; end=s.at
        for f in s.l:
            a=cut(s.part,f[0])[:,OFF[s.part]:OFF[s.part]+160]; q=np.concatenate([b[b[...,3]>127][:,:3] for b in a[::max(1,len(a)//14)]]); 
            if len(q): S.append(q[::max(1,len(q)//2600)])
        s.P=fit(np.concatenate(S),191); s.at=0
        for f in s.l: s.at+=2*s.make(f,s.P)
        n=f"f{s.part}"; blob(n+"_t",b"".join(s.t)); arr(n+"_p","s16",s.p); arr(n+"_cel","u32",[v for t,nt,k,p in s.cel for v in (t,nt|k<<16,p,0)]); arr(n+"_fig","s16",[v for f in s.fig for v in f[:9]+(0,)*3]); say(s.part,"figures end at tile",s.at,"bytes",s.nt*64)
        arr(f"path{s.part}","s16",[v for k in range(600) for q in anchors for v in (s.path[k,q,0],s.path[k,q,1]-OFF[s.part]*16)]); HEAD.append(f"#define PATH{s.part} {len(anchors)}")
        c=np.fromfile(f"{CUT}/{s.part}/cam.f32","<f4").reshape(-1,3,4).copy(); c[:,1]-=c[:,2]*OFF[s.part]; q=np.float64(c); q[:,:2]*=64; q[:,2]*=4096; arr(f"cam{s.part}","s32",np.round(q).reshape(-1))
    def colours(s,d): r=bytearray(pals(d)); p=col(np.array(CLEAR+s.P)); r[:len(p)]=p; blob(f"obj{s.part}",r)
# ---- layers that change every few steps: tiles and map, with colours that stay
def cells(a): h,w=a.shape[0]//8,a.shape[1]//8; return a.reshape(h,8,w,8,-1).swapaxes(1,2).reshape(h*w,64,-1)
def plates(name,frames,npal,first,base,limit,wide,row0,rows,clear,dither=5.,thr=127):
    F=[cells(f) for f in frames[::max(1,len(frames)//10)]]; t=np.concatenate(F); r=np.random.RandomState(1); on=t[...,3]>thr
    t=t[on.sum(1)>(20 if clear else 0)]; t=t[r.permutation(len(t))[:2400]]; on=t[...,3:]>thr; x=t[...,:3].astype(np.float32); k=np.maximum(on.sum(1),1); m=(x*on).sum(1)/k; f=np.concatenate([m,np.sqrt(((x-m[:,None])**2*on).sum(1)/k)*.7],1); c=f[r.choice(len(f),npal,False)]
    for _ in range(15): A=((f[:,None]-c[None])**2).sum(-1).argmin(1); c=np.stack([f[A==k].mean(0) if (A==k).any() else f[r.randint(len(f))] for k in range(npal)])
    for _ in range(4): P=[fit(x[A==k][on[A==k][...,0]]) if (A==k).any() else [(0,0,0)]*15 for k in range(npal)]; E=np.stack([(near(x.reshape(-1,3),p)[1].reshape(-1,64)*on[...,0]).sum(1) for p in P],1); A=E.argmin(1)
    B=(np.tile(BAYER,(2,2)).reshape(64,1)*dither).astype(np.float32); T=b""; M=b""; I=[]; most=0
    for f in frames:
        t=cells(f); on=t[...,3]>thr; x=t[...,:3].astype(np.float32); hit=np.where(on.any(1))[0]; X=np.clip(x[hit]+B,0,255).reshape(-1,3); N=[near(X,p) for p in P]; E=np.stack([(d.reshape(-1,64)*on[hit]).sum(1) for _,d in N],1); A=E.argmin(1); D={bytes(32):base}; tt=[bytes(32)]; m=np.full(len(t),base,int)
        for j,h in enumerate(hit):
            v=np.where(on[h],N[A[j]][0][j*64:j*64+64]+1,0).reshape(8,8).astype(np.uint8); b=tile4(v)
            if b not in D:
                g=tile4(v[:,::-1])
                if g in D: m[h]=D[g]|0x400|(first+A[j])<<12; continue
                D[b]=base+len(tt); tt.append(b)
            m[h]=D[b]|(first+A[j])<<12
        most=max(most,len(tt)); m=m.reshape(-1,wide); m=np.concatenate([m[:,s:s+32] if m[:,s:s+32].shape[1]==32 else np.pad(m[:,s:s+32],((0,0),(0,32-m[:,s:s+32].shape[1])),constant_values=base) for s in range(0,wide,32)]); I+=[len(T),len(tt),len(M),0]; T+=b"".join(tt); M+=m.astype("<u2").tobytes()
    say(f"  layer {name}: {len(frames)} pictures, up to {most} of {limit} tiles, {len(T)+len(M)} bytes"); assert most<=limit; blob(name+"_t",T); blob(name+"_m",M,"u16"); arr(name+"_i","u32",I); return {first+k:CLEAR+p for k,p in enumerate(P)}
def full(a,part,x0=32,w=256): # a backdrop: what the master leaves empty beside the screen gets the colour of the edge
    o=[]
    for f in a:
        f=np.array(f[OFF[part]:OFF[part]+168]); f=np.concatenate([f,np.repeat(f[-1:],168-len(f),0)]) if len(f)<168 else f; l=f[:,41:42].copy(); r=f[:,278:279].copy(); e=f[...,3]<250; k=np.arange(320)[None]; f=np.where((e&(k<160))[...,None],l,np.where((e&(k>=160))[...,None],r,f)); f[...,3]=255; o.append(f[:,x0:x0+w])
    return o
def part(a,p,y0,y1): return [np.concatenate([f[OFF[p]+y0:OFF[p]+y1],np.repeat(f[-1:],max(0,OFF[p]+y1-180),0)]) for f in a]
HUD=CLEAR+hexs("f0e4c8 1a0a12 ffd040 fff0c0 ffc890 e89060 a05848")
# ---- the skies: clouds calculated live. 13 rows of tiles, 8 palettes; each goes from dark to light around the colour of that height
def sky(n,first,g,top,bottom,amount):
    P={}
    for k in range(8):
        v=top+(bottom-top)*(k+.5)/8; P[first+k]=CLEAR+[tuple(np.clip(np.float32([np.interp(np.clip(v+(i-6.6)*(bottom-top)/30,0,1),[0,.55,1],[c[j] for c in g]) for j in range(3)])*255*(1+(i-5.5)*amount/7*0),0,255)) for i in range(15)]
    return P
def tongue(): t=np.fromfile(f"{CUT}/tongue.rgb","u1").reshape(256,256,3); return t
def noises():
    nz=random.Random(4); NO=[]
    for k in range(2):
        l=[(nz.randrange(-m_//2,m_//2+1),nz.randrange(-m_,m_+1),nz.uniform(0,6),1/m_**.8) for m_ in (1,2,2,3,3,4,5,6,8,10,13,16)]; f=[[sum(math.sin((x*a_+y_*b)*2*math.pi/64+c)*g_ for a_,b,c,g_ in l) for x in range(64)] for y_ in range(64)]; lo_=min(map(min,f)); hi_=max(map(max,f))
        for r_ in f: NO+=[int((c-lo_)/(hi_-lo_)*57.99) for c in r_]
    blob("noise_t",bytes(NO))
def ground(levels,w,h,shade=None): # the leather in several steps of softness, 8 bits a point
    t=tongue(); L=[]
    for k in range(levels):
        im=Image.fromarray(np.tile(t,(3,3,1))); s=1<<k; im=im.resize((w*3//s,h*3//s),Image.BOX).resize((w*3,h*3),Image.BICUBIC); L.append(np.asarray(im)[h:2*h,w:2*w].astype(np.float32))
    a=np.concatenate(L); return a if shade is None else a*shade
def flight():
    F=Figures(0); 
    for i in range(6): F.add(f"h{i}",i,i,6,1)
    F.add("screen",6,3,6)
    # loudspeakers: three turns, eight sizes, three colours of haze
    T=np.fromfile(f"{CUT}/things.rgba","u1").reshape(-1,180,320,4); SZ=(6,8,11,14,19,24,30,40); BX=(8,8,16,16,32,32,32,64); px=np.concatenate([small(T[k],40)[...,:3][small(T[k],40)[...,3]>127] for k in (0,2,4)]); P=fit(px.astype(np.uint8)); t=b""; at=[]
    for k in (0,2,4):
        for s,b_ in zip(SZ,BX): q=small(T[k],s); i,_=near(q[...,:3].reshape(-1,3),P); z=np.zeros((b_,b_),np.uint8); z[b_-s:,(b_-s)//2:(b_-s)//2+s]=np.where(q[...,3]>110,i.reshape(s,s)+1,0); at.append(F.at+len(t)//32); t+=tiles(z)
    blob("amps_t",t); HEAD.append(f"#define AMPS {F.at}"); arr("amps_at","u16",at); F.at+=len(t)//32
    hz=np.float32(rgb("c87058")); PA=12; pd={}
    for k,h in enumerate((.02,.22,.45)): pd[PA+k]=CLEAR+[tuple(np.float32(c)*(1-h)+hz*h) for c in P]
    F.done(range(8)); F.colours({**pd,15:HUD}); HEAD.append(f"#define AMPS_PAL {PA}")
    def hsh(x,y): h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
    W=[]
    for k in range(26):
        for i in range(13):
            x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10; W+=[round(x*64),round(wz*64),round((3+hsh(i+60,k)*2.6)*64),int(max(0,min(2,(hsh(i,k+50)-.5)*.17/.056+1.5))),round((.85+hsh(i+7,k)*.5)*256),int(hsh(i+90,k)*256),round((2.6*math.sin((x*.0143+.159)*6.2832)*math.cos(wz*.0127*6.2832)+1.2*math.sin((x*.0334+wz*.0207)*6.2832))*256)]
    arr("world","s16",W); a=cut(0,"far"); fp=plates("far",[f[:128] for f in part(a,0,0,128)],1,1,0,832,40,0,16,True,0,60)
    G=((.165,.047,.18),(.63,.235,.314),(.91,.63,.41)); sk=sky("",2,G,.08+OFF[0]/180*.84,.08+118/180*.84*.93,.2)
    g=ground(4,64,64); lit=np.float32((1.0,.80,.86)); g=g*lit*.80; P=fit(g.reshape(-1,3).astype(np.uint8),60); i,_=near(g.reshape(-1,3),P); blob("land_t",tiles8((i+176).reshape(256,64))); f=np.zeros((256,3))
    for k,p in {**fp,**sk}.items(): f[k*16:k*16+len(p)]=p
    f[176:236]=P; blob("pal0",col(f)); arr("haze0","u16",np.frombuffer(col(hz[None]*np.linspace(0,1,33)[:,None]),"<u2")); return HEAD,ASM
def cx_(z): return 7*math.sin(z*.00557*2*math.pi)+z*z*.0011
def cy_(z): return 1.4*math.sin(z*.0119*2*math.pi)
def race():
    F=Figures(1); 
    for i in range(6): F.add(f"t{i}",i,i%3,3,1)
    F.add("screen",6,5,12,3); F.add("gate",7,11,12); F.done(range(8)); F.colours(({15:HUD,14:CLEAR+[tuple(c) for c in grade([(0,(0,0,0)),(1,(46,33,35))],15)]}))
    a=[cut(1,f"teeth{k}")[0] for k in range(20)]; tp=plates("teeth",part(a,1,32,160),3,1,0,832,40,4,16,True,3.)
    G=((.08,.03,.094),(.353,.11,.267),(.94,.44,.376)); sk=sky("",4,G,.08+OFF[1]/180*.84,.08+118/180*.84,.25)
    # the road for every line: where its sides are, how deep it is
    c=np.fromfile(f"{CUT}/1/cam.f32","<f4").reshape(-1,3,4)[0].astype(float); c[1]-=c[2]*OFF[1]
    def at(x,y,z): v=c@np.array([x,y,z,1.]); return v[0]/v[2],v[1]/v[2],v[2]
    Z=[-12.9+k*.05 for k in range(2400)]; cen=[(at(cx_(z),cy_(z)+1.2,z),z) for z in Z]; eL=[at(cx_(z)-7.5,cy_(z)-.6,z) for z in Z]; eR=[at(cx_(z)+7.5,cy_(z)-.6,z) for z in Z]
    def first(l,y): # the nearest place that is seen on line y
        for k,p in enumerate(l):
            if p[2]>.6 and p[1]<=y: return k
        return None
    R=[]; top=None
    for y in range(160):
        k=first([p for p,_ in cen],y+.5); kl=first(eL,y+.5); kr=first(eR,y+.5)
        if k is None: R+=[0]*8; continue
        if top is None: top=y
        p,z=cen[k]; kl=k if kl is None else kl; kr=k if kr is None else kr; xl,xr=eL[kl][0],eR[kr][0]; w=xr-xl; d=p[2]; R+=[round(xl*16),round(xr*16),round(256*256/w),round((z+14)*64/14*256/4)&0x7fff,round(144/((eL[kl][2]+eR[kr][2])/2)*64),max(0,min(16,round((d-40)/110*16))),round(z/1.4*.525*256*4)&1023,0]
    arr("road","s16",R); HEAD.append(f"#define ROAD_TOP {top}"); say("road from line",top)
    x=np.arange(128)/128*2; sh=np.ones(128); u=np.minimum(np.arange(128),128-np.arange(128)); sh*=1-.15*np.exp(-(u/12.)**2); lit=np.float32((1.,.80,.82))*.92
    g=ground(2,128,64,sh[None,:,None]*lit); P=fit(g.reshape(-1,3).astype(np.uint8),60); i,_=near(g.reshape(-1,3),P); i=(i+192).reshape(128,128); blob("road_t",tiles8(i)); f=np.zeros((256,3))
    C=np.fromfile(f"{CUT}/1/cam.f32","<f4").reshape(-1,3,4).astype(float); pu=[]; z0=(-4.6,1) # the exhaust of the two nearest cars: x, y, size for five puffs each
    for s in range(600):
        T=s/60; m=C[s]
        for i in range(2):
            z=z0[i]+math.sin((T*.07+i*.23)*2*math.pi)*2; X=F.path[s,i,0]/16; d=max(.5,m[2]@np.array([0,3,z,1.])); xw=(X*d-m[0,1]*3-m[0,2]*z-m[0,3])/m[0,0]; l=xw-cx_(z)
            for k in range(5): a=(T*1.7+k*.2+i*.1)%1; cz=z-1.6-a*3.4; v=m@np.array([cx_(cz)+l,1.5+a*.9+cy_(cz),cz,1.]); pu+=[0,0,0] if v[2]<1 else [round(max(-999,min(999,v[0]/v[2]))),round(max(-999,min(999,v[1]/v[2]-OFF[1]))),round((1-a)*4)<<8|round(min(99,(.3+a*.8)*2*144/v[2]))]
    arr("puffs","s16",pu)
    for k,p in {**tp,**sk}.items(): f[k*16:k*16+len(p)]=p
    f[192:252]=P; blob("pal1",col(f)); arr("haze1","u16",np.frombuffer(col(np.float32(rgb("c85060"))[None]*np.linspace(0,1,33)[:,None]),"<u2")); return HEAD,ASM
def crowd_f():
    F=Figures(2); F.add("com",0,1,4); F.add("laugh",1,180,5); F.done((0,1,11)); F.colours({15:HUD}); return HEAD,ASM
def crowd_b():
    p=plates("room",full(cut(2,"room"),2),7,1,0,680,32,0,21,False,8.); q=plates("cats",part(cut(2,"cats"),2,96,168),5,8,0,832,40,12,9,True,3.); m=CLEAR+[tuple(c) for c in grade([(0,(70,60,84)),(1,(168,144,184))],15)]; blob("pal2",pals({0:CLEAR,**p,**q,13:m})); return HEAD,ASM
def battle_f():
    F=Figures(3)
    for i in range(7): F.add(f"k{i}",i,i%6,6,1)
    for i in range(4): F.add(f"p{i}",7+i,i,4)
    F.done(range(45)); F.colours({15:HUD}); arr("loose","u8",[int(F.path[k,20+i*3,2]>300) for k in range(600) for i in range(7)]); return HEAD,ASM
def battle_b():
    p=plates("back",full(cut(3,"back"),3),11,1,0,680,32,0,21,False,8.); q=plates("pit",part(cut(3,"pit"),3,128,168),2,12,256,256,40,16,5,True,3.); fire=CLEAR+[tuple(c) for c in grade([(0,(24,0,0)),(.35,(150,30,6)),(.65,(230,120,20)),(1,(255,230,110))],15)]; blob("pal3",pals({0:CLEAR,**p,**q,14:CLEAR+hexs("6c6474 c0b8c4 a87010 ffd040 6c6474"),15:fire})); return HEAD,ASM
def pages():
    F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py","thin"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]; F=[r for r in F if len(r)==12]; assert len(F)==64; blob("letters",bytes(v for f in F for v in f[2:10]),"u8")
    def write(px,x,y,t,c,fat=0,step=6):
        for q,cc in ((1,(0,0,0)),(0,rgb(c))):
            for k,ch in enumerate(t):
                for j in range(8):
                    for i in range(6):
                        if F[ord(ch)-32][2+j]>>i&1:
                            for e in range(fat+1): px[y+j+q,x+k*step+i+q+e]=cc
    mid=lambda t,s=6:(240-len(t)*s)//2
    a=np.fromfile(f"{CUT}/page4.rgba","u1").reshape(180,320,4); im=Image.fromarray(a[:,40:280,:3]); # the page has its words above and below the cat: all 180 lines, a little lower
    im=im.resize((240,160),Image.LANCZOS); T=np.asarray(im).copy(); T[20:44]=np.where((np.arange(20,44)>27)[:,None,None],T[20:44,2:3],T[20:44])
    write(T,mid("EMULATION BENCHMARKS",7),28,"EMULATION BENCHMARKS","f0e4c8",0,7); write(T,mid("GAME BOY ADVANCE",7),134,"GAME BOY ADVANCE","f0e4c8",1,7); write(T,mid("YOU ARE BEING MEASURED"),146,"YOU ARE BEING MEASURED","e0708c"); write(T,4,151-3,"VER 4","b8a8b0")
    P=fit(T.reshape(-1,3),255,hexs("f0e4c8 e0708c b8a8b0 000000")); i,_=near(np.clip(T.astype(np.float32)+np.tile(BAYER,(40,60))[...,None]*3,0,255).reshape(-1,3),P); blob("title_p",(i+1).astype(np.uint8).tobytes()); blob("title_c",col(np.array(CLEAR+P)))
    a=np.fromfile(f"{CUT}/page5.rgba","u1").reshape(180,320,4).copy(); f=np.asarray(Image.fromarray(a[:,40:280,:3]).resize((240,160),Image.LANCZOS)).copy(); f=np.concatenate([f,np.full((160,240,1),255,np.uint8)],2); f[14:148,37:203]=(224,112,140,255); f[15:147,37:203]=(26,10,18,255); f=np.concatenate([f,f[:,:16]],1); p=plates("mouth",[f],10,1,1,511,32,0,20,False,8.); p[11]=CLEAR+hexs("f0e4c8 ffd040 b8a8b0 e0708c c8d048 ff6050"); blob("pal_page",pals(p)); return HEAD,ASM
def numbers():
    sn=lambda a,n,k: round(k*math.sin(a*2*math.pi/n)); noises()
    arr("fine","s16",[sn(a,1024,16384) for a in range(1280)]); arr("inverse","u32",[min(1<<20,round((1<<20)/max(i,1))) for i in range(4096)]); arr("push_","u16",[min(65535,round(.0015*(1<<20)/(i/32+.4))) for i in range(1024)])
    return HEAD,ASM
def song():
    # ---- the music: 448 values for each of 60 pictures a second, 8 bits, left and right apart. What gets lost by the 8 bits goes on to the next value
    RATE=26880; SEC=46.2; x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","music.wav","-t",str(SEC),"-af",f"aresample={RATE}:filter_size=64:cutoff=0.95","-f","f32le","-ac","2","-"],stdout=-1,check=True).stdout,"<f4").reshape(-1,2)[:int(SEC*RATE)]
    g=min(263.515,121/np.abs(x).max()); print("music louder by %.2f"%g,file=sys.stderr); y_=x*g; o=np.zeros(y_.shape,np.int8)
    for c in range(2):
        e=0.; v=y_[:,c].tolist(); r=[0]*len(v)
        for i,a_ in enumerate(v): w=a_-e; k=round(w); e=(k-w)*.8; r[i]=k
        o[:,c]=np.clip(r,-128,127)
    blob("music_l",o[:,0].tobytes()+bytes(1024)); blob("music_r",o[:,1].tobytes()+bytes(1024))
    return HEAD,ASM
def run(f):
    HEAD.clear(); ASM.clear(); h,a=globals()[f](); return list(h),list(a)
if __name__=="__main__":
    only=sys.argv[2:]; J=["battle_b","crowd_b","flight","battle_f","race","crowd_f","pages","song","numbers"]; import pickle
    with Pool(4) as p:
        for n,r in zip(only or J,p.map(run,only or J,1)): pickle.dump(r,open(f"build/{n}.part","wb"))
    R=[pickle.load(open(f"build/{n}.part","rb")) for n in J]; open("build/assets.h","w").write("/* made by gen.py */\n"+"\n".join(l for h,_ in R for l in h)+"\n"); open("build/assets.s","w").write("\t.section .rodata\n"+"\n".join(l for _,a in R for l in a)+"\n")
