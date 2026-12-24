# check.py : the check number, calculated on a PC with gcc: the game of the other TMS9918 computers (common/game.c, everything in ordinary memory), with the numbers of steps of tutor.h
import os,re,subprocess as sp,sys,tempfile
H=os.path.dirname(os.path.abspath(__file__))+"/.."; C=H+"/common" if os.path.isdir(H+"/common") else H+"/../common"; d=tempfile.mkdtemp()
T=[int(v) for v in re.findall(r"#define T[0-3] (\d+)",open(H+"/tutor.h").read())[:4]]
sp.check_call([sys.executable,C+"/gen.py","crv",d+"/tables.c","3579545"],stdout=sp.DEVNULL)
open(d+"/names.h","w").write('#define NAME1 "X"\n#define EXPECT 0u\n#define SPEEDS\n#define FULL ""\nstatic const u16 STEPS[4]={%s}; static const u8 TICKS[4]={1,1,1,1},SECOND[4]={9,9,9,9};\n'%",".join(str(600//t) for t in T))
g=open(C+"/game.c").read()+open(C+"/sim.h").read(); g=open(C+"/game.c").read().replace('#include "sim.h"',open(C+"/sim.h").read())
g=g.replace("typedef unsigned int u16; typedef int s16;","typedef unsigned short u16; typedef short s16;").replace('__attribute__((section(".zp.bss")))',"").replace("minsize","noclone").replace("static COLD void result(void) {",'#include <stdio.h>\n#include <stdlib.h>\nstatic COLD void result(void) { printf("%04X%04X\\n",ch,ck); exit(0);').replace("void main(void)","int main(void)")
g+='''
#undef near
volatile u16 tick; u16 va; u8 vn; const u8* vp; u8 b8[8],rh[32],rt[32],rb[128]; u16 dx,dy,rx,ry; u8 rdep,rtyp,cl[4],cr[4],cm[4],cg[4],ck8[4],wrow;
void poll(void) { ++tick; } void vaddr(void) {} void vput(void) {} void vcopy(void) {} void vfill(void) {} void note(u8 v) {} void land(void) {} void landline(void) {} void roadrow(void) {} void wallrow(void) {}
void ray(void) { u16 x=rx,y=ry; u8 n=0,w; for (;;) { ++n; x+=dx; if ((w=maze[(y>>8&0xF0)|(x>>8)])) break; y+=dy; if ((w=maze[(y>>8&0xF0)|(x>>8)])) break; } rdep=n; rtyp=0x80; }
'''
open(d+"/g.c","w").write(g); sp.check_call(["gcc","-w","-O1","-fwrapv","-fcommon","-DCRV","-DHZ=60","-I",d,d+"/g.c",d+"/tables.c","-o",d+"/g"]); print("steps",[600//t for t in T],"check",sp.check_output([d+"/g"],text=True,timeout=60).strip())
