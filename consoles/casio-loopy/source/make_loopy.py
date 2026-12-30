"""make.py : film, song and data.h out of the packed scenes, then the cartridge. SCENES=folder with f0..f5"""
import sys,os,subprocess,zipfile,numpy as np; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'); sys.path.insert(0,T); import make as M, film as F
S=os.environ.get('SCENES','.'); G=os.environ.get('G','.'); every=[2,2,2,3]
def song():
    """the riff of RIFFAGE on a fuzzy guitar with bass and drums, and the microphone's own voice, 60 steps a second"""
    R=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11]; ev={}; used=set()
    SO=os.environ.get('SOLO')
    def note(t,c,n,l):
        if SO and str(c) not in SO: return
        ev.setdefault(t,[]).append((1,bytes([0x90|c,n,100]))); ev.setdefault(t+l,[]).append((0,bytes([0x80|c,n,0]))); used.add((c,n))
    z=np.load(T+'/show/notes.npz'); va,vf=z['va'],z['vf']; far=[]; t=1500
    while t<2130:
        if va[t]>.05*va.max():
            e=t
            while e<2130 and va[e]>.05*va.max(): e+=1
            if e-t>=8: far.append((t,e,vf[t:e].max()))
            t=e
        t+=1
    for i in range(2740//20):
        t=i*20; n=45+R[i%32]
        if t>=2740: break
        g=n; note(t,1,g,18); note(t,1,g+7,18); note(t,1,g+12,18); note(t,2,n-12,18); note(t,2,n,18)
        for k in ((36,37) if i%4 in (0,3) else (40,41) if i%4==2 else (46,)): note(t,0,k,8)
        note(t+10,0,46,8)
    for a,b,f in far: note(a,3,int(np.clip(round(69+12*np.log2(f/2/440)),36,52)),b-a)
    o=bytearray(); last=0
    for t in sorted(ev):
        b=b''.join(x for _,x in sorted(ev[t],key=lambda q:q[0])); d=t-last; last=t
        while d>200: o+=bytes([200,0]); d-=200
        o+=bytes([d,len(b)])+b
    return bytes(o)+b'\xff\0',b''.join(bytes([0x80|c,n,0]) for c,n in sorted(used))
film=bytearray(); at=[]; tot=0
def expect():
    ch=ck=0; num=M.check_number(); ch,ck=int(num[:4],16),int(num[4:],16); s=0
    for k in (4,0,1,2,3):
        a=np.fromfile(f'{S}/f{k}.sym',np.uint16).reshape(-1,2).astype(np.int64).tolist()
        for q,v in a: s=(s+v)&0xffffffff if q else (s*2+v+(s>>31))&0xffffffff
    return f'{ch^(s>>16):04X}{(ck+s)&0xffff:04X}'
pics=[]
for k in range(6): d=open(f'{S}/f{k}','rb').read(); film+=bytes(-len(film)%4); at.append(len(film)); film+=d; pics.append(int.from_bytes(d[:4],'big'))
open(G+'/film.bin','wb').write(film); so,used=song(); ex=expect()
c=lambda b:','.join(map(str,b)); pal=[np.load(f'pal{k}.npy') for k in range(6)]; pb=[b''.join(int(r|g<<5|b<<10).to_bytes(2,'big') if os.environ.get('BGR') else int(r<<10|g<<5|b).to_bytes(2,'big') for r,g,b in p) for p in pal]
lab=F.lab(pal[5]*255/31); ink=lambda q:int(F.near(F.lab(np.array([q],float)*255/31),lab[1:])[0])+1; fg,bg=ink([30,28,25]),ink([3,1,2]); gl=b''.join(np.where(x,fg,bg).astype(np.uint8).tobytes() for x in M.FONT[:64]); tx,ty,tw=np.load('txt5.npz')['t']
keep=list(range(1,33))+[48,64,96,128,192,256,512,896]; mv=[dy*256+dx for dy in range(-15,16) for dx in range(-15,16)]
D=['/* data.h : made by make_loopy.py from the Dreamcast show, don\'t change it */','#define SCREEN_W 256','#define SCREEN_H 224','#define COLS 32','#define STRIDE 32','#define TILE_BYTES 64','#define MAP_BYTES 0','#define TILES 0','#define TILES_A_TICK 1','#define SPARKS 0','#define FAST_TILES','#define FAST_MAP','#define CONSOLE_C "console_loopy.c"','#define BANK 0','#define PAL_BYTES 512',f'#define EXPECT 0x{ex}ul',
 '#define NOTE1 "PICTURES AND NOTES FROM"','#define NOTE2 "A 4 MB CARTRIDGE. TESTS"','#define NOTE3 "PROCESSOR, PICTURE CHIP"','#define SPEED_LINE "FULL SPEED: 42 SECONDS"',f'#define TEXT_X {tx}',f'#define TEXT_Y {ty}',f'#define TEXT_W {tw}',f'#define KEEPS {len(keep)}',
 f'static const unsigned short pictures_in[6]={{{c(pics)}}};',f'static const unsigned long film_at[6]={{{c(at)}}};',f'static const unsigned char film_every[4]={{{c(every)}}};',f'static const unsigned short keeps[{len(keep)}]={{{c(keep)}}};',f'static const short moves[{len(mv)}]={{{c(mv)}}};',f'static const unsigned char song[{len(so)}]={{{c(so)}}};',f'static const unsigned char used_notes[{len(used)}]={{{c(used)}}};',f'static const unsigned char programs[4]={{{os.environ.get("PROG","39,89,80,57")}}};',
 'static const unsigned char palettes[6][512] __attribute__((aligned(4)))={'+','.join('{'+c(p)+'}' for p in pb)+'};',f'static const unsigned char glyphs[{len(gl)}] __attribute__((aligned(4)))={{{c(gl)}}};']
open(G+'/data.h','w').write('\n'.join(D)+'\n'); print('film',len(film),'song',len(so),'check',ex)
