# progs.py > progs.h : the little programs of the picture chip, written here in its own steps and turned into its numbers
import re,struct
VEC=dict(MOV=1,MUL=2,ADD=3,MAD=4,DP3=5,DPH=6,DP4=7,MIN=9,MAX=10,SLT=11,SGE=12,FRC=14); SCA=dict(RCP=2,RSQ=4)
FOP=dict(MOV=1,MUL=2,ADD=3,MAD=4,DP3=5,DP4=6,MIN=8,MAX=9,TEX=0x17,RCP=0x1A,RSQ=0x1B,POW=0x26,DIV=0x3A,DIVSQ=0x3B)
FIN=dict(pos=0,col0=1,col1=2,fog=3,**{f'tex{i}':4+i for i in range(10)}); C='xyzw'
def swz(s):
    s=s or 'xyzw'; s=s+s[-1]*(4-len(s)); return [C.index(c) for c in s]
def parse(line):
    line=line.split(';')[0].strip()
    if not line: return None
    op,rest=line.split(None,1); a=[x.strip() for x in re.split(r',(?![^{]*})',rest)]; r=[]
    for x in a:
        neg=x[0]=='-'; x=x[neg:]
        if x[0]=='{': r.append((neg,'k',[float(v) for v in x[1:-1].split(',')],[0,1,2,3],None)); continue
        n,_,s=x.partition('.'); m=re.match(r'([a-z]+?)(\d+)$',n); r.append((neg,n if n in FIN and op[0]!='#' else m[1] if m else n,int(m[2]) if m else 0,swz(s),s))
    return op,r
def mask(s): return [c in (s or C) for c in C]
def vertex(text):
    out=[]; L=[p for p in map(parse,text.split('\n')) if p]
    for i,(op,r) in enumerate(L):
        d,src=r[0],r[1:]; NONE=2|3<<8|2<<10|1<<12; f=[NONE]*3; inp=con=0
        slot={'ADD':[0,2],'RCP':[2],'RSQ':[2]}.get(op,[0,1,2])
        for k,(neg,t,n,s,_) in zip(slot,src):
            v=s[3]<<8|s[2]<<10|s[1]<<12|s[0]<<14|neg<<16
            if t=='r': v|=1|n<<2
            elif t=='v': v|=2; assert inp in (0,n); inp=n
            elif t=='c': v|=3; assert con in (0,n),(op,con,n); con=n
            f[k]=v
        sca=op in SCA; res=d[1]=='o'; m=mask(d[4]); mv=sum(b<<(3-j) for j,b in enumerate(m))
        w0=0x6C|7<<10|(0x3f if sca or res else d[2])<<15|(not sca and res)<<30
        w1=f[0]>>9|inp<<8|con<<12|(0 if sca else VEC[op])<<22|(SCA[op] if sca else 0)<<27
        w2=f[2]>>11|f[1]<<6|(f[0]&511)<<23
        w3=(i==len(L)-1)|(d[2] if res else 31)<<2|(d[2] if sca and not res else 0x3f)<<7|mv<<(17 if sca else 13)|(f[2]&2047)<<21
        out+=[w0,w1,w2,w3]
    return out
def turn(v): return (v>>16|v<<16)&0xFFFFFFFF
def fragment(text):
    out=[]; L=[p for p in map(parse,text.split('\n')) if p]; top=0
    for i,(op,r) in enumerate(L):
        op,_,sat=op.partition('_'); d,src=r[0],r[1:]; tex=0; at=0; k=None; f=[0x1C800<<0]*3
        f=[3<<15|2<<13|1<<11]*3
        if op=='TEX': tex=src.pop()[2]
        for j,(neg,t,n,s,_) in enumerate(src):
            v=s[0]<<9|s[1]<<11|s[2]<<13|s[3]<<15|neg<<17
            if t=='r': v|=n<<2
            elif t=='k': v|=2; k=n
            else: v|=1; assert at in (0,FIN[t]); at=FIN[t]
            f[j]=v
        m=mask(d[4]); top=max(top,d[2]+1); o=FOP[op]
        w=(i==len(L)-1)|d[2]<<1|sum(b<<(9+j) for j,b in enumerate(m))|at<<13|tex<<17|(o&63)<<24|(sat=='sat')<<31
        f[0]|=7<<18|1<<23|2<<25|3<<27
        out+=[turn(w),turn(f[0]),turn(f[1]|(o>>6)<<31),turn(f[2])]
        if k: out+=[turn(struct.unpack('>I',struct.pack('>f',x))[0]) for x in (k*4)[:4]]
    return out,max(top,2)
# c0-3 the place, c4-6 the lamps (w: a side to turn from), c7-9 their colours, c10 the light everywhere (w: 1 when the brightness says how solid it is), c11-12 look up by the normal, c13 how solid, fog, fog, kind 1, c14 eye, c15 colour of the fog, c16: 1/4096, 255/127, 128/127, 0.5
solid_v='''
DP4 r0.x, v0, c0
DP4 r0.y, v0, c1
DP4 r0.z, v0, c2
DP4 r0.w, v0, c3
MOV o0, r0
MAD r1.xyz, v1, c16.y, -c16.z      ; the normal
MAX r1.w, v1.w, c10.w              ; brightness
MUL r2.xy, v2, c16.x
DP3 r3.x, r1, c11
DP3 r3.y, r1, c12
ADD r3.xy, r3, c16.w
ADD r3.xy, r3, -r2
MAD r2.xy, r3, c13.w, r2
MAD r2.z, r0.w, c13.y, c13.z       ; fog
MOV r2.w, c17.y                    ; how much the surface itself shines
MOV o7, r2
MOV r4.x, c4.w                     ; a direction along the surface, and one across
MOV r4.y, c5.w
MOV r4.z, c6.w
MUL r5.xyz, r1.yzx, r4.zxy
MAD r5.xyz, r1.zxy, -r4.yzx, r5
MOV r5.xyz, -r5
DP3 r5.w, r5, r5
RSQ r5.w, r5.w
MUL r5.xyz, r5, r5.w
MUL r6.xyz, r1.yzx, r5.zxy
MAD r6.xyz, r1.zxy, -r5.yzx, r6
MOV r6.xyz, -r6
DP3 o8.x, r5, c4
DP3 o8.y, r6, c4
DP3 o8.z, r1, c4
DP3 o9.x, r5, c5
DP3 o9.y, r6, c5
DP3 o9.z, r1, c5
DP3 o10.x, r5, c6
DP3 o10.y, r6, c6
DP3 o10.z, r1, c6
ADD r7.xyz, c14, -v0
DP3 r7.w, r7, r7
RSQ r7.w, r7.w
MUL r7.xyz, r7, r7.w
DP3 o11.x, r5, r7
DP3 o11.y, r6, r7
DP3 o11.z, r1, r7
MUL o12.xyz, c7, r1.w
MUL o13.xyz, c8, r1.w
MUL o14.xyz, c9, r1.w
MUL o1.xyz, c10, r1.w
MOV r8.x, c16.y                    ; how solid: the brightness of the point if c10.w is 1
ADD r8.y, v1.w, -c16.y
ADD r8.y, r8.y, r8.x
MOV o1.w, c13.x
MOV o2, c15
'''
solid_v=solid_v.replace('''MOV r8.x, c16.y                    ; how solid: the brightness of the point if c10.w is 1
ADD r8.y, v1.w, -c16.y
ADD r8.y, r8.y, r8.x
MOV o1.w, c13.x
''','''MAX r8.x, v1.w, c17.x              ; how solid: c17.x is 1 unless the brightness says it
MUL o1.w, r8.x, c13.x
''')
solid_f='''
TEX r1, tex0, t0
TEX r2, tex0, t1
MAD r2.xyz, r2, {2}, {-1}
'''
solid_f='''
TEX r1, tex0, t0
TEX r2, tex0, t1
ADD r2.xyz, r2, {-0.50196}
ADD r2.xyz, r2, r2                 ; the rough surface
DP3 r3.w, tex1, tex1
DIVSQ r3.xyz, tex1, r3.w           ; the first lamp
DP3 r4.w, tex4, tex4
DIVSQ r4.xyz, tex4, r4.w           ; the eye
ADD r4.xyz, r4, r3
DP3 r4.w, r4, r4
DIVSQ r4.xyz, r4, r4.w             ; halfway between
DP3_sat r3.w, r2, r3
DP3_sat r4.w, r2, r4
MUL r4.w, r4.w, r4.w
MUL r4.w, r4.w, r4.w
MUL r4.w, r4.w, r4.w
MUL r4.w, r4.w, r4.w
MUL r4.w, r4.w, r4.w
MUL r4.w, r4.w, r3.w
MUL r4.w, r4.w, r1.y               ; bright places shine more
MUL r4.w, r4.w, tex0.w
MUL r4.xyz, tex5, r4.w
MAD r5.xyz, tex5, r3.w, col0       
DP3_sat r3.w, tex2, r2
MAD r5.xyz, tex6, r3.w, r5
DP3_sat r3.w, tex3, r2
MAD_sat r5.xyz, tex7, r3.w, r5
MUL r5.xyz, r5, r1
MAD_sat r5.xyz, r5, {2}, r4
MOV_sat r3.w, tex0.z               ; fog: 1 is clear
ADD r5.xyz, r5, -col1
MAD r0.xyz, r5, r3.w, col1
MUL r0.w, r1.w, col0.w
ADD_sat r0.w, r0.w, r0.w
'''.replace('MAD r5.xyz, tex5, r3.w, col0       ','MUL r5.xyz, tex5, r3.w\nADD r5.xyz, r5, col0')
flat_v='''
MOV o0, v0
MOV o1, v1
MOV r0.xy, v2
MOV o7.xy, r0
ADD o8.xy, r0, c20
ADD o9.xy, r0, c21
ADD o10.xy, r0, c22
ADD o11.xy, r0, c23
ADD o12.xy, r0, c24
ADD o13.xy, r0, c25
'''
flat_f='''
TEX r1, tex0, t0
MUL r1, r1, col0
ADD_sat r0, r1, r1
'''
bright_f='''
TEX r1, tex1, t0
TEX r2, tex2, t0
ADD r1, r1, r2
TEX r2, tex3, t0
ADD r1, r1, r2
TEX r2, tex4, t0
ADD r1, r1, r2
MUL r1, r1, {0.25}
ADD r1.xyz, r1, -col0
ADD_sat r0.xyz, r1, r1
MOV r0.w, {1}
'''
blur_f='''
TEX r1, tex0, t0
MUL r1, r1, {0.1964}
TEX r2, tex1, t0
MAD r1, r2, {0.2969}, r1
TEX r2, tex2, t0
MAD r1, r2, {0.2969}, r1
TEX r2, tex3, t0
MAD r1, r2, {0.0945}, r1
TEX r2, tex4, t0
MAD r1, r2, {0.0945}, r1
TEX r2, tex5, t0
MAD r1, r2, {0.0104}, r1
TEX r2, tex6, t0
MAD r0, r2, {0.0104}, r1
'''
print('/* made by progs.py */')
def show(n,v): print(f'static const U32 {n}[]={{'+','.join(hex(x) for x in v)+'};')
show('solidvp',vertex(solid_v)); show('flatvp',vertex(flat_v))
for n in ('solid','flat','bright','blur'):
    v,t=fragment(globals()[n+'_f']); show(n+'fp',v); print(f'enum {{ {n}regs={t} }};')
