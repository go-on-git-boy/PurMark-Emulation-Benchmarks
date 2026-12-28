# pack.py OUT CHECK(hex) : puts pictures, sparks, music and program into one cartridge of 8 MB
import numpy as np,sys,re
from asm import Asm
import prog,sound
OUT=sys.argv[1]; RIGHT=int(sys.argv[2],16); R=''; T='g'; K=113
def stream(p,n):
    dt=np.dtype([('c','<i2'),('p','u1'),('q','u1',(64,))]); b=open(f'{R}{T}{p}.str','rb').read(); o=0; r=[]
    for i in range(n):
        k=int.from_bytes(b[o:o+2],'little'); o+=2; r.append(np.frombuffer(b,dt,k,o)); o+=k*67
    return r
def tiles(q): # n x 64 to n x 16 bytes
    q=q.reshape(-1,8,8); return np.stack([np.packbits(q&1,axis=2)[...,0],np.packbits(q>>1&1,axis=2)[...,0]],2).reshape(-1,16)
F=[list(map(int,m.split(','))) for m in re.findall(r'\{([\d,]+)\}',open(R+'font.h').read())]; F=[f for f in F if len(f)==12]
rev=lambda v:int(f'{v:08b}'[::-1],2)
addr=lambda c: 0x8100+c*16
FIELD=[]
for i in range(4): FIELD+=[(72+8*k,33+i*12,1) for k in range(4)]+[(120+8*k,33+i*12,0) for k in range(2)]
for r in (0,1): FIELD+=[(80+8*k,95+r*12,0) for k in range(8)]
def spk(k):
    a=np.zeros((8,8),int)
    if k==0: a[3,0:7]=1; a[0:7,3]=1; a[2:5,2:5]=2; a[3,2:5]=3; a[2:5,3]=3
    if k==1: a[3,2:5]=2; a[2:5,3]=2; a[3,3]=3
    if k==2: a[3,3]=3; a[3,4]=1; a[4,3]=1
    return a
I=dict(sparks=tiles(np.array([spk(k) for k in range(4)])).tobytes(),
 cells=bytes((16+c if c<180 else (0x8C40+16*(c-180)-0x8000)//16)&255 for c in range(360)),
 fields=b''.join((addr(y//8*20+x//8)+(y&7)*2|g).to_bytes(2,'little') for x,y,g in FIELD),font=bytes(rev(v) for g in F for v in g),where=bytes(18),right=RIGHT.to_bytes(4,'little'))
a=Asm(); prog.common_head(a); prog.rest(a,I); prog.frame_gb(a); code=bytearray(a.link()); print('program',len(code),'of 16384'); assert len(code)<=16384; order=a.order
NS=20; q=0
for i,e in enumerate(order):
    if e=='s': order[i]=q; q+=1
assert order.count('t')==K,order.count('t')
# ---- sparks
ZOOM=[370,384,451,416]; SIZE=[.35,.1,.1,.22]
def sparks(p):
    s=np.fromfile(f'{R}s{p}.raw','<f4').reshape(-1,96,4); o=np.zeros((601,NS,2),np.uint8)
    for i in range(601):
        q=[(iz*SIZE[p]*ZOOM[p]/4*(.4+.6*l),x/4,y/4) for x,y,iz,l in s[i] if x>=0 and l>.12]; q.sort(reverse=True); slot=[list(range(5)),list(range(5,14)),list(range(14,NS))]; line=np.zeros(170,int); lim=np.full(170,3)
        for r,x,y in q:
            c=0 if r>2.4 else 1 if r>1.1 else 2
            while c<3 and not slot[c]: c+=1
            if c==3: continue
            Y=int(y)-3; ys=slice(max(0,Y),max(0,Y+8))
            if (line[ys]>=lim[ys]).any(): continue
            line[ys]+=1; o[i,slot[c].pop(0)]=(Y+16,min(167,int(x)+5))
    return o
# ---- banks. Bank 0 is the program. Banks 1 to 255 are chosen by writing to $0001. Further ones need $B000, which changes both halves at once:
# there the even bank is a copy of the program and the odd one holds pictures (257, 259, ...)
NUMBERS=list(range(1,256))+list(range(257,512,2))
where_=lambda n:bytes([0 if n<256 else n>>1,n&255]) # the two bytes the program reads
banks=[]
class Bank:
    def __init__(s): s.n=NUMBERS[len(banks)]; s.d=bytearray(); banks.append(s); assert s.n<256 or s.n>>1<255
    def put(s,b,al=1):
        while len(s.d)%al: s.d.append(0)
        p=0x4000+len(s.d); s.d+=b; assert len(s.d)<=16384,(s.n,len(s.d)); return p
AU=154 # bytes of sound for one picture
Z=np.zeros((NS,2),np.uint8)
def record(cells,data,sp): # what the program takes from the stack, in its order
    o=bytearray(); k=0
    for e in order:
        if e=='t': o+=cells[k]; o+=data[k]; k+=1
        else: o+=bytes(sp[e])
    return bytes(o)
snd=sound.make(); LOAD={}
def hdr(f): return f['str'].to_bytes(2,'little')+f['au'].to_bytes(2,'little')+where_(f['bank'])
END=bytes(4)+b'\xff\xff'
def scene(p):
    """all pictures of a scene. Returns the frames (where everything lies)"""
    n=27 if p==4 else 1 if p==6 else 601; st=stream(p,n); st0=st[0]; assert (st0['c']==np.arange(360)).all()
    pic=tiles(st0['q']); load=pic.tobytes()
    sp=sparks(p) if p<4 else None; rec=[]
    if p==6: # the last page stays, and is loaded again and again
        no={q//8*20+x//8 for x,y,g in FIELD for q in range(y,y+12)}; ch=[c for c in range(360) if c not in no][:K]; st=st+[st0[ch]]
    for i in range(1,len(st)):
        s=st[i]; t=tiles(s['q'])
        cells=[(0x8100+c*16).to_bytes(2,'little') for c in s['c'].tolist()]
        rec.append((record(cells,[x.tobytes() for x in t],sp[i] if p<4 else Z),t.tobytes()))
    fr=[]
    if p==6: rec=rec[:1]; group,rep=1,1
    elif p==4: rec=rec[:26]; group,rep=3,8
    else: group,rep=7,1 # seven pictures a bank (the Game Boy has six and more banks)
    parts=[(g,min(g+group,len(rec)-1)) for g in range(0,len(rec)-1,group)]+[(len(rec)-1,len(rec))]
    for g,e in parts:
        b=Bank(); q=rec[g:e]; ps=[b.put(r[0]) for r in q]
        for k in range(len(q)):
            for j in range(rep): fr.append(dict(b=b,bank=b.n,str=ps[k],au=b.put(bytes(AU+6))))
    if p!=6: # the last picture is loaded again and again while it stays
        for j in range(prog.HOLD): fr.append(dict(fr[-1],au=fr[-1]['b'].put(bytes(AU+6))))
    A=b''.join(snd.get(p,[]))+sound.quiet()*(2+prog.HOLD); A=A[:1]+A if p!=6 else A # the last two bytes of a picture's sound are played after the change to the next picture's place
    for i,f in enumerate(fr):
        o=f['au']-0x4000; x=A[i*AU:i*AU+AU] if p!=6 else sound.quiet(); f['b'].d[o:o+AU]=x; f['b'].d[o+AU:o+AU+6]=hdr(fr[i+1]) if i+1<len(fr) else hdr(fr[0]) if p==6 else END
    LOAD[p]=load+hdr(dict(fr[0],au=fr[0]['au']+1)); print('scene',p,len(fr),'pictures, bank',len(banks)); return fr
for p in (4,0,1,2,3,6): scene(p)
cur=None; w=bytearray(18)
for k,p in enumerate((0,1,2,3,6,4)):
    if cur is None or -(-len(cur.d)//256)*256+len(LOAD[p])>16384: cur=Bank()
    ad=cur.put(LOAD[p],256); w[k*3:k*3+3]=where_(cur.n)+bytes([ad>>8])
o=a.lab['where']; code[o:o+18]=w
bank0=bytes(code)+bytes(16384-len(code)); rom=bytearray(8<<20); rom[:16384]=bank0
for b in banks: rom[b.n*16384:b.n*16384+len(b.d)]=b.d
for n in range(256,512,2): rom[n*16384:(n+1)*16384]=bank0
print('banks with pictures',len(banks),'of',len(NUMBERS),'highest',banks[-1].n); open(OUT,'wb').write(rom)
open(OUT+'.sym','w').write('\n'.join(f'{v:04X} {k}' for k,v in a.lab.items() if not k.startswith('_') or not k[1:].isdigit()))
