"""make_hs.py : data.bin (song, film, tables) and data.h out of the packed scenes. SCENES=folder with f0..f5"""
import sys,os,subprocess,numpy as np; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'); sys.path.insert(0,T); import make as M
S=os.environ.get('SCENES','.'); W,H,KEEP,R=320,240,40,15; keepn=list(range(1,33))+[48,64,96,128,192,256,512,1200]; data=bytearray()
def put(b,al=4):
    while len(data)%al: data.append(0)
    a=len(data); data.extend(b); return a
def song():
    m=os.environ.get('MUSIC') or T+'/show/out/music.wav'; end=(120+4*315+15)*2*1001/60000; g=os.environ.get('GAIN','0')
    b=subprocess.run(['ffmpeg','-v','error','-i',m,'-t',f'{end:.4f}','-ac','1','-ar','44100','-af',f"volume={g}dB,volume='if(between(t,25,35.5),0.87,1)':eval=frame,alimiter=limit=0.95:level=false,afade=t=out:st={end-.4:.3f}:d=0.4",'-f','s16le','-'],capture_output=True,check=True).stdout
    s=np.frombuffer(b,'<i2').astype(int); return np.minimum(s,32766).astype('<i2').view('<u2')^0x8000
a=song(); so=put(np.concatenate([a,[0x8000]*64,[0xffff]*4]).astype('<u2').tobytes(),4) # it ends with the mark for the end
sc=[]; total=0
for k in range(6):
    d=open(f'{S}/f{k}','rb').read(); n,K,SA,SB,lc,ln,oneA,oneB=map(int,np.frombuffer(d,'<u4',8)); o=32; cA=np.frombuffer(d,'<i4',SA,o); o+=SA*4; cB=np.frombuffer(d,'<i4',SB,o); o+=SB*4; book=d[o:o+K*32]; o+=K*32; o+=n*8; code=d[o:o+lc]; o+=lc; nums=d[o:o+2*ln]
    mv=lambda v:((v//(2*R+1)-R)*W*2+(v%(2*R+1)-R)*2,(v%(2*R+1)-R)&1)
    def recA(v):
        if v==0: return 1,0
        if v<=KEEP: return 0,keepn[v-1]*4
        f,x=mv(v-1-KEEP); return 3+x,f
    def recB(v):
        if v<K: return 0,v*32
        if v<K+3: return 1+(v-K),0
        f,x=mv(v-K-3); return 5+x,f
    def table(c,rec,one,more): # the first 256, then the pages of the codes with two bytes; "more" leads to a page
        t=[rec(v) for v in c[:one]]+[(more,(256+p*256)*8) for p in range(256-one)]+[rec(v) for v in c[one:]]; return np.array(t,'<i4').tobytes(),len(t)
    ta,na=table(cA.tolist(),recA,oneA,2); tb,nb=table(cB.tolist(),recB,oneB,4); assert na<=1280 and nb<=23*256,(na,nb)
    sc.append((put(ta),na,put(tb),nb,put(book),put(code),put(nums),n)); print(k,'pictures',n,'bytes',len(ta)+len(tb)+len(book)+lc+2*ln)
# the check number: what the program reads out of the pictures it drew
def expect():
    num=M.check_number(); ch,ck=int(num[:4],16),int(num[4:],16); s=turn=0
    for k in (4,0,1,2,3):
        P=np.memmap(f'{S}/f{k}.seen','<u4','r').reshape(-1,H,W//2)
        for p in P:
            x=turn*7&127
            for y in range(H): s=(((s<<1|s>>31)&0xffffffff)+int(p[y,x]))&0xffffffff; x=(x+13)&127
            turn=(turn+1)&255
    for p in np.memmap(f'{S}/f5.seen','<u4','r').reshape(-1,H,W//2):
        x=turn*7&127
        for y in range(H): s=(((s<<1|s>>31)&0xffffffff)+int(p[y,x]))&0xffffffff; x=(x+13)&127
    return f'{ch^(s>>16):04X}{(ck+s)&0xffff:04X}'
ex=expect(); open('data.bin','wb').write(data); tx,ty,tw=np.load('txt5.npz')['t']; f=M.FONT
open('data.h','w').write(f'''/* data.h : made by make_hs.py from the Dreamcast show, don't change it */
#ifndef EXPECT
#define EXPECT 0x{ex}u
#endif
#define SONG {so}u
#define TEXT_X {tx*8}
#define TEXT_Y {ty*8}
typedef struct {{ u32 a; u16 na; u32 b; u16 nb; u32 squares,codes,nums; u16 n; }} SCENE;
static const SCENE scenes[6]={{{','.join('{'+','.join(map(str,x))+'}' for x in sc)}}};
static const u8 chars[96][8]={{{','.join('{'+','.join(str(sum(int(b)<<(7-x) for x,b in enumerate(r))) for r in c)+'}' for c in f)}}};
'''); print('data',len(data),'check',ex)
