"""PurMark for the Cassette Vision (uPD777): the program and the shapes -> .bin777 and .ptn777. drawings.pkl holds the scenes as fit.py found them"""
import sys,os,math,pickle,numpy as np
H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_]
from asm777 import Asm,nxt,bin777,ptn777
import art
from fit import Obj
D=pickle.load(open(os.environ.get('DRAW',H_+'/drawings.pkl'),'rb'))
# ---- shapes: letters first, then what the scenes use
ORDER='0123456789ABCDEFIKLMNOPRSTUV '
PAT,P7={},[]
def add7(name,rows): n=len(P7); PAT[name]=n+n//7; P7.append(rows); return PAT[name]
for c in ORDER: s=art.FONT[c]; add7(c,[s[i*5:i*5+5]+'..' for i in range(7)])
add7('spark',art.b('.#..... ###.... .#..... ....... ....... ....... .......'))
add7('kitten',art.b('#.#.... ###.... ###..#. ######. .#####. .#..#.. #....#.'))
P8=[['.'*8]*7 for _ in range(14)]
SOLID=0x73; P8[3]=['#'*8]*7
def rows(m): return [''.join('#' if x else '.' for x in r) for r in m]
seen={}; r8={75:[0x7B,0x72,0x76,0x7A,0x7E],67:[0x71,0x75,0x79,0x7D],59:[0x70,0x74,0x78,0x7C]}
SHIFT8={}
def pattern(o):
    k=(o.kind,o.mask.tobytes(),o.e if o.kind=='R' else 0)
    if k in seen: return seen[k]
    if o.kind=='T': seen[k]=add7('t%d'%len(P7),rows(o.mask))
    else:
        i=r8[o.e].pop(0); P8[i-0x70-(i-0x70)//8]=rows(o.mask); seen[k]=i
    return seen[k]
V={'SY':(0,0),'SX':(0,1),'SP':(0,2),'SC':(0,3),'FR':(12,0),'DF':(12,1),'DI':(12,2),'FY':(12,0),'FE':(12,1),'FP':(12,2)}
def put(h,names):
    for l,n in enumerate(names.split()):
        if n!='-': assert n not in V; V[n]=(h,l)
put(0x1F,'ROW TI TMP TM2'); put(0x1E,'CK CK1 CK2 CK3'); put(0x1D,'T0 T1 FP_ FC'); put(0x1C,'F0 F1 F2 F3'); put(0x1B,'MT MS MK FC_')
put(0x1A,'CNT V1 V2 V3'); put(0x19,'WX WY WA WB'); put(0x18,'SLO TK TL -')
A=Asm(V); A.const=dict(PAT); low,high=[],[]
def text(s):
    s=s.center(12).rstrip(); return ' ; '.join('@SP+%d ; =%d'%(i,PAT[c]) for i,c in enumerate(s) if c!=' ')
low.append('''
init: flags 0 0 ; A=#1 ; fl a ; fr a
  A=#0 ; B=#0 ; C=#0 ; D=#0 ; @ROW
i1: a=>ma ; h-=#1 ; jp i1
  jp far1
''')
low.append('''
row: sk4h ; jp row2 ; jp row          # to the next row of the picture (four lines)
row2: sk4h ; jp row2 ; ret
fstart: skvb ; jp fs2 ; jp fstart     # end of the blank lines, row 0 begins
fs2: @ROW ; =0 ; ret
''')
low.append('''
rec: skb m,#16 ; jp rec2
rec1: jpm 0
rec2: shr m,1 ; js rec1 ; shr a ; ret
sin: jpm 1
''' if 0 else '''
sin: jpm 1
''')
low.append('''
mix: @CK ; m+=a ; NOP ; a=m,1 ; m+=a ; NOP ; a=m,2 ; m+=a ; NOP ; a=m,3 ; m+=a ; NOP ; ret
tick: @FP_ ; m+=#6 ; nop ; skb m,#63 ; jp tk2 ; ret
tk2: m-=#31,2 ; nop ; m-=#31 ; nop ; m-=#1 ; nop ; @FC ; m+=#1 ; nop ; ret
''')
low.append(open(H_+'/music.txt').read())
low.append(f'''
clr: @SP+11                           # empty text line, colour from A
cl1: ={PAT[' ']} ; l 3 ; m=a,2 ; h-=#1 ; jp cl1 ; ret
tset: A=#76 ; B=#6 ; @SY+11
ts1: =126 ; l 1 ; m=a ; l 0 ; a-=b ; nop ; h-=#1 ; jp ts1 ; ret
tline: js row ; @SC+11                 # seven rows with twelve places
ln1: nrm ; m+=#16 ; nop ; h-=#1 ; jp ln1
  @SC ; skb m,#112 ; ret ; jp tline
''')
low.append('''
dig: @TMP ; m=a ; skb m,#7 ; m+=#1 ; nop ; skb m,#15 ; m+=#1 ; nop ; skb m,#23 ; m+=#1 ; nop ; a=m ; ret
hide: @SP+11
hd1: =119 ; h-=#1 ; jp hd1 ; ret
''')
# the rows of a scene: A = how many. Shapes that fly free begin and end by themselves, then all 12 shapes, then the slanted edges
low.append('''
rows: @CNT ; m=a
ro1: @ROW ; a=m ; @FY+1
f1: skne m,a,0 ; jp f2
  skne m,a,1 ; jp f3
f4: h-=#1 ; jp f5 ; jp ro2
f5: h-=#12 ; jp f1 ; jp ro2
f2: b=m,2 ; h-=#12 ; m=b,2 ; h+=#12 ; jp f4
f3: h-=#12 ; l 2 ; =119 ; h+=#12 ; jp f4
ro2: @SY+11
ro3: nrm ; h-=#1 ; jp ro3
  @SLO ; skb m,#1 ; js slope
  js row ; @ROW ; m+=#1 ; nop ; @CNT ; m-=#1 ; nop ; skb m,#0 ; jp ro1 ; ret
'''.replace('f5: h-=#12 ; jp f1 ; jp ro2\n','f5: skb h,#11 ; jp f1 ; jp ro2\n') if 0 else '''
rows: @CNT ; m=a
ro1: @ROW ; a=m ; @FY+1 ; js free ; @FY ; js free
  @SY+11
ro3: nrm ; h-=#1 ; jp ro3
  @SLO ; skb m,#1 ; js slope
  js row ; @ROW ; m+=#1 ; nop ; @CNT ; m-=#1 ; nop ; skb m,#1 ; jp ro1 ; ret
free: skne m,a,1 ; jp f2
  skne m,a,2 ; jp f3
  ret
f2: l 2 ; b=m,2 ; h-=#12 ; m=b,2 ; ret
f3: h-=#12 ; =119 ; ret
slope: @DF+10 ; js sl1 ; @DF+9 ; js sl1 ; @DF+8 ; js sl1
  @DF+5 ; a=m,0 ; m+=a,1 ; ret ; h-=#12 ; m+=#1,1 ; nop ; ret
sl1: l 1 ; B=#0 ; a=m,0 ; m+=a,2 ; jp sl2 ; B=#1
sl2: a=m,1 ; b+=a ; nop ; h-=#12 ; a=m,1 ; a-=b ; jp sl3 ; A=#0
sl3: m=a,1 ; ret
''')
low.append('''
tri: @TMP ; m=a ; A=#63 ; m&=a ; a=m ; B=#31 ; a&=b ; skb m,#32 ; jp tr2 ; ret     # 0..31 up and down again
tr2: b-=a ; nop ; a=b ; ret
fly: @SX+1 ; m=a ; @SX ; ret
''')
low.append('''
keep: @FC ; a=m ; =0 ; @FP_ ; =6 ; ret
''')
def events(objs,groups): return short(raw_events(objs,groups))
def raw_events(objs,groups=[],k0=0):
    """the picture as code: what begins or ends in which row"""
    ev={}
    for v,q in [(None,objs)]+groups:
        for o in q: ev.setdefault(o.y0,[]).append((v,o)); 
    starts={(o.slot,o.y0) for v,q in [(None,objs)]+groups for o in q}
    for v,q in [(None,objs)]+groups:
        for o in q:
            if o.y1<58 and (o.slot,o.y1) not in starts: ev.setdefault(o.y1,[]).append(('off',o.slot))
    sl=0; out=[]; ys=sorted(set(ev)|{58}); n=0
    if ys[0]>0: out.append('A=#%d ; js rows'%ys[0]); ys=[y for y in ys]
    for y,z in zip(ys,ys[1:]):
        r=[None]*4
        L=ev[y]; offs=[e for e in L if e[0]=='off']; ons=[e for e in L if e[0]!='off']
        for _,k in offs: out.append('@SP+%d ; =119'%k)
        prio=lambda o:1 if o.c>7 else 0
        ons.sort(key=lambda e:(e[0] is not None,str(e[0]),e[1].c,e[1].kind))
        for v,o in ons:
            if o.kind=='S': y_,x,p=63,int(o.x)+11,SOLID
            elif o.kind=='R': y_,x,p=y,o.x+11,pattern(o)
            else: y_,x,p=y,o.x+10,pattern(o)
            if x<0: x=0
            a=[2*y_|prio(o),x,p,(o.c&7)*2]
            if v:
                out.append('@%s ; b=m ; A=#%d ; b+=a ; nop'%(v,x)); r[0]=r[1]=None; a[1]=None
            s='@SY+%d'%o.slot
            for i,t in enumerate('ABCD'):
                if a[i] is not None and r[i]!=a[i]: s+=' ; %s=#%d'%(t,a[i]); r[i]=a[i]
            out.append(s+' ; a=>ma')
            if o.slope and not sl: sl=1; out.append('@SLO ; =1')
            if o.slope: d=abs(o.slope); out.append('@FR+%d ; =64 ; @DF+%d ; =%d ; @DI+%d ; =%d'%(o.slot,o.slot,int(d%1*128),o.slot,int(d)))
        out.append('A=#%d ; js rows'%(z-y)); n+=1
    return '\n  '.join(out)
import re
def short(t):
    t=re.sub(r'A=#(\d+) ; js rows',lambda m:'js r%s'%m[1] if int(m[1])<=RN else m[0],t); return re.sub(r'@SP\+(\d+) ; =119',r'js of\1',t)
RN=9
low.append('\n'.join('r%d: A=#%d ; jp rows'%(n,n) for n in range(1,RN+1)))
low.append('\n'.join('of%d: @SP+%d ; jp ofx'%(k,k) for k in range(12))+'\nofx: =119 ; ret')
def scene(name,mode,setup,move,nxt_,key,dv,slope=0):
    o,G=D[name]; 
    return f'''
{name}: js keep ; js hide ; A=#{mode} ; mode a 
  @SLO ; ={slope} ; {setup}
{name}0: js {name}m ; js fstart
  {events(o,[(GV[g],q) for g,q in G])}
  js hide ; js tick ; js fend ; jp {name}0 ; js keep ; @{key} ; m=a ; jp {nxt_}
'''
GV={'chain':'V1','far':'V1','near':'V2','cat':'V1','ear':'V2'}
# ---- title
o,_=D['title']
for q in o: assert q.y1<=46,q.y1
def titlerows():
    global events; q0=min(q.y0 for q in o); t=raw_events(o); a='A=#%d ; js rows'%q0; assert t.startswith(a) or q0==0; assert q0>=8,q0; t=('A=#%d ; js rows'%(q0-8) if q0>8 else 'nop')+t[len(a):]; i=t.rindex('A=#'); return short(t[:i]+'A=#1 ; js rows')
high.append(f'''
main: js tset
  A=#40 ; mode a ; flags 1 1
ti0: js fstart ; A=#12 ; js clr ; {text('PURMARK')} ; js tline ; js row
  js hide ; @ROW ; =8
  {titlerows()}
  js hide ; js tset
  A=#14 ; js clr ; {text('CASSETTE')} ; js tline ; js row
  A=#14 ; js clr ; {text('VISION')} ; js tline
  js hide ; js fend ; nop ; @T1 ; skb m,#11 ; jp toF ; jp ti0
''')
def freeobj(k,x,y,p,c):
    return f'@SX+{k} ; {x} ; @FY+{k} ; {y}'
low.append(f'''
put: @FY ; m=a,0 ; B=#7 ; a+=b ; nop ; m=a,1 ; a-=b ; nop ; a+=a ; nop ; B=#1 ; a|=b ; h-=#12 ; m=a,0 ; ret      # A = row, H = which
''' if 0 else '''
put: l 0 ; m=a,1 ; B=#7 ; a+=b ; nop ; m=a,0 ; a-=b ; nop ; a+=a ; nop ; B=#1 ; a|=b ; h-=#12 ; m=a,0 ; ret
''')
def loose(k,ph,sx,ox,sy,oy):  # a thing that flies: its place comes from two counters
    return f'@WX+0 ; a=m ; '
setf=lambda p,c0,c1:f'@FP ; ={p} ; @FP+1 ; ={p} ; @SC ; ={c0*2} ; @SC+1 ; ={c1*2}'
low.append('''
count: @WX ; m+=#1 ; NOP ; a=m ; @WY ; m+=#2 ; NOP ; ret
two2: js count ; @WX ; a=m ; js tri ; B=#23 ; a+=b ; nop ; @SX ; m=a ; js mix        # two loose things on their ways
  @WY ; a=m ; js tri ; shr a ; B=#8 ; a+=b ; nop ; @FY ; js put
  @WY ; a=m ; js tri ; a+=a ; nop ; B=#24 ; a+=b ; nop ; @SX+1 ; m=a ; js mix
  @WX ; a=m ; js tri ; B=#14 ; a+=b ; nop ; @FY+1 ; js put
  @WX ; a=m ; js tri ; shr a ; shr a ; @V1 ; m=a ; js mix ; ret
''')
low.append(f'''
flightm: js two2 ; ret
racem: @SLO ; =0 ; js two2 ; @WY ; a=m ; js tri ; shr a ; shr a ; @V2 ; m=a ; ret
crowdm: js two2 ; @V1 ; shr m ; @T1 ; skb m,#12 ; ret ; @V2 ; m-=#1 ; jp cm2 ; =0
cm2: ret
battlem: js two2 ; ret
''')
low.append(scene('flight',40,setf(PAT['spark'],7,6)+' ; @T0 ; =0 ; @T1 ; =0','', 'toR','F0',1))
high.append(scene('race',40,setf(PAT['spark'],7,6),'','toC','F1',3,1))
low.append(scene('crowd',40,setf(PAT['spark'],7,6)+' ; @V2 ; =24','','toB','F2',2))
high.append(scene('battle',40,setf(PAT['kitten'],7,6),'','result','F3',5))
def two(v,s,sub='two'): return f'@SP+{s} ; xh ; @{v} ; js {sub}'
low.append('''
two: a=m,0 ; @TM2 ; =0 ; @TMP ; m=a
tw1: @TMP ; skb m,#10 ; jp tw2 ; a=m
tw3: js dig ; xh ; h+=#1 ; m=a,2 ; h-=#1 ; xh ; @TM2 ; a=m ; js dig ; xh ; m=a,2 ; ret
tw2: m-=#10 ; nop ; @TM2 ; m+=#1 ; nop ; jp tw1
hex: a=m,0 ; b=a ; shr b ; shr b ; shr b ; shr b ; @TM2 ; m=b ; B=#15 ; a&=b ; jp tw3
''')
hexd=lambda v,s:two(v,s,'hex')
def result(want):
    ck=[want>>24&127,want>>16&127,want>>8&127,want&127]; cmp_=' ; '.join(f'@{v} ; A=#{c} ; ske m,a ; jp bad' for v,c in zip(('CK','CK1','CK2','CK3'),ck))
    return f'''
result: A=#1 ; fl a ; fr a ; js tset
rs0: js fstart
  A=#12 ; js clr ; {text('MEASURED')} ; js tline ; js row
  A=#2 ; js clr ; {text('FPS       ')} ; {two('F0',5)} ; {two('F1',8)} ; js tline ; js row
  A=#2 ; js clr ; {two('F2',5)} ; {two('F3',8)} ; js tline ; js row
  A=#8 ; js clr ; {text('FULL SPEED')} ; js tline ; js row
  A=#8 ; js clr ; {text('42 SECONDS')} ; js tline ; js row
  A=#14 ; js clr ; {hexd('CK',2)} ; {hexd('CK1',4)} ; {hexd('CK2',6)} ; {hexd('CK3',8)} ; js tline ; js row
  A=#4 ; js clr ; {cmp_} ; {text('SAME RUN')}
bad: nop
  js tline
rs4: skvb ; jp rs4 ; jp rs0
'''
SIN=[round(127*math.sin((i+.5)*math.pi/32)) for i in range(16)]
exec(open(H_+'/notes.py').read())
def build(want):
    A.secs=[]; A.fixed={0:('jp','init'),0x380:0x401,nxt(0x380)|0x400:('jp','main')}; A.preset={'far1':0x380}
    for n,a,t in (('toF',0x780,'flight'),('toR',0x300,'race'),('toC',0x700,'crowd'),('toB',0x280,'battle')):
        hi=a&0x400; A.fixed[a]=0x400 if hi else 0x401; A.fixed[nxt(a)^0x400]=('jp',t); A.preset[n]=a
    for i,k in enumerate(NOTE): A.fixed[0x400|i<<2|3]=('jp','nt%d'%k)
    for k in sorted(set(NOTE)): A.add(1,f'nt{k}: A=#{k} ; ret')
    for s in low: A.add(0,s)
    for s in high: A.add(1,s)
    A.add(1,result(want)); return A.link('init')
if __name__=='__main__':
    want=int(sys.argv[2],16) if len(sys.argv)>2 else 0
    print('shapes',len(P7),'of 98')
    print('words asked: low',sum(1 for h,s in [(0,x) for x in low] for l in s.split('\n') for t in l.split('#')[0:1]) and sum(len([t for t in ' ; '.join(l.split(' #')[0] for l in s.split('\n')).split(' ; ') if t.strip() and t.strip()!='nop']) for s in low),'high',sum(len([t for t in ' ; '.join(l.split(' #')[0] for l in s.split('\n')).split(' ; ') if t.strip() and t.strip()!='nop']) for s in high+[result(0)]))
    rom=build(want); open(sys.argv[1]+'.bin777','wb').write(bin777(rom,'PURMARK CASSETTE VISION V2')); open(sys.argv[1]+'.ptn777','wb').write(ptn777(P7,P8,[])); print('words used',len(rom),'of 2032, free',A.stat)
