"""make_acan.py : tables, film, song and data.h out of the packed scenes. SCENES=folder with f0..f5"""
import sys,os,numpy as np; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'); sys.path.insert(0,T); import make as M, film as F, snd, song
S=os.environ.get('SCENES','.'); every=[int(x) for x in os.environ.get('EVERY','3,2,3,4').split(',')]; W,H,COL,N8=256,240,1920,960; keepn=list(range(1,33))+[48,64,96,128,192,256,384,448]; KEEP=40; R=15; MV=31*15
VOICES=int(os.environ.get('VOICES','4')); VOLUME=int(os.environ.get('VOLUME','221')); SONG=int(os.environ.get('SONG','2752'))
mx=lambda v:v%R*2-14
my=lambda v:v//R-R
def place(x,y): return x//8*COL+y*8+x%8 # of a point in the picture memory, x from the square's own column
# kinds: A: 0 stay 1 cut 2 end 3 more 4 to 7 moved. B: the same numbers count on: 8 draw 9 more 10 near 11 split 12 two 13 raw
def scene(k):
    d=open(f'{S}/f{k}','rb').read(); n,K,SA,SB=map(int,np.frombuffer(d,'<u4',4)); o=16; la=np.frombuffer(d,np.uint8,SA,o); o+=SA; lb=np.frombuffer(d,np.uint8,SB,o); o+=SB; book=np.frombuffer(d,np.uint8,K*16,o).reshape(K,16); o+=K*16; fb=np.frombuffer(d,'<f8',SB,o); o+=SB*8; q=np.frombuffer(d,'<i4',-1,o).tolist()
    # squares: the ones with one byte come first in the upper half
    one=[i for i in range(K) if lb[i]==1]; two=[i for i in range(K) if lb[i]==2]; assert len(one)<=2048; at={}; 
    for r,i in enumerate(one+two): at[i]=(r+2048)%4096
    if K<4096: # small scenes: all from the middle on
        assert K<=2048
    B=np.zeros((4096,16),np.uint8); 
    for i in range(K): B[at[i]]=book[i]
    def recA(v): # (kind,value)
        if v==0: return 1,0
        if v<=KEEP: return 0,keepn[v-1]*64
        dx,dy=mx(v-1-KEEP),my(v-1-KEEP); return 4+dx%8//2,place(dx,dy)
    A1=[None]*256; A2=[None]*512; ca={}; one_=[v for v in range(SA) if la[v]==1]; assert len(one_)<=253
    for c,v in enumerate(one_): A1[c]=recA(v); ca[v]=bytes([c])
    end=len(one_); A1[end]=(2,0)
    for p in range(2): A1[254+p]=(3,2048+p*1024) # the second tables lie behind A and B
    for c,v in enumerate([v for v in range(SA) if la[v]==2]): A2[c]=recA(v); ca[v]=bytes([254+(c>>8),c&255])
    # B. Records: left and right
    def recB(v,r): 
        dx,dy=mx(v),my(v); x=dx+4*r; o=x%8; return (11 if o==6 else 10),place(x,dy)
    BL=[0x8000]*512; rec=[]; cb={}; sb=[v for v in range(SB) if lb[v]==1]; pages=(K+255)//256; page=sorted({at[i]>>8 for i in two}); P={p:c for c,p in enumerate(page)}; assert len(sb)+len(P)+2<=256,(len(sb),len(P))
    def sp(r): rec.append(r); return -len(rec) # its number; made to an offset below
    for c,v in enumerate(sb):
        cb[v]=bytes([c])
        if v<K: o_=(at[v]*16-32768); assert 0<=o_<32768; BL[c]=BL[c+256]=o_
        elif v==K: BL[c]=BL[c+256]=sp((12,0))
        elif v==K+1: BL[c]=BL[c+256]=sp((13,0))
        else: BL[c]=sp(recB(v-K-2,0)); BL[c+256]=sp(recB(v-K-2,1))
    c=len(sb)
    for p in page: BL[c]=BL[c+256]=sp((8,(p<<12)-32768)); P[p]=c; c+=1
    for i in two: cb[i]=bytes([P[at[i]>>8],at[i]&255])
    m2=[v for v in range(K+2,SB) if lb[v]==2]; base=[]
    for h in range((len(m2)+255)//256): BL[c+h]=sp((9,('L',h))); BL[c+h+256]=sp((9,('R',h)))
    for j,v in enumerate(m2): cb[v]=bytes([c+(j>>8),j&255])
    assert c+(len(m2)+255)//256<=256
    # the second tables lie below the first records
    sec=[]; 
    for h in range((len(m2)+255)//256):
        for r in (0,1): sec.append([recB(v-K-2,r) for v in m2[h*256:h*256+256]])
    allr=rec[::-1]; low=[]; off={}
    for h,t in enumerate(sec): off[(h//2,'LR'[h&1])]=len(low); low+=t
    full=low+allr; N=len(full); full=[(a,(off[(b[1],b[0])]-N)*4 if isinstance(b,tuple) else b) for a,b in full]
    BL=[b*4 if b<0 else b for b in BL]
    val=lambda t:[x&0xffff for x in t]
    # the codes
    out=bytearray(); starts=[0]; t=i=0; sums=[]; w16=0; bodies=bytearray(); s32=0; first=True
    Lr=lambda b,k:BL[b+256*(k&1)]
    def A(v):
        nonlocal w16
        c=ca[v]; out.extend(c); w16+=A1[c[0]][1]
        if len(c)==2: w16+=A2[(c[0]-254)*256+c[1]][1]
    j=0
    while j<len(q):
        v=q[j]; A(v)
        if v: t+=keepn[v-1] if v<=KEEP else 1; j+=1
        else:
            for u in range(4):
                b=q[j+1+u]; c=cb[b]; out.extend(c); e=Lr(c[0],u)
                if e>=0: w16+=e
                else:
                    r=full[N+e//4]; w16+=r[1]
                    if r[0]==8: w16+=c[1]*16
                    elif r[0]==9: w16+=full[N+(r[1]//4)+c[1]][1]
                    elif r[0]==12: cc=q[j+5+u]; ma=q[j+9+u]; x,y=cc>>8,cc&255; out.extend([x,y,ma>>8,ma&255]); w16+=x*257+y*257+(ma>>8)+(ma&255)
                    elif r[0]==13:
                        X,Y=t//30*8+(u&1)*4,t%30*8+(u>>1)*4; z=PIC[k][i,Y:Y+4,X:X+4]; out.extend(z.tobytes())
            j+=13; t+=1
        if t>=N8: assert t==N8; out.append(end); sums.append(w16&0xffff); w16=0; t=0; i+=1; starts.append(len(out))
    assert i==n
    big=lambda a:np.array(a,dtype=np.int64).astype('>u2').tobytes()
    hd=big([n,N,len(A2)]) ; tab=lambda t:b''.join(big([(x or (2,0))[0],(x or (2,0))[1]&0xffff]) for x in t)
    return dict(n=int(n),K=K,recs=tab(full),A=tab(A1),A2=tab(A2),B=big([b&0xffff for b in BL]),book=B.tobytes(),codes=bytes(out),sums=sums,N=N)
PIC=[np.load(f'idx{k}.npy') for k in range(6)]
NS=[]; film=bytearray(); D=[]; at=[]; sums={}
def put(b):
    while len(film)&1: film.append(0)
    a=len(film); film.extend(b); return a
for k in range(6):
    s=scene(k); NS.append([s['n']]); at.append([put(s['recs']+s['A']+s['B']+s['A2']),s['N'],put(s['book'] if s['K']==4096 else s['book'][32768:32768+s['K']*16]),put(s['codes'])]); at[-1][2]-=0 if s['K']==4096 else 32768; sums[k]=s['sums']; print(k,s['n'],'codes',len(s['codes']),'records',s['N'])
def expect():
    num=M.check_number(); ch,ck=int(num[:4],16),int(num[4:],16); s=0
    for k in (4,0,1,2,3):
        for v in sums[k]: s=((s<<1|s>>31)&0xffffffff)+v & 0xffffffff
    return f'{ch^(s>>16):04X}{(ck+s)&0xffff:04X}'
so=song.song(SONG,float(os.environ.get('GAIN','1'))); sa=put(so.tobytes()); open('film.bin','wb').write(film); ex=expect(); pr,st,nmi,irq=snd.code(VOICES,VOLUME,song.PITCH)
c=lambda b:','.join(map(str,b)); pal=[np.load(f'pal{k}.npy') for k in range(6)]; pb=[c([int(r|g<<5|b<<10) for r,g,b in p]) for p in pal]
lab=F.lab(pal[5]*255/31); ink=lambda q:int(F.near(F.lab(np.array([q],float)*255/31),lab[1:])[0])+1; fg,bg=ink([30,28,25]),ink([3,1,2]); gl=b''.join(np.where(x,fg,bg).astype(np.uint8).tobytes() for x in M.FONT[:64]); tx,ty,tw=np.load('txt5.npz')['t']
D=['/* data.h : made by make_acan.py from the Dreamcast show, don\'t change it */','#define SCREEN_W 256','#define SCREEN_H 240','#define COLS 32','#define STRIDE 32','#define TILE_BYTES 64','#define MAP_BYTES 0','#define TILES 0','#define TILES_A_TICK 1','#define SPARKS 0','#define DARK_TICKS 24','#define FAST_TILES','#define FAST_MAP','#define CONSOLE_C "console_acan.c"','#define BANK 0','#define PAL_BYTES 512',f'#define EXPECT 0x{ex}ul',
 '#define NOTE1 "PICTURES AND SONG FROM A"','#define NOTE2 "4 MB CARTRIDGE. TESTS THE"','#define NOTE3 "PROCESSOR AND THE MEMORY"','#define SPEED_LINE "FULL SPEED: 42 SECONDS"',f'#define TEXT_X {tx}',f'#define TEXT_Y {ty}',f'#define TEXT_W {tw}',f'#define SONG {sa}ul',f'#define SONG_TICKS {SONG}',f'#define LEAD {song.LEAD}',f'#define SND_START {st}',f'#define SND_NMI {nmi}',f'#define SND_IRQ {irq}',
 f'static const unsigned short pictures_in[6]={{{c([s_[0] for s_ in NS])}}};','typedef struct { unsigned long tables; unsigned short n; long book; unsigned long codes; } SCENE;',f'static const SCENE scenes[6]={{{",".join("{%dul,%d,%dl,%dul}"%tuple(a) for a in at)}}};','static const unsigned long film_at[6]={0,1,2,3,4,5};',f'static const unsigned char film_every[4]={{{c(every)}}};',f'static const unsigned char sound_program[{len(pr)+len(pr)%2}] __attribute__((aligned(2)))={{{c(pr)}}};',
 'static const unsigned short palettes_[6][256]={'+','.join('{'+p+'}' for p in pb)+'};','#define palettes ((const unsigned char(*)[512])palettes_)',f'static const unsigned char glyphs[{len(gl)}] __attribute__((aligned(2)))={{{c(gl)}}};']
open('data.h','w').write('\n'.join(D)+'\n'); np.save('sums.npy',np.concatenate([sums[k] for k in (4,0,1,2,3)])); print('film',len(film),'check',ex)
