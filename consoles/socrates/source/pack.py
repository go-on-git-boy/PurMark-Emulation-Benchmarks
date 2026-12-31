"""pack.py OUT.bin : pictures, music and program -> the 2 MB cartridge. EXPECT=number, LB=how much the pictures may leave out"""
import sys,os,subprocess,tempfile,shutil,numpy as np; from prep import *; from music import RECS
HERE=os.path.dirname(os.path.abspath(__file__)); EX=os.environ.get('EXPECT','7F94DC04'); LB=os.environ.get('LB','125'); W_=tempfile.mkdtemp(); run=lambda *c:subprocess.run(c,cwd=W_,check=True)
Z=[np.load(f'{HERE}/q{n}.npz') for n in 't0123r']; args=[]; pics=[]
for i,z in enumerate(Z):
    o=z['o']; o=o if len(o)==1 else np.delete(o,1,0); pics.append(len(o)); prep(o,z['P'],f'{W_}/{i}'); st=STEPS[i-1] if 0<i<5 else 6
    args+=['tFRCBr'[i],f'{W_}/{i}.pic',f'{W_}/{i}.err',{5:os.environ.get('L5','119500'),6:os.environ.get('L6','146000')}[st] if len(o)>1 else '1e9',{1:os.environ.get('F0','.8')}.get(i,'1') if len(o)>1 else '.01','2']
run('g++','-O3','-ffp-contract=off','-o','enc',HERE+'/enc.cpp'); run('./enc','s.bin','2','128',LB,*args)
if os.environ.get('STATE'): shutil.copy(W_+'/s.bin.state',os.environ['STATE']) # every picture as it should stand in the memory
S=[int(l.split()[2]) for l in open(W_+'/s.bin.txt') if l.split()[1]=='0']; port=lambda b:(b&15)|16|(b>>4)<<5
for f in ('hot.s','crt.s','main.c'): shutil.copy(HERE+'/'+f,W_)
def ihx(f,base,n):
    b=bytearray(b'\xff'*n); top=0
    for l in open(f):
        d=bytes.fromhex(l.strip()[1:])
        if d[3]==0 and d[0]: a=d[1]*256+d[2]-base; assert 0<=a and a+d[0]<=n,(f,hex(a+base)); assert set(b[a:a+d[0]])=={255} or 0,(f,'twice',hex(a+base)); b[a:a+d[0]]=d[4:4+d[0]]; top=max(top,a+d[0])
    return b[:top]
run('sdasz80','-plosgff','hot.rel','hot.s'); run('sdldz80','-n','-i','hot.ihx','hot.rel'); hot=ihx(W_+'/hot.ihx',0xb200,0x800); print('hot',len(hot))
dump=lambda n,b:f'_{n}::\n'+''.join('\t.db '+','.join(map(str,b[i:i+24]))+'\n' for i in range(0,len(b),24))
pal=b''.join(bytes(int(z['P'][y][c]) for c in range(8) for y in range(H)) for z in Z); font=bytes(int(''.join('1' if v else '0' for v in r),2) for g in M.FONT[:64] for r in g)
open(W_+'/defs.inc','w').write(f'HOTLEN = {len(hot)}\n'); open(W_+'/data.s','w').write('\t.module data\n\t.area _CODE\n'+dump('hotb',hot)+dump('PALS',pal)+dump('FONT',font))
A=lambda v:'{'+','.join(map(str,v))+'}'
open(W_+'/tables.h','w').write(f'#define EXPECT 0x{EX}UL\n#define T0 240\n#define TOP 10\n#define LEFT 6\n#define GOLD 7\n#define NX 18\nextern const u8 PALS[],FONT[];\nstatic const u8 STEP[4]={A(STEPS)};\nstatic const u8 PICS[4]={A(pics[1:5])};\nstatic const u8 START[6][3]={{'+','.join(A([port(2+s//16384),s&255,0x40|(s%16384)>>8]) for s in S)+'};\nstatic const u8 ROWS[6]={64,76,88,100,122,138};\n')
run('sdasz80','-plosgff','crt.rel','crt.s'); run('sdasz80','-plosgff','data.rel','data.s'); run('sdcc','-mz80','--std-sdcc99','--opt-code-size','--max-allocs-per-node','20000','--disable-warning','85','-c','main.c')
run('sdcc','-mz80','--no-std-crt0','--code-loc','0x4080','--data-loc','0xbb00','crt.rel','main.rel','data.rel','-o','g.ihx'); p=ihx(W_+'/g.ihx',0x4000,0x4000); print('program',len(p),'pictures',pics)
p=bytearray(p)+b'\xff'*(0x4000-len(p)); assert set(p[0x3ff0:])=={255}; p[0x3ff0:0x3ff4]=b'\xaa\x55\xe7\x18'; mu=RECS+bytes(0x4000-len(RECS)); rom=bytes(p)+mu+open(W_+'/s.bin','rb').read(); assert len(rom)<=1<<21,len(rom)/16384; rom+=b'\xff'*((1<<21)-len(rom)); open(sys.argv[1],'wb').write(rom)
shutil.rmtree(W_)
