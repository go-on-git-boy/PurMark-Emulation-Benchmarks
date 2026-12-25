# halfword.py IN.s OUT.s : the emulator Einstein mixes up 16-bit loads and stores (and signed bytes) whose address is the sum of two registers.
# They become a separate sum and a load or store without one. Flags stay as they are.
# Three commands go to a place of their own, so that the compiler's distances stay right; in two long functions the loads do as well.
import re,sys
out=[]; n=0; where=''
def away(t,c=''): return f'\tb{c}\t7003f\n\t.pushsection .text.lm,"ax"\n7003:{t}\tb\t7004f\n\t.popsection\n7004:\n'
for l in open(sys.argv[1]):
    l=re.sub(r"\s*@ mov\w+$","",l.rstrip("\n"))+"\n"; f=re.match(r'(\w+):',l)
    if f: where=f[1]
    m=re.fullmatch(r'\t([us]m(?:ull|lal))(\w\w)\t(.*)\n',l)
    if m: out.append(away(f'\t{m[1]}\t{m[3]}\n',m[2])); continue # the multiply macros of longmul.h know no conditions
    m=re.match(r'\t(ldr|str)(\w*)\t(\w+), \[(\w+)(?:, (-?)([a-z]\w+)\](!?)|\], (-?)([a-z]\w+))\s*$',l)
    k=m and re.fullmatch(r'(eq|ne|cs|cc|hs|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)?(sh|sb|h)(eq|ne|cs|cc|hs|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)?',m[2])
    if not k: out.append(l); continue
    n+=1; op,name,d,b=m[1],m[1]+m[2],m[3],m[4]; c=k[1] or k[3] or ''; minus=m[5] or m[8] or ''; r=m[6] or m[9]; a,z=('sub','add') if minus else ('add','sub')
    if m[9]: assert d!=b and r!=b and not(op=='ldr' and d==r),l; out.append(f'\t{name}\t{d}, [{b}]\n\t{a}{c}\t{b}, {b}, {r}\n')
    elif m[7]: assert d!=b,l; out.append(f'\t{a}{c}\t{b}, {b}, {r}\n\t{name}\t{d}, [{b}]\n')
    elif op=='ldr': t=f'\t{a}{c}\t{d}, {b}, {r}\n\t{name}\t{d}, [{d}]\n'; out.append(away(t) if where in ('main','scenery') else t)
    else: assert d!=b and r!=b,l; out.append(away(f'\t{a}{c}\t{b}, {b}, {r}\n\t{name}\t{d}, [{b}]\n\t{z}{c}\t{b}, {b}, {r}\n'))
    assert '[' in l and not re.search(r'lsl|asl',l)
open(sys.argv[2],'w').write(''.join(out)); print(n,'loads and stores changed')
