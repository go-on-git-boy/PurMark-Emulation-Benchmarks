# pack.py : turns the pictures and models into what the two picture chips of the Saturn read. The first chip knows only pictures with four corners, so every face gets its own small picture, cut out of the large one
import struct,sys,math,numpy as np
import models
from models import Shape,C as COL,FLIGHT,FAR,RACE,CROWD,SEATS,BATTLE,PIT,TITLE,INSIDE
SOLID,HOLES=0x00C0,0x0080 # no holes and no end marks; only no end marks
be=lambda t,v:struct.pack(">%d%s"%(len(v),t),*[int(x) for x in v])
class Mem: # one part of the picture memory
    def __init__(s,base): s.base=base; s.b=bytearray(); s.have={}
    def put(s,b,al=8):
        k=(bytes(b),al)
        if k in s.have: return s.have[k]
        s.b+=bytes(-(s.base+len(s.b))%al); a=s.base+len(s.b); s.b+=b; s.have[k]=a; return a
def rgb(c): return np.array([c&31,c>>5&31,c>>10&31],float)
def all(G):
    B,PAL=G['B'],G['PAL']; P3=np.array([[rgb(c) for c in p] for p in PAL]); T0=0x2DD00; o=G['o']
    def region(n): return B[n//2%2*128:n//2%2*128+128,n%2*128+n//4*256:n%2*128+n//4*256+128]
    def bake(n,uv,w,h): # uv: places in 128 by 128 of the four corners, going round from the top left
        R=region(n); hole=PAL[n][0]==0; k=2; x=(np.arange(w*k)+.5)/(w*k); y=((np.arange(h*k)+.5)/(h*k))[:,None]; q=np.array(uv,float); p=[(q[0][i]*(1-x)+q[1][i]*x)*(1-y)+(q[3][i]*(1-x)+q[2][i]*x)*y for i in (0,1)]; I=R[np.clip(p[1].astype(int),0,127),np.clip(p[0].astype(int),0,127)]
        I=I.reshape(h,k,w,k).transpose(0,2,1,3).reshape(h,w,k*k); c=P3[n][I]; 
        if hole: z=I==0; none=z.sum(2)>k*k/2; c=np.where(z[...,None],0,c).sum(2)/np.maximum(1,(~z).sum(2))[...,None]
        else: c=c.mean(2)
        f=1 if hole else 0; d=((c[:,:,None]-P3[n][None,None,f:])**2).sum(3); r=d.argmin(2)+f
        if hole: r[none]=0
        return r
    nib=lambda a:(a[:,0::2]<<4|a[:,1::2]).astype("u1").tobytes()
    # what all scenes use
    com=Mem(T0); tiles=[]
    def tile(name,n,x0,y0,x1,y1,w,h): a=com.put(nib(bake(n,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],w,h))); tiles.append((name,a>>3,w//8<<8|h,n))
    for w,h in ((64,64),(32,32),(32,16),(32,8)): tile(f"LEATHER{w}{h}",0,0,0,128,128,w,h)
    for k in range(4): tile(f"SPEAKQ{k}",3,k%2*64,k//2*64,k%2*64+64,k//2*64+64,32,32)
    tile("SPEAK48",3,0,0,128,128,48,48); tile("SPEAK32",3,0,0,128,128,32,32); tile("SPEAK16",3,0,0,128,128,16,16)
    for w in (32,16,8): tile(f"GLOW{w}",7,0,0,128,128,w,w)
    tile("CLOUD",11,0,0,128,128,64,32); tile("FLAME0",16,0,0,128,128,32,48); tile("FLAME1",20,0,0,128,128,32,48)
    for k in range(4): tile(f"FURP{k}",2,k*18,k*32,k*18+18,k*32+32,16,24)
    tile("TRUSS",13,0,0,128,128,64,32); tile("FINISH",12,0,0,128,128,64,24); tile("EYES",19,0,32,128,96,48,24); tile("STRING",17,0,1,128,30,64,8); tile("NECKS",2,0,0,64,64,16,16)
    for r in range(8):
        for c in range(3): tile(f"ROAD1_{r}_{c}",0,(0,42,85)[c],r*16,(42,85,127)[c],r*16+16,40,16)
    for r in range(4):
        for c in range(3): tile(f"ROAD2_{r}_{c}",0,(0,42,85)[c],r*32,(42,85,127)[c],r*32+32,24,16)
    for r in range(2):
        for c in range(3): tile(f"ROAD4_{r}_{c}",0,(0,42,85)[c],r*64,(42,85,127)[c],r*64+64,16,16)
    # the film of the eye: 16 pictures with the same 16 colours
    from PIL import Image
    IM=G['IM']; big=np.concatenate([np.asarray(Image.fromarray(i.astype('uint8')).resize((64,56),Image.BOX)) for i in IM]); q=Image.fromarray(big).quantize(16,Image.Quantize.MEDIANCUT,kmeans=3); p=(q.getpalette()+[0]*48)[:48]; q2=Image.fromarray(big).quantize(palette=q,dither=Image.Dither.NONE); a=np.asarray(q2).astype(int); PAL.append([G['c15']([v/255 for v in p[i*3:i*3+3]]) for i in range(16)]); FILM=len(PAL)-1
    film=[com.put(nib(a[i*56:i*56+56])) for i in range(16)]; tiles.append(("FILM",film[0]>>3,8<<8|56,FILM)); G['arr']("film_at","u16",[f>>3 for f in film])
    lg=region(18); logo=com.put(nib(lg[:44])); tiles.append(("LOGO",logo>>3,16<<8|44,18))
    F=G['F']; letters=com.put(b"".join(nib(F[k//32*10:k//32*10+10,k%32*8:k%32*8+8]) for k in range(64)),32); o.append(f"#define LETTERS {letters}")
    G['arr']("CPAL","u16",sum(PAL,[])); o.append("typedef struct { u16 at,size,cell; } Tile; enum { "+",".join("X_"+t[0] for t in tiles)+",NX }; static const Tile TILE[NX]={"+",".join("{%d,%d,%d}"%t[1:] for t in tiles)+"};")
    MEAN={n:(P3[n][region(n)].reshape(-1,3).mean(0) if n<24 else np.full(3,20.)) for n in range(24)}; o.append("static const u8 CMEAN[24][3]={"+",".join("{%d,%d,%d}"%tuple(round(x) for x in MEAN[n]) for n in range(24))+"};")
    while (com.base+len(com.b))%32: com.b+=b"\0"
    S0=com.base+len(com.b); scenes=[Mem(S0) for _ in range(6)]
    PX={'titlehead':95,'chain_near':42,'chain_mid':20,'chain_far':10,'person':3,'comedian':20,'mic':20,'laughter':20,'bigguitar':22,'wide':18}
    WHERE={'titlehead':0,'chain':1,'person':1,'truck':2,'comedian':3,'mic':3,'laughter':3,'leg':3,'wall':3,'top':3,'side':3,'kitten':4,'band':4,'bigguitar':4,'coffin':4,'deck':4,'front':4,'wide':5,'bowl':5,'tongue':5}
    pick=lambda D,n,d:max(((len(k),v) for k,v in D.items() if n.startswith(k)),default=(0,d))[1]
    import json,os; SEEN=json.load(open('seen.json')) if os.path.exists('seen.json') else {}; WHO={}
    def emit(name,s,scale,out,light=FLIGHT,haze=0,front=0,cells=None,sh=0,flat=0,more=0):
        sc=pick(WHERE,name,0); mem=scenes[sc]; px=pick(PX,name,16); V=[p*scale for p in s.v]; mp={}; pts=[]; idx=[]; unit=scale/(400 if name=='titlehead' else 80*2**(sh if sc<3 else sh))
        for p in V:
            q=(round(p[0]),round(-p[1]),round(-p[2]))
            if q not in mp: mp[q]=len(pts); pts.append(q)
            idx.append(mp[q])
        N=[np.zeros(3) for _ in pts]; F=[]
        for f in s.f:
            i=[idx[k] for k in f[0]]; u=f[3]; own=f[1] if f[4]==3 else None
            keep=[k for k in range(len(i)) if i[k] not in i[:k]]
            if len(keep)<3: continue
            i=[i[k] for k in keep]; u=[u[k] for k in keep] if u else None; own=[own[k] for k in keep] if own else None; p=[V[f[0][k]] for k in keep]; n=np.cross(p[1]-p[0],p[2]-p[0])+(np.cross(p[2]-p[0],p[3]-p[0]) if len(p)>3 else 0)
            for k in i: N[k]=N[k]+n
            F.append((i,own or f[1],f[2],u,f[4],n))
        ident={id(f):k for k,f in enumerate(F)}
        N=[n/(np.linalg.norm(n) or 1) for n in N]; L=np.array(light[2])/np.linalg.norm(light[2])
        def lit(l,c,cell): # numbers from 0 to 255; with a picture 128 leaves it as it is
            r=[]
            for q in range(3): v=c[q]*(light[0][q]+(light[1][q]-light[0][q])*l); v=v+((200,112,88)[q]-v)*haze; r.append(max(0,min(255,v*(.6 if cell is not None else 1))))
            return r
        def col(k,c,cell,br,fn):
            n=N[k]; n=n if n@fn>.55*np.linalg.norm(fn) else fn/(np.linalg.norm(fn) or 1); return lit(1. if br==1 else max(0,min(1,.40+.58*(n@L))),c,cell)
        parts=[]; todo=[f for k,f in enumerate(F) if name not in SEEN or k in SEEN[name]] # what is never seen in the whole run isn't kept: see seen.py
        while todo: # at most 120 points in one part
            use={}; now=[]; rest=[]
            for f in todo:
                new=[k for k in dict.fromkeys(f[0]) if k not in use]
                if len(use)+len(new)<=120:
                    for k in new: use[k]=len(use)
                    now.append(f)
                else: rest.append(f)
            parts.append((use,now)); todo=rest
        T=[]
        for pn,(use,fs) in enumerate(parts):
            ks=list(use); rows=[]; WHO[f'{name}_f{pn}']=[ident[id(f)] for f in fs]
            for i,c,cell,u,br,n in fs:
                if br==3: cs=[list(x) for x in c]
                else:
                    cs=[col(k,c,cell,br,n) for k in i]
                    if br!=1 and (flat or br==2): cs=[lit(max(0,min(1,.40+.58*(n@L)/(np.linalg.norm(n) or 1))),c,cell)]*len(i)
                ring=[0,3,2,1] if len(i)==4 else [0,2,1,1]; I=[use[i[k]] for k in ring]; cs=np.array([cs[k] for k in ring],float); m=cs[:3 if len(i)==3 else 4].mean(0)
                if cell is None:
                    k5=np.clip(np.round(cs/8.23),0,31)
                    if np.abs(k5-k5[0]).max()<1: rows.append((I,SOLID,0x8000|int(k5[0][0])|int(k5[0][1])<<5|int(k5[0][2])<<10,0,0,0x1004,0)); continue
                    g=[int(x[0])|int(x[1])<<5|int(x[2])<<10 for x in k5]; rows.append((I,SOLID|4,0xC210,0,0,0x1004,mem.put(be("H",g))>>3)); continue
                uv=[(min(127.99,max(0,u[k][0])*127.5),min(127.99,max(0,u[k][1])*127.5)) for k in ring]; P=[V[fk]/scale for fk in []]; pt=[np.array(pts[i[k]],float)/scale for k in ring]; el=lambda a,b:np.linalg.norm(pt[a]-pt[b]); w=max(el(0,1),el(3,2))*px; h=max(el(0,3),el(1,2))*px; tw=max(abs(uv[0][0]-uv[1][0]),abs(uv[0][1]-uv[1][1]),abs(uv[3][0]-uv[2][0]),abs(uv[3][1]-uv[2][1])); th=max(abs(uv[0][0]-uv[3][0]),abs(uv[0][1]-uv[3][1]),abs(uv[1][0]-uv[2][0]),abs(uv[1][1]-uv[2][1])); w=min(64,max(8,int(-(-min(w,tw*1.2)//8)*8))); h=min(64,max(4,int(min(h,th*1.2)+3)//4*4))
                a=mem.put(nib(bake(cell,uv,w,h))); base=np.clip(np.round(m/8)*8,8,248); pal=[0 if x==0 and k==0 else 0x8000|sum(int(np.clip(round((x>>5*j&31)*base[j]/128),0,31))<<5*j for j in range(3)) for k,x in enumerate(PAL[cell])]; lut=mem.put(be("H",pal),32); d=np.round((cs-base)/128*MEAN[cell]); hole=HOLES if PAL[cell][0]==0 else SOLID
                if np.abs(d).max()<1: rows.append((I,hole|8,lut>>3,a>>3,w//8<<8|h,0x1002,0)); continue
                d=np.clip(d+16,0,31).astype(int); rows.append((I,hole|0xC,lut>>3,a>>3,w//8<<8|h,0x1002,mem.put(be("H",[x[0]|x[1]<<5|x[2]<<10 for x in d]))>>3))
            out.append(f"static const V3 {name}_v{pn}[]={{"+",".join("{%d,%d,%d,4096}"%pts[k] for k in ks)+"};"); out.append(f"static const Face {name}_f{pn}[]={{"+",".join("{{%d,%d,%d,%d},%d,%d,%d,%d,%d,%d}"%(*r[0],*r[1:5],r[6],r[5]) for r in rows)+"};"); T.append("{%d,%d,%s_v%d,%s_f%d}"%(len(ks),len(rows),name,pn,name,pn))
        rad=int(max(np.linalg.norm(p) for p in pts))+1; out.append(f"static const Part {name}_p[]={{"+",".join(T)+f"}}; static const Thing {name}={{{len(T)},{sh},{rad>>sh},{more},{name}_p}};"); print(name,"points",sum(len(q[0]) for q in parts),"faces",sum(len(q[1]) for q in parts),"of",len(F),"parts",len(T),"reach",rad,file=sys.stderr)
    models.emit=emit; out=[models.everything(None)]
    # ---- what stands still in CROWD, BATTLE and in the mouth: fields of points with a colour each
    def field(name,w,h,P,K,cell,du,dv,sh,more,want,scale=160):
        s=Shape(); v=[np.array(P(i,j),float) for j in range(h) for i in range(w)]; f=[]
        for j in range(h-1):
            for i in range(w-1):
                u0=i*du%128/127.5; v0=j*dv%128/127.5; q=(j*w+i,(j+1)*w+i,(j+1)*w+i+1,j*w+i+1); c=[K(i,j),K(i,j+1),K(i+1,j+1),K(i+1,j)]; uv=[(u0,v0),(u0,v0+(dv-1)/127.5),(u0+(du-1)/127.5,v0+(dv-1)/127.5),(u0+(du-1)/127.5,v0)]; m=sum(v[k] for k in q)/4; g=np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])+np.cross(v[q[2]]-v[q[0]],v[q[3]]-v[q[0]]); back=g@np.array(want(m),float)<0
                if back: q=q[::-1]; c=c[::-1]; uv=uv[::-1]
                f.append((q,c,cell,None if cell is None else uv,3))
        s.add(v,f); s2=Shape(); s2.v=s.v; s2.f=s.f; emit(name,s2,scale,out,CROWD,0,0,None,sh,0,more)
    warm=lambda l:(4+124*max(0,min(1,l)),2+105*max(0,min(1,l)),4+80*max(0,min(1,l)))
    # y up and z towards the viewer here, as in models.py: z of the scene is turned round
    n=8; field("wall",n,6,lambda i,j:(i*20/(n-1)-10,j*3-1,-12),lambda i,j:warm(max(.05,1-((i*20/(n-1)-10)**2+(j*3-6)**2)*.0075)),4,46,64,1,30,lambda m:(0,0,1))
    # the wall is seen with its lowest row at j=0: the picture runs the other way, that is all right for bricks
    def litb(sun,c,l): lo,hi=sun; return tuple(c[q]*(lo[q]+(hi[q]-lo[q])*max(0,min(1,l))) for q in range(3))
    field("top",17,4,lambda i,j:(math.cos(i/16*2*math.pi)*j*2.1,.45,-8-math.sin(i/16*2*math.pi)*j*2.1),lambda i,j:warm(1-j*.2),6,32,40,1,20,lambda m:(0,1,0))
    field("side",17,2,lambda i,j:(math.cos(i/16*2*math.pi)*6.4,.45-j*1.1,-8-math.sin(i/16*2*math.pi)*6.4),lambda i,j:warm(.32-j*.1),6,32,40,1,20,lambda m:(m[0],0,m[2]+8))
    BL=((.24,.13,.26),(1,.86,.78)); field("deck",11,5,lambda i,j:(i*3-15,0,-2.6-j*3.25),lambda i,j:litb(BL,(128,128,128),.8-(i*3-15)**2*.0035),6,64,64,1,30,lambda m:(0,1,0))
    field("front",11,2,lambda i,j:(i*3-15,-j*2.2,-2.6),lambda i,j:litb(BL,(128,128,128),.35-j*.12),6,64,64,1,15,lambda m:(0,0,1))
    IL=((.24,.08,.14),(1,.82,.72)); 
    def bw(i,j): a=((i-6)*62+256)/1024*2*math.pi; b=(j-3)*70/1024*2*math.pi; r=10+((i*7+j*5)%4)*.075; return (math.cos(a)*math.cos(b)*r,math.sin(b)*r,-(math.sin(a)*math.cos(b)*r-1))
    field("bowl",13,7,bw,lambda i,j:litb(IL,(128,128,128),(28+j*2-abs(i-6)*1.5)/63),0,64,64,1,60,lambda m:-m)
    field("tongue",9,3,lambda i,j:(-math.cos(i/16*2*math.pi)*5.6,-7.6+math.sin(i/16*2*math.pi)*3.5,3-j*5),lambda i,j:litb(IL,(168,100,120),(16+20*math.sin(i/16*2*math.pi))/63),None,1,1,1,20,lambda m:(0,1,0) if abs(m[0])<5 else (m[0],1,0))
    json.dump(WHO,open('who.json','w'))
    # ---- the file: pictures for the first chip, skies for the second
    blob=b""; at=[]
    def add(b):
        nonlocal blob
        blob+=bytes(-len(blob)%2048); at.append((len(blob),len(b))); blob+=b+bytes(-len(b)%4)
    add(bytes(com.b))
    for m in scenes: add(bytes(m.b)); print("picture memory",hex(m.base+len(m.b)),file=sys.stderr)
    for I,_ in G['SKIES']: add((I+1).astype("u1").tobytes())
    blob+=bytes(-len(blob)%2048); open("data.bin","wb").write(blob); top=max(m.base+len(m.b) for m in scenes); print("common",len(com.b),"file",len(blob),"top",hex(top),file=sys.stderr); assert top<0x7D000
    G['arr']("sky_pal","u16",sum([[0]+p+[0]*127 for _,p in G['SKIES']],[]))
    o.append(f"#define T0 {T0}\n#define S0 {S0}\n#define FILE_LEN {len(blob)}\nstatic const u32 FILE_AT[][2]={{"+",".join("{%d,%d}"%a for a in at)+"};")
    print("/* made by gen.py */\ntypedef struct { s16 x,y,z,pad; } V3; typedef struct { u8 i[4]; u16 pmod,colr,srca,size,grda,ctrl; } Face; typedef struct { u16 nv,nf; const V3* v; const Face* f; } Part; typedef struct { u8 n,sh; u16 reach; s16 more; const Part* p; } Thing;\n"+"\n".join(o)+"\n"+"\n".join(out))
