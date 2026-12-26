# build.py : part of pack.py: the program and the music, and the file
A2=np.load('arr2.npz'); N3=3000; GA=[float(x) for x in os.environ.get('GAIN','5.6 5.6 4.3 6.4 3').split()]; FART=float(os.environ.get('FART','1.5')); CLK=3579545/32
import re
f=A2['f']; a=A2['a']; no=A2['noise']; vf=A2['vf']; va=A2['va']; sc_=np.array([4]*240+sum([[i]*630 for i in range(4)],[])+[3]*3000)[:3000]; g=np.array(GA)[sc_]
per=np.where(f>0,CLK/np.maximum(f,1),0).round().clip(0,4095).astype(int)
def lv(x): # a loudness 0..1 -> the chip's 16 steps, 3 dB each
    return np.where(x<.004,0,(15+2*np.log2(np.maximum(x,1e-6))).round().clip(0,15)).astype(int)
V=lv(a/a.max()*g*float(os.environ.get('LOUD','.5'))); nz=lv(no/no.max()*g*float(os.environ.get('NOISE','.28'))); fv=np.where(va>.004*va.max(),lv((va/va.max())**.4*10**(-FART*3/20)*.5),0)
V[2,1500:2130]=0 # in CROWD the third voice belongs to the drum and the microphone alone, so nothing of the music stops for a fart
MW=(V[0]<<12|V[1]<<8|V[2]<<4|nz); MW=MW[:1500*2:2]; NW=per.T.reshape(-1); vm=np.arange(1500,1500+630); fv[vm]=np.where(nz[vm//2*2]-2>=fv[vm],0,fv[vm]); FW=(fv[vm]<<12|np.where(fv[vm]>0,(CLK/np.maximum(vf[vm],50)).round().clip(0,4095),0).astype(int))
if os.environ.get('MUTE'): FW=FW*0
def words(v): return ''.join('\tdw '+','.join('$%X'%(int(x)&0xFFFF) for x in v[i:i+16])+'\n' for i in range(0,len(v),16))
CP='\tmvi@ r4,r0\n\tmvo@ r0,r5\n\tswap r0\n\tmvo@ r0,r5\n'*4
EXP=int(os.environ.get('EXPECT','5099F4B1'),16)
ASM=re.sub(r';.*','',open('engine.asm').read()).replace('\tcard\n',CP).replace('EXPECTH','$%X'%(EXP>>16)).replace('EXPECTL','$%X'%(EXP&0xFFFF))
for i,s_ in enumerate(S): ASM+=f'sc{i}:\tdw '+','.join(s_)+'\n'
ASM+='scs:\tdw '+','.join(f'sc{i}' for i in range(6))+'\n'+'dig:\n'+words([val(q,WH,K) for q in DIG])+f'notl:\tdw {NOTL}\nblack:\tdw ${val(0,0,K):X}\n'
ASM+='mlev:\n'+words(MW)+'mnote:\n'+words(NW)+'mfart:\n'+words(FW)+'data0:\n'
def blocks(): # the lists and the pictures, each as one piece
    cur=[]
    for l in TXT:
        if not l.startswith('\t') and cur: yield cur; cur=[]
        cur.append(l)
    yield cur
    for n,b in PATS: yield [n+':','\tdw '+','.join('$%X'%(b[i]|b[i+1]<<8) for i in range(0,8,2))]
# places where a cartridge can't be read (0x8000, 0xC000: the picture chip) or that the console looks at when it starts (0x7000)
HOLES=[(0x7000,0x7100),(0x8000,0x8040),(0xC000,0xC040)]; B=list(blocks()); refs=set().union(*[set(re.findall(r'\b[dp]\d+\b',' '.join(b[1:]))) for b in B])
at=[l for l in ASM.split('\n')]; o,Sy=assemble(ASM+'\n'.join(sum(([b[0]] for b in B),[]))+'\n',cp1610.enc,16); pc=Sy['data0']; assert pc<0x7000; L=[ASM]
for b in B:
    n=sum(l.count(',')+1 for l in b[1:])
    for lo,hi in HOLES:
        if pc<hi and pc+n>lo: pc=hi; L.append(f'\torg ${hi:X}')
    L.append('\n'.join(b)); pc+=n
o,Sy=assemble('\n'.join(L)+'\nromend:\n',cp1610.enc,16); e=Sy['romend']; print('cartridge',e-0x5000,'of',0xB000,'patterns',len(PATS)); assert e<=0x10000,'full'
segs=[(0x50,((e+255)>>8)-1)]
def crc16(d):
    c=0xFFFF
    for b in d:
        c^=b<<8
        for _ in range(8): c=(c<<1^0x1021 if c&0x8000 else c<<1)&0xFFFF
    return c
r=bytes([0xA8,len(segs),len(segs)^255])
for lo,hi in segs:
    d=bytes([lo,hi])+b''.join(o.get(i,0).to_bytes(2,'big') for i in range(lo<<8,(hi<<8)+256)); r+=d+crc16(d).to_bytes(2,'big')
en=[0]*32 # 2 K pieces that can be read
for q in range(0x50>>3,32): en[q]=1
tb=bytes(sum((en[2*i+j])<<(4*j) for j in (0,1)) for i in range(16)); fine=bytes([0x07]*32); r+=tb+fine+crc16(tb+fine).to_bytes(2,'big')
open(sys.argv[1],'wb').write(r); pickle.dump(Sy,open('symbols.pkl','wb'))
