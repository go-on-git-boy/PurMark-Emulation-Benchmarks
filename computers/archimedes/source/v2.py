# v2.py IN OUT : the compiler starts at the ARM v4; this puts loads and stores of 16 bits (and of bytes with a sign) into what an ARM2 has
# A word load from an address with bit 1 set comes back turned by 16 on ARM2 and ARM3, so the wanted half is always at the bottom.
# The long multiplication becomes a call that keeps all registers and flags (ip is kept free for that).
import re,sys
out=[]
for l in open(sys.argv[1]):
    m=re.match(r"\s+(ldrh|ldrsh|ldrsb|strh)(eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|hs|lo)?\s+(\w+), (\[.*)$",l.rstrip().split('@')[0].rstrip())
    u=re.match(r"\s+([us])mull\s+(\w+), ?(\w+), ?(\w+), ?(\w+)",l)
    if u: out.append(f"\tstmfd sp!, {{{u[4]}}}\n\tstmfd sp!, {{{u[5]}}}\n\tmov ip, pc\n\tb {u[1]}mull_\n\tldmfd sp!, {{{u[2]}}}\n\tldmfd sp!, {{{u[3]}}}\n"); continue
    if not m: out.append(l); continue
    op,c,r,a=m[1],m[2] or '',m[3],m[4]
    if op=='ldrsb': out.append(f"\tldrb{c}\t{r}, {a}\n\tmov{c}\t{r}, {r}, lsl #24\n\tmov{c}\t{r}, {r}, asr #24\n")
    elif op!='strh': out.append(f"\tldr{c}\t{r}, {a}\n\tmov{c}\t{r}, {r}, lsl #16\n\tmov{c}\t{r}, {r}, {'asr' if op=='ldrsh' else 'lsr'} #16\n")
    else:
        t=lambda x: f"\tstrb{c}\t{r}, {x}\n"; ro=f"\tmov{c}\t{r}, {r}, ror #8\n"; ba=f"\tmov{c}\t{r}, {r}, ror #24\n"
        k=re.match(r"\[(\w+)(?:, #(-?\d+))?\]$",a)
        if k: out.append(t(a)+ro+t(f"[{k[1]}, #{int(k[2] or 0)+1}]")+ba); continue
        k=re.match(r"\[(\w+), #(-?\d+)\]!$",a)
        if k: out.append(t(a)+ro+t(f"[{k[1]}, #1]")+ba); continue
        k=re.match(r"\[(\w+)\], (.*)$",a)
        if k: out.append(ro+t(f"[{k[1]}, #1]")+ba+t(a)); continue
        k=re.match(r"\[(\w+), (-?)(\w+)\](!?)$",a); assert k,l
        if k[4]: out.append(t(a)+ro+t(f"[{k[1]}, #1]")+ba)
        else: out.append(f"\t{'sub' if k[2] else 'add'}{c}\tip, {k[1]}, {k[3]}\n"+t("[ip]")+ro+t("[ip, #1]")+ba)
open(sys.argv[2],"w").write("".join(re.sub(r"\.arch armv4","\t.arch armv2",x) for x in out))
