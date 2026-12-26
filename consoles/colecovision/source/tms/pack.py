"""pack.py OUT.col : film.pkl, the two still pages and the program into a cartridge of 1 MB (MegaCart: 63 banks of 16 K at C000, the last one fixed at 8000)"""
import pickle,sys,os,subprocess,tempfile,shutil,numpy as np
from conv import *
HERE=os.path.dirname(os.path.abspath(__file__))
R=pickle.load(open(HERE+'/film.pkl','rb')); P=np.load(HERE+'/pages.npz')
BANK=16384; banks=[bytearray(b'\x00'*16)]  # the first bytes must not look like a start
def room():
    if len(banks[-1])>=0x3F80: banks.append(bytearray())
def put(b): room(); at=(len(banks)-1,len(banks[-1])); banks[-1]+=b; assert len(banks[-1])<=0x3FC0; return at
def sign(b):
    m=0x80 if b[:8]==bytes(8) else 0; col=bytes([b[8]])
    for i in range(1,8):
        if b[8+i]!=b[7+i]: m|=0x80>>i; col+=bytes([b[8+i]])
    return bytes([m])+(b'' if m&0x80 else b[:8])+col
starts=[]
for tiles,out in R:
    where={}
    def load(k,sl,u):
        a=0x4000|k<<11|sl<<3
        if u in where:
            bk,off=where[u]; put(bytes([a&255,a>>8|0x80,bk,off&255,0xC0|off>>8]))
        else:
            d=sign(tiles[u]); room(); bk,off=put(bytes([a&255,a>>8])+d); where[u]=(bk,off+2)
    room(); starts.append((len(banks)-1,len(banks[-1])))
    for l,names,inpl in out:
        assert len(inpl)<256
        put(bytes([len(l)&255])); put(bytes([len(l)>>8]))
        for k,sl,u,_ in l: load(k,sl,u)
        runs=[]
        for c,s in names:
            if runs and c==runs[-1][0]+len(runs[-1][1]) and len(runs[-1][1])<32: runs[-1][1].append(s)
            else: runs.append((c,[s]))
        for c,v in runs: a=0x4000|0x1800+c; put(bytes([len(v),a&255,a>>8])+bytes(v))
        put(b'\x00'); put(bytes([len(inpl)]))
        for k,sl,u,_ in inpl: load(k,sl,u)
data=len(banks); assert data<=61,('film too big',data)
while len(banks)<61: banks.append(bytearray())
for k in ('title','res'):
    b,F,Bk=two(P[k]); p=np.packbits(b,axis=-1)[...,0]; c=(F<<4|Bk).astype(np.uint8)
    tab=lambda a:a.reshape(24,8,32).transpose(0,2,1).reshape(-1).astype(np.uint8).tobytes()
    banks.append(bytearray(tab(p)+tab(c)))
print('film in',data,'banks of 61,',sum(map(len,banks[:data])),'bytes')
# the program
B=tempfile.mkdtemp(); [shutil.copy(HERE+'/g/'+f,B) for f in os.listdir(HERE+'/g')]
exec(open(HERE+'/tables.py').read())
open(B+'/tables.h','w').write(TABLES+'static const u8 START[4][3]={'+','.join('{%d,%d,%d}'%(b,o&255,0xC0|o>>8) for b,o in starts)+'};\n')
def run(*a): subprocess.run(a,cwd=B,check=True)
run('sdasz80','-plosgff','hot.rel','hot.s'); run('sdasz80','-plosgff','logic.rel','logic.s')
run('sdcc','-mz80','--opt-code-speed','--max-allocs-per-node','20000','--disable-warning','85','--disable-warning','110','--disable-warning','126',*(["-DEXPECT="+os.environ["EXPECT"]] if "EXPECT" in os.environ else []),*os.environ.get("DEFS","").split(),'-c','main.c')
run('sdcc','-mz80','--no-std-crt0','--code-loc','0x8100','--data-loc','0x7000','hot.rel','main.rel','logic.rel','-o','game.ihx')
last=bytearray(b'\xff'*BANK); top=0
for l in open(B+"/game.ihx"):
    r=bytes.fromhex(l[1:])
    if r[3]==0 and r[0] and r[1]>=0x80: a=(r[1]<<8|r[2])-0x8000; assert 0<=a<BANK,hex(a+0x8000); last[a:a+r[0]]=r[4:4+r[0]]; top=max(top,a+r[0])
mp=open(B+'/game.map').read(); 
print('program',top,'of',BANK,' '.join(l.strip() for l in mp.split('\n') if l.strip().startswith(('_DATA ','_BSS ','_INITIALIZED '))))
rom=b''.join(bytes(b)+b'\xff'*(BANK-len(b)) for b in banks)+last; assert len(rom)==64*BANK and rom[:2] not in (b'\x55\xaa',b'\xaa\x55')
open(sys.argv[1],'wb').write(rom); shutil.rmtree(B)
