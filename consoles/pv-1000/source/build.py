"""build.py OUT.bin : the pictures (data.py), lists and tables, and the program -> the cartridge. EXPECT: the number of the result page"""
import numpy as np,sys,os,subprocess,math,pickle,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); K,R,G,Y,B,M,C,W=range(8); PICS=148
def shapes(a,title=False):
    a=np.asarray(a); return bytes(8)+b''.join(bytes(int(''.join('1' if v>>p&1 else '0' for v in r),2) for r in a) for p in range(3))
def pack(m):
    """a whole map: 01-3F so many, 40-7F counting up, 80-FF the same, 0 the end"""
    m=[int(x) for x in m]; o=[]; lit=[]; i=0
    def out():
        while lit: q=lit[:63]; del lit[:63]; o.append(len(q)); o.extend(q)
    while i<len(m):
        a=1
        while i+a<len(m) and m[i+a]==m[i] and a<127: a+=1
        u=1
        while i+u<len(m) and m[i+u]==(m[i]+u)&255 and u<63: u+=1
        if a>2 and a>=u: out(); o+=[128|a,m[i]]; i+=a
        elif u>2: out(); o+=[64|u,m[i]]; i+=u
        else: lit.append(m[i]); i+=1
    out(); return o+[0]
def change(old,new,cells):
    n={int(c)//28*32+2+int(c)%28:(int(a),int(b)) for c,a,b in zip(cells,old,new)}; ad=[a for a in sorted(n) if n[a][0]!=n[a][1]]; L=[]
    for a in ad:
        if L and a-L[-1][-1]<=2 and all(x in n for x in range(L[-1][-1]+1,a)): L[-1]+=list(range(L[-1][-1]+1,a+1))
        else: L.append([a])
    o=[]; at=0
    for r in L:
        d=r[0]-at
        while d>=255: o.append(255); d-=255
        o+=[d,len(r)]+[n[a][1] for a in r]; at=r[-1]+1
    return o+[0,0]
def script(k,name,n):
    """what a part does: (wait in pictures, which change) and where it starts again"""
    c=lambda w,L:([(w,i) for i in L],0)
    if name=='chain': m=n//2; return c(2,list(range(m))+[m+i for i in range(m-1,-1,-1)])
    if name=='cars': m=n//2; return c(3,list(range(m))+[m+i for i in range(m-1,-1,-1)])
    if name=='road' or name=='band': return c(1 if name=='road' else 2,range(n))
    if k==0: return ([(17,None),(1,4),(1,5),(1,6),(11,7),(14,0),(14,1),(14,2),(14,3)],0)
    if k==1: return ([(18,None),(21,0),(14,1),(1,2),(1,3),(1,4),(17,5)],0)
    if name=='comedian': return ([(2,None),(3,0),(2,2),(2,3),(2,1),(2,6),(2,5),(4,3),(2,1),(3,9),(5,8),(2,0),(2,1),(6,None)],0)
    if name=='laughter': return ([(108,None),(7,0),(2,1),(2,2),(2,3),(2,4),(2,2),(2,3),(2,4)],5)
    return ([(12,None),(14,0),(14,1),(14,2),(14,3)],1)
VOICE=[18,1,7,1,12,11,33,4,5,33,4,19] # on, off, on ...: from the Dreamcast version's notes (va in tools/show/notes.npz), in pictures
RIFF=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11]
b8=lambda t:[int(r.replace('#','1').replace('.','0'),2) for r in t]
def shape(t):
    """a figure of 8 rows: what is drawn, and it with an edge of one point"""
    b=b8(t); m=[0]*8
    for y in range(8):
        for d in (-1,0,1):
            if 0<=y+d<8: m[y]|=b[y+d]|(b[y+d]<<1&255 if d==0 else 0)|(b[y+d]>>1 if d==0 else 0)
    return m+b
CAT=['........','.....#.#','#....###','#....###','.######.','.#####..','.#...#..','........']; DOT=['........']*3+['...##...']*2+['........']*3; STAR=['........','...#....','...#....','.#####..','...#....','...#....','........','........']
FIG=[shape(DOT),shape(STAR),shape(CAT),shape([r[::-1] for r in CAT])]
# figures of a scene: across, down, speed and start across, speed and start down, form, colour
PARM=[[(0,16,1,0,2,9,1,W),(0,41,1,40,1,20,0,Y),(152,24,1,20,1,3,0,W),(152,50,1,52,2,30,1,W)],
 [(4,16,1,10,1,0,0,W),(4,40,1,40,2,20,1,W),(150,16,1,0,1,30,0,Y),(150,40,1,30,1,9,0,W)],
 [(0,24,1,10,1,0,0,Y),(0,66,1,40,2,20,1,W),(150,20,1,0,1,30,1,W),(146,50,1,30,1,9,0,Y)],
 [(16,16,1,0,2,10,2,Y),(8,40,1,30,1,40,2,W),(124,16,1,20,2,30,2,C),(140,40,1,50,1,5,2,W)]]
def order(d,b):
    """squares in the order in which the first map shows them, so that neighbours get neighbouring numbers; 0 black, 1 stays free, 2 and 3 are the bar"""
    seq=[]
    for m in [d['first']]+([d['page']] if d['page'] is not None else [])+[x for n,L,e,c in d['parts'] for x in L]:
        for v in m:
            v=int(v)
            if v>=3 and v not in seq: seq.append(v)
    seq+= [v for v in range(3,len(d['sq'])) if v not in seq]; new={0:0,1:2,2:3}; new.update({v:4+i for i,v in enumerate(seq)}); return new
def main(out,D,expect):
    os.environ["NODRAW"]="1"; import data
    rom=bytearray(0x8000); places=[]; free=[k*32 for k in range(1024) if k%256<224 and k>=8]; ch=0; streams=[]
    def put(o): # a list goes into the free bytes
        nonlocal ch
        a=free[ch]; 
        for i in range(0,len(o),8): rom[free[ch]:free[ch]+len(o[i:i+8])]=bytes(o[i:i+8]); ch+=1
        return a
    pages=[None]*6; lists=[]; text=[]; tot=0
    lab=0
    for b,d in enumerate(D):
        new=order(d,b); assert max(new.values())<224; f=np.vectorize(lambda v:new[int(v)]); sq=d['sq']
        for v,i in new.items(): a=b*8192+i*32; rom[a+8:a+32]=shapes(sq[v])[8:]
        first=f(d['first']); st=[(n,[f(x) for x in L],e,c) for n,L,e,c in d['parts']]
        z=set(int(c) for n,L,e,c in st for c in c)
        own=set()
        for i,q in enumerate(PARM[b]): # the figures stay on squares that never change
            for y in range(q[1]>>3,(q[1]+15+7>>3)+1):
                for x in range(q[0]>>3,(q[0]+63+7>>3)+1): assert y*28+x not in z and x<28 and not(y==1 and x>=20),(b,i,x,y)
            q={(y,x) for y in range(q[1]>>3,(q[1]+22>>3)+1) for x in range(q[0]>>3,(q[0]+70>>3)+1)}; assert not own&q,(b,i); own|=q
        pages[b+1]=(b<<5,put(pack(first)))
        if d['page'] is not None: m=f(d['page']); data.words(m,data.WORDS[0 if b==2 else 1]); pages[0 if b==2 else 5]=(b<<5,put(pack(m)))
        L4=[]
        for n,L,e,c in st:
            adr=[put(change(L[x],L[y],c)) for x,y in e]; s,back=script(b,n,len(e)); L4.append((f'l{lab}',[(w,0 if m is None else adr[m]) for w,m in s],back)); lab+=1
        if b==2: L4.append((f'l{lab}',[(w,1) for w in VOICE]+[(255,0)],len(VOICE))); lab+=1
        while len(L4)<4: L4.append(('lnone',None,0))
        lists.append(L4)
    print('lists use',ch*8,'of',len(free)*8)
    db=lambda v:'	.db '+','.join(str(int(x)&255) for x in v)+'\n'; dw=lambda v:'	.dw '+','.join(str(x) for x in v)+'\n'
    t='	.org 0x7C00\nSINE:\n'+db(round(31.5+31.5*math.sin(i*math.pi/32)) for i in range(64))+'SHAPES:\n'+''.join(db(s) for s in FIG)
    sys.path.insert(0,HERE); from font import L as F
    g=lambda c:[0]+[(lambda x:x|x>>1 if c not in 'MNW' else x)(int(h,16)<<2) for h in F[c].split()]
    t+='FONT:\n'+''.join(db(g(c)) for c in data.ORDER)+'DASH:\n'+db(g('-'))
    per=[8739/(110*2**(n/12)) for n in RIFF]; t+='NOTES:\n'+db((~round(p))&63 for p in per)+db((~round(p/2**(7/12)))&63 for p in per)
    t+='PAGES:\n'+''.join(f'	.db {b}\n	.dw {a}\n' for b,a in pages)+'LISTS:\n'+''.join(dw(n for n,s,x in L4) for L4 in lists)+'PARM:\n'+''.join(db((x,y,ax,px,by,py,64+f*16,c)) for q in PARM for x,y,ax,px,by,py,f,c in q)+'EXPECT:'+db(expect)
    t+='lnone:	.db 255\n	.dw 0\n	.db 255\n	.dw 0\n'
    for L4 in lists:
        for n,s,back in L4:
            if s is not None: t+=''.join((f'{n}:' if i==0 else '')+(f'{n}b:' if i==back else '')+f'	.db {w}\n	.dw {a}\n' for i,(w,a) in enumerate(s))+f'	.db 0\n	.dw {n}b\n'
    bd=os.environ.get('BUILD') or tempfile.mkdtemp(); open(bd+'/tables.inc','w').write(t); src=open(HERE+'/play.s').read(); open(bd+'/play.s','w').write(f'PICS	= {PICS}\nGATE	= 15\n'+src)
    subprocess.run(['sdasz80','-l','-o','play.rel','play.s'],cwd=bd,check=True); subprocess.run(['sdldz80','-i','play.ihx','play.rel'],cwd=bd,check=True,stdout=subprocess.DEVNULL)
    top={}; used=set()
    for l in open(bd+'/play.ihx'):
        r=bytes.fromhex(l[1:].strip())
        if r[3]==0 and r[0]:
            a=r[1]<<8|r[2]
            for i in range(r[0]):
                x=a+i; assert x not in used and (x<8 or 0x38<=x<0x3B or x&0x1C00==0x1C00),hex(x); used.add(x); rom[x]=r[4+i]; top[x>>13]=max(top.get(x>>13,0),x)
    print('program up to',{k:hex(v) for k,v in top.items()}); open(out,'wb').write(rom)
if __name__=='__main__':
    p=os.environ.get('PKL',HERE+'/squares.pkl'); e=os.environ.get('EXPECT','0FD37054'); main(sys.argv[1],pickle.load(open(p,'rb')),[int(e[i:i+2],16) for i in (0,2,4,6)])
