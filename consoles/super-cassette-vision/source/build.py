"""build.py OUT.bin [CHECK] : the whole game for the Super Cassette Vision, from show.pkl (scenes.py). Needs python3 with numpy"""
import sys,math,os,pickle,struct,zlib,random
import u7801
from mini import Mini
from asm import assemble
from common import glyph
import numpy as np
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else 0
SHOW={o['name']:o for o in pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'show.pkl'),'rb'))}
STEPS=630
# ---- shapes: 16 by 16 points, 32 bytes: rows in pairs, four points in each half byte
def tile(m):
    r=[int(''.join('1' if q else '0' for q in l),2) for l in np.asarray(m)]; o=[]
    for y in range(0,16,2):
        a,b=r[y],r[y+1]; o+=[(a>>s&15)<<4|b>>s&15 for s in(12,8,4,0)]
    return tuple(o)
def art(rows): m=np.zeros((16,16),bool); [m.__setitem__((y,x),c!='.') for y,l in enumerate(rows) for x,c in enumerate(l)]; return m
class Set: # the shapes of one scene
    def __init__(s): s.t=[]
    def __call__(s,m):
        k=tile(m)
        if k not in s.t and None in s.t: s.t[s.t.index(None)]=k
        if k not in s.t: s.t.append(k)
        return s.t.index(k)
SPARK=art(['','','','','','','','.......##','......####','......####','.......##']); BAR=art(['','','','','','','','XXXXXXXX','XXXXXXXX'])
HEADA=art(['','..X........X....','.XXX......XXX...','.XXXX....XXXX...','.XXXXXXXXXXXX...','XXXXXXXXXXXXXX..','XXXXXXXXXXXXXX..','XXXXXXXXXXXXXX..','XXXXXXXXXXXXXX..','XXXXXXXXXXXXXX..','.XXXXXXXXXXXX...','.XXXXXXXXXXXX...','..XXXXXXXXXX....','.XXXXXXXXXXXX...','XXXXXXXXXXXXXX..','XXXXXXXXXXXXXX..'])
PATCH=[art(['']*7+['.....XXXXX','......XXX']),art(['']*6+['...XXXXXXXXX','..XXXXXXXXXX','....XXXXXXX']),art(['']*4+['...XXXXXXXXXX','.XXXXXXXXXXXXX','XXXXXXXXXXXXXXX','.XXXXXXXXXXXXXX','...XXXXXXXXXX'])]
CANDLE=art(['']*2+['..XX.XX','..XX.XX']+['..XXX.XX']*0+['.XXX.XX.','.XXX.XXX']+['.XXX.XXX']*10); 
TRUSS=art(['X'*16,'.......XX.......','......X..X......','.....X....X.....','....X......X....','...X........X...','..X..........X..','.X............X.','X'*16])
MANN=art(['']*2+['.....XXXX.......','....XXXXXX......','....XXXXXX......','....XXXXXX......','.....XXXX.......','......XX........','...XXXXXXXX.....','..XXXXXXXXXX....','..XXXXXXXXXX....','.XXXXXXXXXXXX...','.XX.XXXXXX.XX...','.XX.XXXXXX.XX...','.XX.XXXXXX.XX...','..XXXXXXXXXX....'])
LEGG=art(['...XXXXXXXX.....','....XXXXXX......','....XXXXXX......','....XXXXXXX.....','...XXXX.XXX.....','...XXX...XXX....','...XXX...XXX....','..XXX....XXX....','..XXX.....XXX...','..XXX.....XXX...','..XX......XXX...','.XXX.......XX...','.XXX.......XX...','.XXXX......XXX..'])
HAIR=art(['....XXXXXX......','...XXXXXXXX.....','...XXXXXXXX.....','...XX....XX.....','...XX....XX.....','...XX....XX.....','...XX....XX.....','..XXX....XXX....','..XX......XX....'])
FACE=art(['']*3+['.....XXXX.......','.....XXXX.......','.....XXXX.......','......XX........'])
GUIT=art(['']*7+['.............XX.','............XX..','..........XX....','........XX......','.....XXXX.......','..XXXXXX........','.XXXXXXX........','.XXXXXX.........','..XXXX..........'])
def big(c): return art(['']+[''.join(('XX' if v>>(4-i)&1 else '..') for i in range(5)) for v in glyph(c) for _ in(0,1)])
def pair(a,b): return art([''.join('X' if v>>(4-i)&1 else '.' for i in range(5))+'...'+''.join('X' if q>>(4-i)&1 else '.' for i in range(5)) for v,q in zip(glyph(a),glyph(b))])
def ent(x,y,c,t): return [y&255,c,x&255,t] # x,y: places on the chip (y already less 2)
def squares(b): # rows 1 to 15 of the chip, columns 3 to 27
    g=np.zeros((32,25),int); g[3:31]=b; return [int(g[2*r,c])<<4|int(g[2*r+1,c]) for r in range(1,16) for c in range(25)]
DATA={}; K={}; BARS=[]
def pack(name,extra=lambda S:[],pre=lambda S:[]):
    o=SHOW[name]; S=Set(); L=[] if 'speakers' in o else [ent(28+x,22+y,c,S(m)) for x,y,c,m in o['S']]; K['N_'+name]=len(L)
    if 'speakers' in o:
        yy,xx=np.mgrid[0:32,0:16]; ring=lambda y,r,k:abs(np.hypot((xx-7.5)*1.5,yy-y)-r)<k; m=ring(5.5,5,.8)|ring(20.5,10.5,.8)|ring(20.5,4.5,.9)|(np.hypot((xx-7.5)*1.5,yy-5.5)<1.5); assert not S.t; S.t=[None]*16; S.t[0],S.t[1]=tile(m[:16]),tile(m[16:]); S.t[2]=S.t[10]=tile(TRUSS); S.t[4]=S.t[12]=tile(HEADA); S.t[6],S.t[7]=tile(MANN),tile(LEGG)
        L[:0]=[ent(28+x,(22+y)|1,14,0) for x,y in o['speakers'] if y>=0]+[ent(28+x,22+y+16,14,1) for x,y in o['speakers'] if y<0]; n0=len(o['speakers']); L[n0:]=[]; L+=[ent(28+x,22+y,c,S(m)) for x,y,c,m in o['S']]; K['FLEND']=len(L)
        L+=[ent(28+x,22+y,15,S(CANDLE)) for x,y in o['candles']]
        for x,y,ha,co,gu in((50,122,12,1,8),(68,126,9,1,15),(120,124,1,2,12),(138,122,12,3,15)): x+=28; y+=22; L+=[ent(x,y|1,co,6),ent(x,y,15 if ha==1 else 11,S(FACE)),ent(x,y,ha,S(HAIR)),ent(x,y,gu,S(GUIT))]
        L+=[ent(29+32*i,22+34,15,2) for i in range(7) if 29+32*i<228]+[ent(21+32*i,22+204,c,4) for i,c in enumerate((9,13,9,13,9,9,13)) if 21+32*i<228]; K['N_'+name]=len(L)
    for nm,e in pre(S): K[nm]=len(L); L+=e
    if 'chain' in o:
        K['CHAIN0']=len(L); K['CHAINP']=len(S.t); n=K['CHAINN']=60
        for k,q in enumerate((o['chain'],o['chain2'])): # the second pose takes the place of the first
            q=q+[[0,0,0,np.zeros((16,16),bool)]]*(n-len(q)); E=[ent(28+x,22+y,c,K['CHAINP']+i) for i,(x,y,c,m) in enumerate(q)]; P=[tile(m) for x,y,c,m in q]
            DATA['CHAINT%d'%k]=sum([[0xFF80+max(0,min(13,(y+8)>>4)),28+x] for x,y,c,m in q],[])
            if k: DATA['CHAINL']=sum(E,[]); DATA['CHAINS']=sum(map(list,P),[])
            else: L+=E; S.t+=P
    for i,g in enumerate(o['groups']):
        n=g['n']; at=len(L); K[f'{name}{i}']=at; fr=[]
        for k,f in enumerate(g['frames']):
            f=sorted(f,key=lambda s:0); q=sum([[s[0],s[1],s[2],S(s[3])] for s in f],[]); q+=[0,0,0,0]*(n-len(f)); DATA[f'FR_{name}{i}_{k}']=q
        L+= [[0,0,0,0]]*n; F=g['F']; DATA[f'PA_{name}{i}']=sum([[g['X'][j]&254|F[j]&1,g['Y'][j]&254|F[j]>>1&1] for j in range(len(F))],[])
        DATA.setdefault('GROUPS',{})[(name,i)]=(at,n,len(g['frames']))
    for nm,e in extra(S): K[nm]=len(L); L+=e; BARS.append(K[nm]) if nm=='BAR_' else None
    while len(L)%4: L.append([0,0,0,0])
    K['T_'+name]=len(S.t); K['L_'+name]=len(L)//4; DATA['TI_'+name]=sum(map(list,S.t),[]); DATA['LI_'+name]=sum(L,[]); DATA['BG_'+name]=squares(o['B'])
    print(name,'shapes',len(L),'patterns',len(S.t)); assert len(L)<=128 and len(S.t)<=128
barline=lambda S:('BAR_',[ent(168+8*i,30,0,S(BAR)) for i in range(6)])
def text(S,t,y,c): # letters in pairs, in the middle
    t=t if len(t)%2==0 else t+' '; x=126-len(t)*4; return [ent(x+8*i,y,c,S(pair(t[i],t[i+1]))) for i in range(0,len(t),2) if t[i:i+2]!='  ']
pack('TITLE',lambda S:[('TX_',[ent(70+16*i,32,12,S(big(c))) for i,c in enumerate('PURMARK')]+text(S,'EMULATION BENCHMARKS',50,15)+text(S,'SUPER CASSETTE VISION',194,15)+text(S,'YOU ARE BEING MEASURED',208,11)+text(S,'VERSION 2',226,14))])
pack('FLIGHT',lambda S:[barline(S),('SPF',[ent(0,0,c,S(SPARK)) for c in(15,9)])])
pack('RACE',lambda S:[barline(S),('SPR',[ent(0,0,c,S(SPARK)) for c in(15,12)])],lambda S:[('PT0',[ent(0,0,10,S(p)) for p in PATCH+PATCH[:2]])])
R=random.Random(4); HEADC=[R.choice((9,13,13,9,14,13,9,15)) for _ in range(52)]
pack('CROWD',lambda S:[('HEAD0',[ent(22+16*i+(j&1)*8 if 22+16*i+(j&1)*8<226 else 0,184+16*j,HEADC[j*13+i],S(HEADA)) for j in range(4) for i in range(13)]),barline(S)])
pack('BATTLE',lambda S:[barline(S),('SPB',[ent(0,0,c,S(SPARK)) for c in(12,9)])])
S_=Set(); K.update(PATCH0=0)
def find(name,m): t=DATA['TI_'+name]; k=list(tile(m)); return next(i for i in range(len(t)//32) if t[32*i:32*i+32]==k)
K.update({f'PATCH{i}':find('RACE',p) for i,p in enumerate(PATCH)})
# ---- letters of the result page: 8 by 8, rows in pairs: left and right half
LT=" 0123456789ABCDEFGHIKLMNOPRSTUVWXY.:"; FO=[[v<<2 for v in glyph(c)]+[0] for c in LT]
FA=[[(f[2*k]>>4)<<4|f[2*k+1]>>4 for k in range(4)] for f in FO]; FB=[[(f[2*k]&15)<<4|f[2*k+1]&15 for k in range(4)] for f in FO]
STR=["YOU HAVE BEEN MEASURED","SCENE  GAME FPS  LOWEST","FLIGHT","RACE","CROWD","BATTLE","FULL SPEED: 42 SECONDS","THAT IS ALL OF YOU.","SAME RUN CHECK","AS IT SHOULD BE","NOT AS IT SHOULD BE","SUPER CASSETTE VISION","PURMARK      VERSION 2"]
GR=DATA.pop('GROUPS')
def upd(name): # the figures of a scene: each one is put twice in six steps, the second time half way to its next place
    o=''
    for i in range(sum(1 for n,_ in GR if n==name)):
        o+=f"        if ph=={i%3}: g_{name}{i}(0)\n        if ph=={i%3+3}: g_{name}{i}(1)\n"
    return o
FUN=''
for (n,i),(at,c,fr) in GR.items():
    FUN+=f'''
def g_{n}{i}(half):
    asm("lxi hl,PA_{n}{i}")
    where()
    if gx!=0 and half!=0 and hx!=0: gx=((gx>>1)+(hx>>1))&254; gy=((gy>>1)+(hy>>1))&254
    sum(gx); sum(gy)
    if fr_==0: asm("lxi hl,FR_{n}{i}_0")
'''+''.join(f'    if fr_=={k}: asm("lxi hl,FR_{n}{i}_{k}")\n' for k in range(1,fr))+f'''    asm("lxi de,{0x3200+4*at}")
    asm("mvi c,{c-1}")
    put()
'''
SRC=FUN+'''
def sum(a):
    c0=((c0<<1)|(c0>>7))^a; c1=c1+c0; c2=((c2<<1)|(c2>>7))^c1; c3=c3+c2
def letter(ch,co,ly):
    ch=ch<<2
    for k in range(4):
        yy=ly+(k<<1); t=M12[yy>>4]+(co>>1); lo_=(t<<5)|((yy&14)<<1)|((co&1)<<1); hi_=(t>>3)+0x20; t=FA[ch+k]; poke(); lo_=lo_+1; t=FB[ch+k]; poke()
def say(sn,co,ly):
    i=SP_[sn]
    while 1:
        a=TXT[i]; i+=1
        if a==255: break
        letter(a,co,ly); co+=1
def wait_(n):
    while n!=0:
        due=tick
        while tick==due: vb()
        n-=1
def hexa(n,co): letter((n>>4)+1,co,96); letter((n&15)+1,co+1,96)
def sprk(c,at):
    # two sparks that rise
    a=(step+c)&127; b=(SIN8[(step+c)&255]>>4)&14
    asm("nop")
def flight():
    if sth==1 and step==59: swap()
    for i in range(14): OFF[i]=(asr(SIN8[(step+step+(i<<3))&255],5)&254)+(asr(SIN8[(step+32)&255],5)&254)
    chain(); sum(OFF[step&7])
    a=(step<<1)&254; b=SIN8[step&255]>>3; spot(SPF,60+b+(b&1),232-a); spot(SPF+1,200-b-(b&1),250-((step+90)<<1&254))
def race():
    if step&1:
        for i in range(5):
            a=((step>>1)+MUL25[i])&127; b=PATY[a]; t=PATCH0
            if a>=56: t=PATCH1
            if a>=88: t=PATCH2
            patch(PT0+i,PATX[a],b,t)
    a=(step+step)&254; spot(SPR,(step>>1)&126|64,230-a); spot(SPR+1,200-(a>>2)&254,250-a)
def crowd():
    # they laugh: every row in its turn, neighbours one after the other
    a=step&3; b=(step>>4)&1
    if (step>>7)&1: b=0
    row(a,b)
def battle():
    a=(step+step+step)&254; spot(SPB,60+(a>>2)&254,220-a); spot(SPB+1,190-(a>>2)&254,240-a)
    if (step&7)==0: flames((step>>3)&1)
def bars():
    bar+=1
    if bar==105: bar=0; poke2(gone); gone+=1
def scene():
    song=0; clear(); asm("lxi hl,CHAINT0"); asm("shld cht")
    if sc==0: asm("lxi hl,D_FLIGHT")
    if sc==1: asm("lxi hl,D_RACE")
    if sc==2: asm("lxi hl,D_CROWD")
    if sc==3: asm("lxi hl,D_BATTLE")
    load(); song=1
    gone=GONE[sc]; bar=0; total_h=0; total_l=0; step=0; sth=0; ph=0; at=0; low=255; sec=0; got=0; vb1_(); last=tick; due=tick
    while 1:
        if sc==0: flight()
        elif sc==1:
            race()
UPDRACE
        elif sc==2:
            crowd()
UPDCROWD
        else:
            battle()
UPDBATTLE
        bars(); ph+=1
        if ph==6: ph=0; at+=2
        due+=1
        if neg(due-tick): due=tick
        while tick!=due: vb()
        a=tick-last; last=tick; total_l=total_l+a
        if total_l<a: total_h+=1
        got+=1; sec=sec+a
        if sec>=60:
            sec-=60
            if got<low: low=got
            got=0
        step+=1
        if step==0: sth+=1
        if step==118 and sth==2: break
    song=0; divide(); D1[sc]=q0; D2[sc]=q1; D3[sc]=q2; D4[sc]=low
def main():
    tick=0; song=0; c0=0; c1=0; c2=0; c3=0; beat=0; nstep=0
    clear(); asm("lxi hl,D_TITLE"); load(); song=1; wait_(TITLEW); song=0
    for sc in range(4): scene()
    song=0; clear(); page()
    say(0,1,4); say(1,0,20)
    for sc in range(4):
        b=32+(sc<<3)+(sc<<2); say(2+sc,0,b); letter(D1[sc]+1,9,b); letter(D2[sc]+1,10,b); letter(POINT,11,b); letter(D3[sc]+1,12,b)
        a=D4[sc]; t2=0
        while a>=10: a-=10; t2+=1
        dg=a; letter(t2+1,19,b); letter(dg+1,20,b)
    say(6,1,84); say(8,0,96); hexa(c0,15); hexa(c1,17); hexa(c2,19); hexa(c3,21)
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: say(9,0,108)
    else: say(10,0,108)
    say(11,1,128); say(12,1,140)
    while 1: vb()
'''
for n in('RACE','CROWD','BATTLE'): SRC=SRC.replace('UPD'+n+'\n',upd(n).replace('        if','            if'))
SRC=SRC.replace('''    a=(step+c)&127; b=(SIN8[(step+c)&255]>>4)&14
    asm("nop")
''','    pass\n')
FAR_={}
m=Mini(u7801.Cpu(far=FAR_)); m.array(OFF=14,D1=4,D2=4,D3=4,D4=4)
m.c.extern=dict(where=[],put=[],poke=[],poke2=["n"],chain=[],swap=[],spot=["n","x","y"],patch=["n","x","y","t"],row=["r","b"],flames=["k"],clear=[],load=[],page=[],vb1_=[],vb=[],divide=[])
for f,a in m.c.extern.items(): m.var(*[f"{f}_{q}" for q in a])
m.var("tick","t","hi_","lo_","song","beat","nstep","q0","q1","q2","total_h","total_l","sc","r0","r1","r2","r3","gx","gy","hx","hy","fr_","at","step","ld0","ld1","cht","cht_")
m.consts(**K,TITLEW=int(os.environ.get('TITLEW','240')),POINT=LT.index("."),**{f"E{i}":EXP>>(24-8*i)&255 for i in range(4)})
T=m.table
T("FA",sum(FA,[])); T("FB",sum(FB,[])); T("M12",[12*i for i in range(10)]); TX=[];SP=[]
for s in STR: SP.append(len(TX)); TX+=[LT.index(c) for c in s.replace(':',':')]+[255]
assert len(TX)<256,len(TX); T("TXT",TX); T("SP_",SP)
T("SIN8",[127*math.sin(a*math.pi/128) for a in range(256)]); T("MUL25",[25*i for i in range(5)]); T("GONE",BARS)
# the road: marks come from far (62 per cent of the height) to near
z=lambda a:1/(1.02-a/128)**1.0; zz=[(z(a)-z(0))/(z(127)-z(0)) for a in range(128)]; zz=[(1/(1.12-a/127)-1/1.12)/(1/.12-1/1.12) for a in range(128)]
T("PATY",[int(122+118*v)&254 for v in zz]); T("PATX",[int(132-22*v)&254 for v in zz])
RIFF=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11]; per=lambda n:max(20,min(255,round(1.5e6/32/(220*2**(n/12)))))
T("NOTES",[per(n) for n in RIFF]); T("NOTE5",[per(n+7) for n in RIFF])
T("ROWY",[40,60,80,96,112,132,154,170,196,212]); T("ROWC",[12,6,15,15,15,9,15,15,14,14]); T("NUM",[(STEPS*600)&255,(STEPS*600)>>8&255,(STEPS*600)>>16])
fl=[i for i in range(K['FLEND']) if DATA['LI_BATTLE'][4*i+1]==12 and 100<DATA['LI_BATTLE'][4*i]][:12]; T("FLAME",[4*i+1&255 for i in fl]+[0]); FLHI=[0x3200+4*i+1 for i in fl]
m.code(SRC)
A=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'chip.s')).read().replace('FLAMELIST',' '.join(f"\n\tmov {a},a" for a in FLHI))
D="DRUMV = 5\nTONEV = 8\nCHAINN = %d\nCHAIN0 = %d\nCHAINP = %d\nHEAD0 = %d\n"%(K["CHAINN"],K["CHAIN0"],K["CHAINP"],K["HEAD0"]); w=0xFF80
for n,l in m.vars: D+=f"{n} = {w}\n"; w+=l
print("fast memory",w-0xFF80,"of 128"); assert w<=0x10000
by=lambda n,v:f"{n}:"+"".join("\tdb "+",".join(str(int(q)&255) for q in v[i:i+16])+"\n" for i in range(0,len(v),16))
tb="".join((f"\talign 256\n" if len(v)>128 else f"\troom {len(v)}\n")+by(n,v) for n,v in sorted(m.tab.items(),key=lambda t:-len(t[1])))
for n in SHOW: tb+=f"D_{n}:\n\tdw TI_{n},{K['T_'+n]},LI_{n},{K['L_'+n]},BG_{n}\n"
tb+="".join(by(n,v) for n,v in DATA.items())
t=D+open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'start.s')).read()+u7801.tidy(m.text())+A+tb+"end0:\n"
o,S=assemble(t,u7801.enc,big=False)
print("program and pictures",S["end0"]-0x8000,"of 32512"); assert S["end0"]<=0xFF00
B=bytes(o.get(a,255)&255 for a in range(0x8000,0x10000)); open(sys.argv[1],"wb").write(B)
# the same for the emulator EmuSCV, which wants to be told what is in an unknown cartridge: one part of 32 KB at 0x8000, the same in all four banks
open(os.path.splitext(sys.argv[1])[0]+".cart","wb").write(b"EmuSCV\x19\x84\x07\x17CART"+struct.pack("<BB6HI",1,1,0xF161,0,0,0,0,0,zlib.crc32(B*4))+B)
