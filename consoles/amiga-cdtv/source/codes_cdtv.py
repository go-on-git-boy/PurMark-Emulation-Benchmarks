"""codes_cdtv.py : the 256 codes of the CDTV's film, for the packer (header) and for the 68000 (a routine for each code, nothing is counted while it runs). Used by make_cdtv.py.
A picture is 200 columns of 240 bytes: 40 of the first plane, 40 of the second and so on; memory has the planes line by line behind each other, so the next column is the next byte and the next row 200 bytes on."""
KINDS=dict(new=0,stay=1,copy=2,fill=3,zero=4,ones=5,next=6)
LEN=dict(new=[*range(1,29),32,40,48,64,96],stay=[*range(1,63),64,72,80,96,128,160],copy=[*range(2,25),28,32,40,48,64,96,128,160,192,240],fill=[*range(2,17),20,24,32,48,64],zero=[*range(1,21),24,32,40,48,64,96,128,160,192,240],ones=[*range(1,21),24,32,40,48,64,96,128,160,192,240],next=[*range(1,25),32,40,64])
CODES=[('end',0)]+[(k,n) for k in KINDS for n in LEN[k]]
assert len(CODES)<=256,len(CODES)
GO=46 # processor cycles from one code to the next
def cycles(k,n):
    far=8*((n-1)//160)
    return GO+{'new':8+16*n-4+far,'stay':8,'copy':50+20*n-8+2*far,'fill':16+12*n-4+far,'zero':8+12*n-4+far,'ones':8+12*n-4+far,'next':12,'end':16}[k]
def header():
    t='/* made by codes_cdtv.py */\nstatic const struct { unsigned char kind,len; unsigned short cycles; } codes[]={'+','.join(f'{{{KINDS.get(k,7)},{n},{cycles(k,n)}}}' for k,n in CODES)+f'}};\n#define CODES {len(CODES)}\n'
    return t
def routines():
    """a0 film, a1 place in the picture, a5 top of the column, a2 table of the routines, a4 the 256 places copies come from (as differences, 4 bytes each), d5 = 0, d6 = FF"""
    o=['| made by codes_cdtv.py : one routine for each code of the film','	.text','	.macro NEXT','	moveq #0,%d0','	move.b (%a0)+,%d0','	add.w %d0,%d0','	move.w (%a2,%d0.w),%d0','	jmp (%a2,%d0.w)','	.endm','	.globl unpack',
       'unpack:	movem.l %d2-%d7/%a2-%a6,-(%sp)		| unpack(film,picture,table of places)','	move.l 48(%sp),%a0','	move.l 52(%sp),%a5','	move.l 56(%sp),%a4','	move.l %a5,%a1','	lea codes(%pc),%a2','	moveq #0,%d5','	moveq #-1,%d6','	NEXT','	.even','codes:']
    o+=[f'	.word c{i}-codes' for i in range(len(CODES))]
    for i,(k,n) in enumerate(CODES):
        o.append(f'c{i}:')
        if k=='end': o+=['	movem.l (%sp)+,%d2-%d7/%a2-%a6','	rts']; continue
        if k=='next': o+=[f'	lea {n}(%a5),%a5','	move.l %a5,%a1','	NEXT']; continue
        if k=='copy': o+=['	moveq #0,%d0','	move.b (%a0)+,%d0','	add.w %d0,%d0','	add.w %d0,%d0','	move.l (%a4,%d0.w),%a3','	add.l %a1,%a3']
        if k=='fill': o.append('	move.b (%a0)+,%d1')
        if k!='stay':
            at=0
            for r in range(n):
                if r and r%160==0: o.append('	lea 32000(%a1),%a1'); at+=160; o+=['	lea 32000(%a3),%a3'] if k=='copy' else []
                d=(r-at)*200; p=lambda a:f'{d}({a})' if d else f'({a})'
                o.append('	move.b '+{'new':'(%a0)+','copy':p('%a3'),'fill':'%d1','zero':'%d5','ones':'%d6'}[k]+','+p('%a1'))
            n-=at
        o+=[f'	lea {n*200}(%a1),%a1','	NEXT']
    return '\n'.join(o)+'\n'
