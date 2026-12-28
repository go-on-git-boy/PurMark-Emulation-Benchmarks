# build.py OUT.bin : PurMark for the Bit Corporation Gamate. Needs python3 with numpy and Pillow, and ca65/ld65 (package cc65).
# art.py draws every picture as a backdrop, figures and lines. Here they are packed into the cartridge (512 KB, banked)
# with a list for every picture, the tune, and the check number worked out from the very pictures the console has to
# make. game.s is the console's program. The console has 1 KB of memory, so it composes eight lines at a time.
import os,sys,subprocess,tempfile,shutil
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import art,music
from art import W,HT,EVERYS,TFRAMES,SFRAMES,TPICS,SPICS,M
VH=152; STRIPS=VH//8                              # 19 rows of cells of 8 by 8; the last two lines lie below the screen
TILEBANKS=16
BANKS=int(os.environ.get('BANKS',32))

# ------------------------------------------------------------------ the cartridge: bank 0 is the program
class Cart:
    def __init__(s): s.b={k:bytearray() for k in range(1,BANKS)}; s.seen={}; s.kind={}; s.tilebank=[]; s.tiles={}
    def put(s,d,kind):
        d=bytes(d)
        if d not in s.seen:
            assert len(d)<=0x4000
            for k in range(1,BANKS):
                if k not in s.tilebank and len(s.b[k])+len(d)<=0x4000: break
            else: raise SystemExit("cartridge full: %s"%s.kind)
            s.seen[d]=(k,0xA000+len(s.b[k])); s.b[k]+=d; s.kind[kind]=s.kind.get(kind,0)+len(d)
        return s.seen[d]
    def tile(s,d):
        """16 bytes, in a bank of tiles; its two bytes: the address, and in the low four bits which of those banks"""
        if d not in s.tiles:
            if not s.tilebank or len(s.b[s.tilebank[-1]])==0x4000:
                for k in range(BANKS-1,0,-1):
                    if not s.b[k]: break
                else: raise SystemExit("cartridge full (tiles): %s"%s.kind)
                s.tilebank.append(k); assert len(s.tilebank)<=TILEBANKS
            k=s.tilebank[-1]; a=0xA000+len(s.b[k]); s.b[k]+=d; s.kind["tiles"]=s.kind.get("tiles",0)+16
            s.tiles[d]=bytes(((a&0xF0)|(len(s.tilebank)-1),a>>8))
        return s.tiles[d]
ROOM=Cart(); FIG={}; IDS={}   # a figure by number: the table lies with the program
def w16(v): return bytes((v&255,v>>8&255))
def bits(g,p): return np.packbits(((g>>p)&1).astype(np.uint8),axis=1)
def variant(g,sh):
    """a figure moved sh points into its bytes: mask, plane 0, plane 1, each column by column"""
    k=(g.shape,g.tobytes(),sh)
    if k not in FIG:
        h,w=g.shape; wb=(w+sh+7)//8; assert h<256
        f=np.full((h,wb*8),-1,np.int8); f[:,sh:sh+w]=g
        solid=sh==0 and w%8==0 and bool((g>=0).all())
        ink=np.where(f<0,0,f); mask=np.packbits((f<0).astype(np.uint8),axis=1)
        planes=([] if solid else [mask])+[bits(ink,0),bits(ink,1)]
        data=b"".join(p[:,c].tobytes() for c in range(wb) for p in planes)     # for each column: mask, plane 0, plane 1
        b,a=ROOM.put(data,"figures"); e=(b,a,wb,h,solid)
        if e not in IDS: IDS[e]=len(IDS)
        FIG[k]=(b,a,wb,h,solid,IDS[e])
    return FIG[k]

def compose(p):
    """the picture as the console has to make it: (the backdrop alone, with everything on it, what of it each thing covers)"""
    back=np.full((VH,W),3,np.int8)
    for y0,y1,b,off in p.bands: back[y0:y1]=b[y0:y1,off:off+W]
    ops=[]
    for o in p.ops:
        if o[0]=="s":
            s,x,y=o[1],o[2],o[3]; h,w=s.shape
            x0=max(0,x); y0=max(0,y); x1=min(W,x+w); y1=min(VH,y+h)
            if x1<=x0 or y1<=y0: continue
            a=s[y0-y:y1-y,x0-x:x1-x]
            if not (a>=0).any(): continue
            if not ops and (s>=0).all():          # a piece of backdrop laid over the backdrop before anything else: part of it
                back[y0:y1,x0:x1]=a; continue
            cov=np.zeros((VH,W),bool); cov[y0:y1,x0:x1]=a>=0
            ops.append(("s",s,x,y,cells(cov)))
        else:
            c=art.clip(*o[2:])
            if not c: continue
            ops.append(("l",o[1],c))
    return back,ops
def cells(a): return a.reshape(STRIPS,8,20,8).any(axis=(1,3))
def walk(x0,y0,x1,y1):
    """the points of a line with the error term the console carries at each (see draw of art.run)"""
    dx,dy=abs(x1-x0),abs(y1-y0); sx=1 if x1>=x0 else -1; sy=1 if y1>=y0 else -1; major=max(dx,dy); minor=min(dx,dy); e=major//2; o=[]
    for i in range(major+1):
        o.append((x0,y0,e))
        e-=minor; side=e<0
        if side: e+=major
        if dx>=dy: x0+=sx; y0+=sy if side else 0
        else: y0+=sy; x0+=sx if side else 0
    return o
def runs(cols):
    """neighbouring columns together"""
    o=[]
    for c in cols:
        if o and c==o[-1][1]: o[-1][1]=c+1
        else: o.append([c,c+1])
    return o
COST=[0]
def mask(cols): return sum(1<<c for c in cols).to_bytes(3,"little")
def maprow(back,s):
    d=b""
    for c in range(20):
        t=back[s*8:s*8+8,c*8:c*8+8]
        d+=ROOM.tile(bits(t,0).tobytes()+bits(t,1).tobytes())
    return ROOM.put(d,"maps")
def backdrop(back):
    """the whole backdrop: where each of its nineteen rows of the map lies"""
    d=b""
    for s in range(STRIPS):
        b,a=maprow(back,s); d+=bytes((b,))+w16(a)
    b,a=ROOM.put(d,"maps"); return bytes((b,))+w16(a)
def entries(todo,s,want):
    """what has to be drawn into the eight lines of row s, in order; want: the columns that are put together. A figure's
    piece: 128 (+64 it covers all) + its bank, where in the row, lines and columns, where its mask lies, the width of a
    column, from mask to plane. A line: 32 + its number where it begins, with its start; 64 + its number after that"""
    out=bytearray(); top=s*8; li=0
    for o in todo:
        if o[0]=="s":
            if not (o[-1][s]&want).any(): continue
            g,x,y=o[1],o[2],o[3]; bx=x>>3; b,a,wb,h,solid,fid=variant(g,x&7)
            cols=[c for c in range(max(0,bx),min(20,bx+wb)) if want[c] and o[-1][s][c]]
            r0=max(0,top-y); r1=min(h,top+8-y); c0,c1=cols[0],cols[-1]+1       # one piece from the first to the last column that needs it
            ptr=a+(c0-bx)*h*(2 if solid else 3)+r0
            out+=bytes((0x80|(0x40 if solid else 0)|b,c0*8+max(0,y-top),((r1-r0-1)<<5)|(c1-c0)))+w16(ptr)+bytes((h,))
            COST[0]+=130+(c1-c0)*(60+(r1-r0)*(27 if solid else 45))
        else:
            v,pts=o[1],o[2]; k=li; li+=1; assert li<=24
            ys=(pts[0][1]//8,pts[-1][1]//8)
            if not ys[0]<=s<=ys[1]: continue
            x,y,e=pts[0]; dx=abs(pts[-1][0]-x); dy=abs(pts[-1][1]-y)
            if s==ys[0]:
                fl=(1 if dx>=dy else 0)|(2 if pts[-1][0]<x else 0)|(v<<3)
                out+=bytes((0x20|k,fl,(x>>3)*8+y%8,0x80>>(x&7),max(dx,dy),min(dx,dy)))
            else: out+=bytes((0x40|k,))
            COST[0]+=80+55*sum(1 for q in pts if q[1]//8==s)
    return out
def record(back,ops,prev):
    COST[0]=8000
    g=back.copy(); covered=np.zeros((STRIPS,20),bool); todo=[]; linecells=np.zeros((STRIPS,20),bool)
    for o in ops:
        if o[0]=="s": art.stamp(g,o[1],o[2],o[3]); covered|=o[-1]; todo.append(o)
        else:
            x0,y0,x1,y1=o[2]
            if y1<y0: x0,y0,x1,y1=x1,y1,x0,y0       # a line is drawn from its upper end
            pts=walk(x0,y0,x1,y1); cov=np.zeros((VH,W),bool)
            for x,y,e in pts: g[y,x]=o[1]; cov[y,x]=True
            covered|=cells(cov); todo.append(("l",o[1],pts))
    dirty=cells(g!=prev); body=bytearray(backdrop(back)); n=[0,0]
    for s in range(STRIPS):
        d=[c for c in range(20) if dirty[s,c] and not covered[s,c]]
        k=[c for c in range(20) if dirty[s,c] and covered[s,c]]
        want=np.zeros(20,bool); want[k]=True
        e=entries(todo,s,want)
        body.append((1 if d else 0)|(2 if k else 0)|(4 if e else 0)); COST[0]+=60
        if d: body+=mask(d); n[0]+=len(d); COST[0]+=len(d)*300+600
        if k: body+=mask(k); n[1]+=len(k); COST[0]+=len(k)*450+600
        if e: body+=e+b"\0"
    return g,bytes(body),COST[0],n

def checksum(c,g,n):
    a=0
    for y in range(n&7,VH,8):
        for p in (0,1):
            for v in bits(g[y:y+1],p)[0]: a=((a<<1|a>>7)+int(v))&255
    c[0]=(c[0]+a)&255
    for k in (1,2,3): c[k]=(c[k]+c[k-1])&255

def pictures():
    va=music.NOTES["va"]
    for i in range(TPICS): yield -1,i,art.picture(-1,i,va)
    for k in range(4):
        for i in range(SPICS[k]): yield k,i,art.picture(k,i,va)

# what the result page writes: the letters it needs, five by seven, the leftmost point highest
SAY=("AS IT SHOULD BE","NOT AS IT SHOULD BE")
CHARS="0123456789ABCDEF"+"".join(sorted(set("".join(SAY))-set("0123456789ABCDEF")))
def font():
    return [sum(int(art.glyph(ch)[y,x]>0)<<(7-x) for x in range(5)) for ch in CHARS for y in range(7)]

def build(path,save=None,nofarts=False):
    c=[0,0,0,0]; where=[]; shown=[]; costs={}; dirt={}
    bank0_music=music.stream(nofarts)
    # the tune takes the first banks, whole
    for i,piece in enumerate(bank0_music):
        ROOM.b[1+i]+=piece; ROOM.b[1+i]+=b"\xff"*(0x4000-len(piece)); ROOM.kind["tune"]=ROOM.kind.get("tune",0)+len(piece)
    prev=np.zeros((VH,W),np.int8)
    for n,(k,i,p) in enumerate(pictures()):
        back,ops=compose(p)
        g,r,cost,cn=record(back,ops,prev); prev=g
        where.append(ROOM.put(r,"lists")); checksum(c,g,n); costs.setdefault(k,[]).append(cost); dirt.setdefault(k,[]).append(sum(cn))
        if save is not None: shown.append(g.copy())
    res=art.Pic((0,HT,art.wide(art.result_bg()),art.M)); respic=len(where)
    back,ops=compose(res); g,r=record(back,ops,prev)[:2]; where.append(ROOM.put(r,"lists"))
    if save is not None: shown.append(g.copy())
    if BANKS>32:
        for k,v in costs.items(): print("part",k,int(sum(v)/len(v)),max(v),int(sum(dirt[k])/len(dirt[k])))
        print(len(where),len(FIG),len(IDS),len(ROOM.tiles),ROOM.kind,sum(len(x) for x in ROOM.b.values())); return
    def bytes_(name,d): d=list(d); return name+":\n"+"".join(" .byte "+",".join(map(str,d[i:i+24]))+"\n" for i in range(0,len(d),24))
    inc=bytes_("picbank",[b for b,a in where])+bytes_("piclo",[a&255 for b,a in where])+bytes_("pichi",[a>>8 for b,a in where])
    inc+=bytes_("tilebanks",(ROOM.tilebank+[0]*16)[:16])
    inc+=bytes_("everys",[EVERYS[k] for k in range(4)])+bytes_("spics",[SPICS[k] for k in range(4)])+bytes_("fpsd",b"".join(((SPICS[k]-1)*600).to_bytes(3,"little") for k in range(4)))
    inc+=bytes_("expect",c)+bytes_("font",font())
    for n,s in enumerate(SAY): inc+=bytes_("say%d"%n,[CHARS.index(ch) for ch in s]+[255])
    consts=dict(TFRAMES=TFRAMES,SFRAMES=SFRAMES,TPICS=TPICS,RESPIC=respic,EVERYT=EVERYS[-1],FPSX=art.FPSX,LOWX=art.LOWX,CHECKX=art.CHECKX,CHECKY=art.CHECKY,SAYY=art.SAYY,
        ROWY0=art.ROWY[0],ROWSTEP=art.ROWY[1]-art.ROWY[0],SAYX0=(W-art.width(SAY[0]))//2,SAYX1=(W-art.width(SAY[1]))//2)
    T=tempfile.mkdtemp()
    shutil.copy(H+"/game.s",T); open(T+"/tables.inc","w").write(inc); open(T+"/consts.inc","w").write("".join(f"{k} = {v}\n" for k,v in consts.items()))
    open(T+"/gm.cfg","w").write("MEMORY { ZP: start=$0000, size=$0100, type=rw; ROM: start=$6000, size=$4000, type=ro, fill=yes, fillval=$FF, file=%O; }\nSEGMENTS { ZEROPAGE: load=ZP, type=zp; CODE: load=ROM, type=ro; }\n")
    subprocess.run(["ca65","game.s","-o","game.o"],cwd=T,check=True); subprocess.run(["ld65","-C","gm.cfg","-o","game.bin","game.o"],cwd=T,check=True)
    fixed=open(T+"/game.bin","rb").read(); shutil.rmtree(T); assert len(fixed)==0x4000
    rom=bytearray(fixed)
    for k in range(1,32): rom+=bytes(ROOM.b[k])+b"\xff"*(0x4000-len(ROOM.b[k]))
    open(path,"wb").write(bytes(rom))
    open(H+"/check.txt","w").write("%02X%02X%02X%02X\n"%tuple(c))
    for k,v in costs.items(): print("part",k,"about cycles a picture: mean %d, most %d of %d; cells set anew: mean %d of 380"%(sum(v)/len(v),max(v),EVERYS[k]*36450,sum(dirt[k])/len(dirt[k])))
    print("pictures",len(where),"figures",len(FIG),"tiles",len(ROOM.tiles),"room used",ROOM.kind,"check %02X%02X%02X%02X"%tuple(c))
    if save is not None: np.save(save,np.array(shown,np.int8))
if __name__=="__main__":
    build(sys.argv[1],os.environ.get("SHOW_PICTURES"),bool(os.environ.get("NOFARTS")))
