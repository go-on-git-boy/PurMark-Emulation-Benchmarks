# spc.py : a small assembler for the sound processor, and its program: it plays the song as it comes in, 23 blocks for every picture of the television, and the effects
import re
OPS={ "mov a,#":(0xE8,"b"),"mov x,#":(0xCD,"b"),"mov y,#":(0x8D,"b"),"mov a,d":(0xE4,"b"),"mov x,d":(0xF8,"b"),"mov y,d":(0xEB,"b"),"mov d,a":(0xC4,"b"),"mov d,x":(0xD8,"b"),"mov d,y":(0xCB,"b"),"mov a,!+x":(0xF5,"w"),"mov a,!+y":(0xF6,"w"),"mov !+y,a":(0xD6,"w"),"mov !+x,a":(0xD5,"w"),"mov !,a":(0xC5,"w"),"mov a,!":(0xE5,"w"),
 "cmp a,#":(0x68,"b"),"cmp x,#":(0xC8,"b"),"cmp y,#":(0xAD,"b"),"cmp y,d":(0x7E,"b"),"cmp a,d":(0x64,"b"),"and a,#":(0x28,"b"),"or a,#":(0x08,"b"),"beq":(0xF0,"r"),"bne":(0xD0,"r"),"bra":(0x2F,"r"),"bcs":(0xB0,"r"),"bcc":(0x90,"r"),"bmi":(0x30,"r"),"bpl":(0x10,"r"),"jmp":(0x5F,"w"),"call":(0x3F,"w"),"ret":(0x6F,""),"inc x":(0x3D,""),"dec x":(0x1D,""),"inc y":(0xFC,""),"dec y":(0xDC,""),"asl a":(0x1C,""),"clrc":(0x60,""),"setc":(0x80,""),"mov a,x":(0x7D,""),"mov x,a":(0x5D,""),"mov a,y":(0xDD,""),"mov y,a":(0xFD,""),"mov sp,x":(0xBD,""),"clrp":(0x20,""),"adc a,#":(0x88,"b"),"adc a,d":(0x84,"b"),"nop":(0,"")}
def assemble(text,org):
    L={}; 
    for final in (0,1):
        o=bytearray()
        for n,l in enumerate(text.split("\n"),1):
            l=l.split(";")[0]
            for p in l.split("|"):
                p=p.strip()
                while (m:=re.match(r"(\w+):\s*",p)): L[m[1]]=org+len(o); p=p[m.end():]
                if not p: continue
                ev=lambda s: eval(s,{},L) if final else 0
                if p.startswith(".byte"): o+=bytes(int(ev(q))&255 for q in p[5:].split(",")); continue
                if p.startswith(".word"):
                    for q in p[5:].split(","): v=ev(q); o+=bytes([v&255,v>>8])
                    continue
                key=None
                for k,(op,t) in OPS.items():
                    if not t: 
                        if p==k: key=k,None; break
                        continue
                    if t=="r" or k in("jmp","call"):
                        m=re.fullmatch(k+r"\s+(\S+)",p)
                    else:
                        r=re.escape(k).replace("\\ "," "); r=r.replace("!","!(?P<v>.+?)",1) if "!" in r else r.replace("#","#(?P<v>.+)") if "\\#" not in r and "#" in r else r.replace("\\#","\\#(?P<v>.+)") if "#" in r else re.sub(r"\bd\b",r"(?P<v>\\$[^,]+)",r,count=1); m=re.fullmatch(r,p)
                    if m: key=k,(m.groupdict().get("v") or m[1]).strip(); break
                if not key: raise SystemExit(f"spc line {n}: {p}")
                op,t=OPS[key[0]]; o.append(op)
                if t:
                    v=ev(key[1].replace("$0x","0x").replace("$",""))
                    if t=="b": o.append(int(v)&255)
                    elif t=="w": o+=bytes([v&255,v>>8])
                    else: d=v-(org+len(o)+1) if final else 0; assert -128<=d<128; o.append(d&255)
    return bytes(o),L
def driver(effects,firstmusic,lead,ring):
    """everything from 0x0200 on: program, list of the sounds, ring with the first pieces. effects: where each of them starts"""
    BUF=next(b for b in range(0x800,0x900) if all(((b-1+k*207)&255)<=253 for k in range(ring))); # a piece never starts at the end of a page vol=dict(meow=1)
    regs=[(0x6C,0xE0),(0x5C,255)]+[(v*16+k,0) for v in range(8) for k in (0,1,5,7)]+[(0x5C,0),(0x5D,0x06),(0x2D,0),(0x3D,0),(0x4D,0),(0x0D,0),(0x7D,0),(0x6D,0xF0),(0x2C,0),(0x3C,0),(0x0C,127),(0x1C,127), (0x00,"MUS"),(0x01,"MUS"),(0x02,2831&255),(0x03,2831>>8),(0x04,0),(0x05,0),(0x07,127)]
    end=[(0x6C,0x20)]
    for v in (1,2): regs+=[(v*16+5,0),(v*16+7,127),(v*16+2,1411&255),(v*16+3,1411>>8)]
    regs+=end # the sound is switched on last
    # effect: source, speed high, volume
    EF=[(1,0x05,60),(2,0x05,56),(3,0x07,50),(3,0x09,50),(4,0x05,70),(1,0x0A,44),(2,0x09,44)]
    t=f"""
    clrp | mov x,#0xEF | mov sp,x | mov x,#0
in1: mov a,!regs+x | mov $0xF2,a | inc x | mov a,!regs+x | mov $0xF3,a | inc x | cmp x,#{len(regs)*2} | bne in1
    mov a,#0 | mov $4,a | mov $5,a | mov $0xF1,a | mov y,#{lead} | call where
    mov y,$0xF4 | mov $2,y
; every line of the television brings a number and three bytes. 65 steps of this processor are the time for one
next: mov y,$0xF4 | cmp y,$2 | beq next
    mov $2,y | cmp y,#250 | bcs order
    mov a,$0xF5
p0: mov !0x1000+y,a
    mov a,$0xF6
p1: mov !0x1000+y,a
    mov a,$0xF7
p2: mov !0x1000+y,a
    bra next
order: mov y,$0xF5 | mov x,$0xF6 | mov $6,x | call where
    mov a,$4 | bne on | mov a,#1 | mov $4,a | mov a,#0x4C | mov $0xF2,a | mov a,#1 | mov $0xF3,a
on: mov x,$6 | beq next
    ; an effect, on two voices in turn: 1 to 7
    dec x | mov a,$5 | bne two | mov a,#0x10 | bra gotv
two: mov a,#0x20
gotv: mov $7,a | mov a,$5 | bne z1 | mov a,#1 | bra z2
z1: mov a,#0
z2: mov $5,a
    mov a,$7 | mov $0xF2,a | mov a,!efv+x | mov $0xF3,a
    mov a,$7 | or a,#1 | mov $0xF2,a | mov a,!efv+x | mov $0xF3,a
    mov a,$7 | or a,#3 | mov $0xF2,a | mov a,!efp+x | mov $0xF3,a
    mov a,$7 | or a,#4 | mov $0xF2,a | mov a,!efs+x | mov $0xF3,a
    mov a,#0x4C | mov $0xF2,a | mov a,$7 | cmp a,#0x10 | bne k2 | mov a,#2 | bra k3
k2: mov a,#4
k3: mov $0xF3,a | jmp next
; the next picture's bytes go to part y of the ring
where: mov a,!lo+y | clrc | mov !p0+1,a | adc a,#1 | mov !p1+1,a | adc a,#1 | mov !p2+1,a | mov a,!hi+y | mov !p0+2,a | mov !p1+2,a | mov !p2+2,a | ret
regs: .byte {",".join(str(a)+","+(str(b) if b!="MUS" else "MUSV") for a,b in regs)}
efs: .byte {",".join(str(e[0]) for e in EF)}
efp: .byte {",".join(str(e[1]) for e in EF)}
efv: .byte {",".join(str(e[2]) for e in EF)}
lo: .byte {",".join(f"({BUF-1}+{k}*207)&255" for k in range(ring))}
hi: .byte {",".join(f"({BUF-1}+{k}*207)>>8" for k in range(ring))}
"""
    t=t.replace("MUSV","105"); code,L=assemble(t,0x200)
    # lo parts +1 and +2 may not leave the page
    assert all(((BUF-1+k*207)&255)<=253 for k in range(ring)),"page"
    d=bytearray(code); assert len(d)<=0x400,len(d); d=d.ljust(0x400,b"\0")
    for a in [BUF]+list(effects): d+=bytes([a&255,a>>8,(BUF if a==BUF else a)&255,(BUF if a==BUF else a)>>8])
    d=d.ljust(BUF-0x200,b"\0"); return bytes(d)+firstmusic
