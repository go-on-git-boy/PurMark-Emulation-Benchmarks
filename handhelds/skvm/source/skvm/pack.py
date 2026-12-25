# pack.py IN.jar NAMES OUT.jar : the pictures, tunes and classes in one file, in a fixed order with a fixed date
import sys,os,zipfile,zlib,struct
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from pics import P,FONT,cell
from common import LETTERS,hills
from smaf import song
a,names,out=sys.argv[1:]; z=zipfile.ZipFile(a); PN,NS=open(names).read().split('\n')[:2]; PN=PN.split(); NS=int(NS)
def png(rows): # rows of colours, None is clear
    pal=[]; d=b''
    for r in rows:
        for c in r:
            if c not in pal: pal.append(c)
    pal.sort(key=lambda c: c is not None); d=b''.join(b'\0'+bytes(pal.index(c) for c in r) for r in rows); assert len(pal)<256
    ch=lambda t,b: struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)); col=b''.join(struct.pack('>I',c or 0)[1:] for c in pal)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',len(rows[0]),len(rows),8,3,0,0,0))+ch(b'PLTE',col)+(ch(b'tRNS',b'\0') if pal[0] is None else b'')+ch(b'IDAT',zlib.compress(d,9))+ch(b'IEND',b'')
def twice(c): # twice the size, slanting edges stay slanting
    n=len(c); q=lambda x,y: c[min(n-1,max(0,y))][min(n-1,max(0,x))]; o=[[None]*(2*n) for _ in range(2*n)]
    for y in range(n):
        for x in range(n):
            e,b,d,f,h=q(x,y),q(x,y-1),q(x-1,y),q(x+1,y),q(x,y+1); k=b!=h and d!=f
            o[2*y][2*x]=d if k and d==b else e; o[2*y][2*x+1]=f if k and b==f else e; o[2*y+1][2*x]=d if k and d==h else e; o[2*y+1][2*x+1]=f if k and h==f else e
    return o
BODY=dict(tree=(0x48b040,0x287830),car=(0xf05848,0xa82020),ufo=(0xd0e0f0,0x7890b0),ship=(0xf8f8ff,0x7088c0),cloud=(0xffffff,0xd8ecfa),shot=(0xfff080,0xf09020),dot=(0xfff080,0xf09020),boom=(0xfff080,0xf05010),me=(0xffd848,0xe08818),man0=(0x70a8ff,0x3058c0),man1=(0xffa070,0xc04838),fan=(0xc080e0,0x7038a0),rob=(0x90d8c8,0x307868))
def shade(a,b,t,n): return sum(((a>>s&255)+((b>>s&255)-(a>>s&255))*t//max(1,n))<<s for s in(0,8,16))
def paint(c,name):
    base=next(v for k,v in BODY.items() if name.startswith(k)); full=[y for y,r in enumerate(c) if any(v!=' ' for v in r)]; top,n=full[0],full[-1]-full[0]; edge=0xa0c8e0 if name=='cloud' else 0xffffff if name in('shot','dot') else 0xc03010 if name.startswith('boom') else 0x182030
    o=[]
    for y,r in enumerate(c):
        k=(shade(*base,y-top,n)&0xfcfcfc); trunk=name.startswith('tree') and y>top+n*7//10 and name!='treed'; o.append([None if v==' ' else edge if v=='#' else 0x906038 if trunk else k for v in r])
    return o
F={}
for i,n in enumerate(PN):
    c=[list(r) for r in cell(n[1:] if i>=NS else n,16)]; c=twice(c)
    if i>=NS: c=twice(c)
    F[f'p{i}.png']=png(paint(c,n[1:] if i>=NS else n))
rows=[[None]*(39*8) for _ in range(10)]
for i,l in enumerate(LETTERS):
    for y in range(5):
        for x in range(3):
            if FONT[l][y]>>(2-x)&1:
                for a_ in(0,1):
                    for b_ in(0,1): rows[y*2+a_][i*8+x*2+b_]=0xffffff
F['letters.png']=png(rows)
h=hills(256,12); hr=[]
for y in range(24):
    r=[]
    for x in range(512):
        up=next((k for k in range(12) if h[k][x//2]),12); r.append(None if y//2<up else 0x305078 if y//2==up else shade(0x7098b8,0x509060,y//2-up,11)&0xfcfcfc)
    hr.append(r)
F['hills.png']=png(hr)
for i in range(4): F[f'tune{i}.mmf']=song(i)
def add(z,n,b): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b,compresslevel=9)
with zipfile.ZipFile(out,'w') as o:
    add(o,'META-INF/MANIFEST.MF','\r\n'.join(['Manifest-Version: 1.0','MIDlet-1: Korean Phone Benchmark, , Benchmark','MIDlet-Name: Korean Phone Benchmark','MIDlet-Version: 1.0.0','MIDlet-Vendor: Emulator Benchmark ROMs','MicroEdition-Configuration: CLDC-1.0','MicroEdition-Profile: MIDP-1.0','','']).encode())
    for n in sorted(F): add(o,n,F[n])
    for n in sorted(z.namelist()):
        if n.endswith('.class'): add(o,n,z.read(n))
