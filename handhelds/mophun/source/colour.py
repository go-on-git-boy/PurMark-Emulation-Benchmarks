# colour.py W,H,HZ,PACE,NAME SCALE FORMAT OUT.c [CHECK] [ONLY] : the logic of the small game as C, with its pictures in colours for colour.h
# SCALE: how many points of the screen one point of the game takes (1 or 2). FORMAT: rgb565, rgb332, or index (a byte for each point and a table of up to 256 colours)
import sys,os,ast
here=os.path.dirname(os.path.abspath(__file__)); src_=open(os.path.join(here,'gen.py')).read(); S_=int(sys.argv[2]); FORM=sys.argv[3]; OUT=sys.argv[4]; sys.argv[2:5]=['-']
exec(src_[:src_.index('open(sys.argv[2],"w")')].replace('m.code(logic(','TREE=ast.parse(logic('))
SKIP={'text_','fill_','name_','land_','hexa_','road__','floor__','maze__','page_'}; TREE.body=[f for f in TREE.body if f.name not in SKIP]
for k in('LAND','LH','LL','HILLS','PICS','BIG','FONT','FLOOR','MESH','DARK','FIELD','PALE','WALLA','WALLB','FLOORA','BIT','LEFT'): tab.pop(k,None)
m.code(ast.unparse(TREE))
def shade(a,b,t,n): return sum(((a>>s&255)+((b>>s&255)-(a>>s&255))*t//max(1,n))<<s for s in(0,8,16))
six=lambda c: c>>19<<11|(c>>10&63)<<5|c>>3&31
PALX=[]; NAMES_={}
def fixed(n,cs): NAMES_[n]=len(PALX); PALX.extend(cs)
DK=0x182030; T3=FORM=='rgb332'; run=lambda a,b,n: [shade(a,b,i,n-1) for i in range(n)]
fixed('SKY',run(0x3878d8,0xb8e0f8,8)); fixed('FA',run(0x58a048,0x388838,8)); fixed('FB',run(0x88c060,0x68b048,8)); a_=run(0x302830,0xe09060,16); b_=run(0x282430,0xa86850,16); fixed('WA',a_); fixed('WB',b_); fixed('WAD',[shade(c,DK,1,3) for c in a_]); fixed('WBD',[shade(c,DK,1,3) for c in b_])
fixed('CEIL',run(0x203050,0x181838 if T3 else 0x101828,5)); fixed('GRND',run(0x302830 if T3 else 0x302820,0x786850,5)); fixed('DARK_',[DK]); fixed('WHITE',[0xffffff]); fixed('BARE',[0x405070]); fixed('BARF',[0xffd040]); fixed('GA',[0x58a048]); fixed('GB',[0x70b850]); fixed('RA',[0x606470]); fixed('RB',[0x686c78]); fixed('EA',[0xf0f0f0]); fixed('EB',[0xd03828]); fixed('SLA',[0xc8b890]); fixed('SLB',[0xd8c8a0]); fixed('SLD',[0xa89878]); fixed('SLL',[0xe8dcb8])
BODY=dict(tree=(0x48b040,0x287830),car=(0xf05848,0xa82020),ufo=(0xd0e0f0,0x7890b0),ship=(0xf8f8ff,0x7088c0),cloud=(0xffffff,0xd8ecfa),shot=(0xfff080,0xf09020),dot=(0xfff080,0xf09020),boom=(0xfff080,0xf05010),me=(0xffd848,0xe08818),man0=(0x70a8ff,0x3058c0),man1=(0xffa070,0xc04838),fan=(0xc080e0,0x7038a0),rob=(0x90d8c8,0x307868))
def index(c):
    c=c&0xf8fcf8
    if c not in PALX: PALX.append(c)
    return PALX.index(c)
THREE=[(v,(v>>5)*255/7,(v>>2&7)*255/7,(v&3)*85) for v in range(1,256)]; three=lambda c: min(THREE,key=lambda q: 3*(q[1]-(c>>16))**2+5*(q[2]-(c>>8&255))**2+2*(q[3]-(c&255))**2)[0] # 0 stays free, it can mean: nothing here
val=lambda c: six(c) if FORM=='rgb565' else three(c) if FORM=='rgb332' else index(c)
def painted(c,name):
    base=next(v for k,v in BODY.items() if name.startswith(k)); full=[y for y,r in enumerate(c) if any(v!=' ' for v in r)]; top,n=full[0],full[-1]-full[0]; edge=0xa0c8e0 if name=='cloud' else 0xffffff if name in('shot','dot') else 0xc03010 if name.startswith('boom') else DK
    return [[None if v==' ' else edge if v=='#' else 0x906038 if name.startswith('tree') and y>top+n*7//10 and name!='treed' else shade(*base,(y-top)*8//(n+1),7) for v in r] for y,r in enumerate(c)]
data=[]; begin=[]
for i,n in enumerate(PN): # each line: how many pieces, then for each piece: points to skip, how many, the points
    c=["".join(r) for r in cell(n[1:] if i>=NS else n,16)]
    for _ in range(S_.bit_length()-1+(i>=NS)): c=twice(c)
    begin.append(len(data))
    for r in painted(c,n[1:] if i>=NS else n):
        p=[]; x=0; last=0
        while x<len(r):
            if r[x] is None: x+=1; continue
            e=x
            while e<len(r) and r[e] is not None: e+=1
            p+=[x-last,e-x]+[val(v) for v in r[x:e]]; last=e; x=e
        data+=[sum(1 for k in range(len(r)) if r[k] is not None and (k==0 or r[k-1] is None))]+p
h_=hills(256,HILL); hd=[]
for y in range(HILL):
    r=[]
    for x in range(256):
        up_=next((k for k in range(HILL) if h_[k][x]),HILL); r.append(-1 if y<up_ else val(0x305078 if y==up_ else shade(0x7098b8,0x509060,(y-up_)*6//HILL,5)))
    hd+=r
sky_last=PALX[NAMES_['SKY']+7]; hd=[val(sky_last) if v<0 else v for v in hd]
if FORM=='rgb332': PALX=[c for c in PALX]
if FORM=='index': assert len(PALX)<=256,len(PALX)
t=m.text().split('\n'); T='u16' if FORM=='rgb565' else 'u8'; o='\n'.join(t)
o="".join(f"#define K_{k} {v}\n" for k,v in NAMES_.items())+f"#define S {S_}\n#define NAMED_ 1\ntypedef {T} PX;\n"+("static const u16 PALETTE[%d]={%s};\n#define PIX(k) PALETTE[k]\n"%(len(PALX),','.join(str(six(c)) for c in PALX)) if FORM=='rgb565' else "static const u8 PALETTE[%d]={%s};\n#define PIX(k) PALETTE[k]\n"%(len(PALX),','.join(str(three(c)) for c in PALX)) if FORM=='rgb332' else "static const u16 PALETTE[256]={%s};\n#define PIX(k) ((PX)(k))\n"%','.join(str(six(c)) for c in PALX))
o+=f"static const PX THINGS[{len(data)}]={{{','.join(map(str,data))}}};\nstatic const u32 THING[{len(begin)}]={{{','.join(map(str,begin))}}};\nstatic const PX HILLP[{len(hd)}]={{{','.join(map(str,hd))}}};\nstatic const char LETTERS_[]=\"{''.join(LETTERS[v] for v in TX)}\";\nstatic const u8 FONT3[{len(LETTERS)*5}]={{{','.join(str(v) for c in LETTERS for v in FONT[c])}}};\n"
import re
o+=re.sub(r"(?m)^(const u8|u8 )",r"static \1",'\n'.join(t)); open(OUT,"w").write(o)
