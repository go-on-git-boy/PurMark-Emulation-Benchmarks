#!/usr/bin/env python3
# pctest.py FOLDER : the steps of c16.py as C, run on a PC with a memory of 64 KB; the drawing routines come from draw_c.h. Prints the check number
import sys,os,subprocess,re
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import c16
F=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 2
c=c16.dead(c16.compile([H+"/../common/small.c"],inc=[F,H,H+"/../common",H+"/../common80"],wordsize=W))
at=256; adr={}; ini=[]
for n,d in c.data:
    adr[n]=at
    for k,v in d:
        if W==1: ini.append((at,v&0xFFFF)); at+=1
        elif k=="b": ini.append((at,v&255)); at+=1
        else: ini+=[(at,v&255),(at+1,v>>8&255)]; at+=2
for n,z in c.bss: adr[n]=at; at+=z
for n in c.sym:
    if n not in adr: adr[n]=at; at+=512
A=lambda o: str(adr[o[0]]+o[1])
def opd(k,o): return {"i":lambda:str(o),"a":lambda:A(o),"w":lambda:f"rw({A(o)})","b":lambda:f"rb({A(o)})","c":lambda:f"(u16)(s8)rb({A(o)})","s":lambda:"b"}[k]()
E={"add":"a+q","sub":"a-q","mul":"a*q","and":"a&q","or":"a|q","xor":"a^q","shl":"a<<q","shru":"a>>q","shrs":"(s16)a>>q","eq":"a==q","ne":"a!=q","divu":"a/q","modu":"a%q","divs":"(s16)a/(s16)q","mods":"(s16)a%(s16)q"}
for n,o in (("lt","<"),("le","<="),("gt",">"),("ge",">=")): E[n+"u"]=f"a{o}q"; E[n+"s"]=f"(s16)a{o}(s16)q"
o=[]; cnt={}
for x in c.code:
    p=x[0]; cnt[p]=cnt.get(p,0)+1; o.append(f"/*{x}*/ ++N;") if p not in("label","func") else 0
    if p=="func": o.append(f"}} void f_{x[1]}(void) {{ u16 q,b;")
    elif p=="label": o.append(x[1]+":;")
    elif p=="ld": o.append(f"a={opd(*x[1:])};")
    elif p=="ldi": o.append({"w":"a=rw(a);","b":"a=rb(a);","c":"a=(s8)rb(a);"}[x[1]])
    elif p=="ldt": o.append({"w":"a=rw(S[sp-1]);","b":"a=rb(S[sp-1]);","c":"a=(s8)rb(S[sp-1]);"}[x[1]])
    elif p=="st": o.append(f"w{x[1]}({A(x[2])},a);")
    elif p=="sti": o.append(f"--sp; w{x[1]}(S[sp],a);")
    elif p=="push": o.append("S[sp++]=a;")
    elif p=="inc": k="w" if x[1]=="w" else "b"; o.append(f"w{k}({A(x[2])},r{k}({A(x[2])})+({x[3]}));")
    elif p=="neg": o.append("a=-a;")
    elif p=="sext": o.append("a=(s8)a;")
    elif p=="jmp": o.append(f"goto {x[1]};")
    elif p=="jz": o.append(f"if(!a) goto {x[1]};")
    elif p=="jnz": o.append(f"if(a) goto {x[1]};")
    elif p=="call": o.append(f"f_{x[1]}();" if x[1] not in c.native else f"{x[1]}();")
    elif p=="ret": o.append("return;")
    elif x[1]=="s": o.append(f"q=a; a=S[--sp]; a={E[p]};")
    else: o.append(f"q={opd(*x[1:])}; a={E[p]};")
fs=[n for n,v in c.fn.items() if v["def"]]
main=f'''#include <stdio.h>
#include <stdlib.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef {"u16" if W==1 else "u8"} cell;
cell M[65536]; u16 a,S[64]; int sp,mx; long N;
{"static u16 rw(u16 p){return M[p];} static void ww(u16 p,u16 v){M[p]=v;}" if W==1 else "static u16 rw(u16 p){return M[p]|M[(u16)(p+1)]<<8;} static void ww(u16 p,u16 v){M[p]=v;M[(u16)(p+1)]=v>>8;}"}
static u16 rb(u16 p){{return M[p];}} static void wb(u16 p,u16 v){{M[p]=v;}}
'''+"".join(f"#define A_{re.sub('[^A-Za-z0-9_]','_',n)} {v}\n" for n,v in adr.items())+f'#define SMALL "{H}/../common/small.c"\n#include "{F}/plat.h"\n#define UNIT {W}\n#include "{H}/draw_c.h"\n'+"".join(f"void f_{n}(void);" for n in fs)+"void none(void) {"+"\n".join(o)+"}\nint main(void) {"+"".join(f"M[{p}]={v};" for p,v in ini)+"f_main_(); }"
main=main.replace("typedef unsigned int u16; typedef int s16;","")
open("/tmp/pct.c","w").write(main); open("/tmp/plat_.h","w").write(re.sub(r"(?m)^(typedef|u16 now).*$","",open(F+"/plat.h").read())); main=main.replace(f'{F}/plat.h','/tmp/plat_.h'); open("/tmp/pct.c","w").write(main)
subprocess.check_call(["gcc","-w","-O1","-fwrapv","-o","/tmp/pct","/tmp/pct.c"]); print(subprocess.run(["/tmp/pct"],capture_output=True,text=True,timeout=60).stdout); print({k:v for k,v in sorted(cnt.items())},"memory",at,"native",c.native)
