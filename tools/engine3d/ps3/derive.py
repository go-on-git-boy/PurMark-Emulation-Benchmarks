"""derive.py DREAMCAST_SOURCE OUT : the source for the PlayStation 3. The Dreamcast's files are changed by the Switch's derive.py (the processor turns and
lights every point there too); here only what belongs to the Switch is put right: the drawing layer, the sound, the file with the results, the name, and the order of bytes."""
import sys,os,subprocess,shutil
E=os.path.dirname(os.path.abspath(__file__)); W=E+'/../switch/'; dc,out=sys.argv[1],sys.argv[2]+'/'
subprocess.run([sys.executable,W+'derive.py',dc,sys.argv[2]],check=True)
def sub(s,a,b):
    assert a in s,a[:70]; return s.replace(a,b,1)
def between(s,a,b,new):
    i=s.index(a); j=s.index(b,i); return s[:i]+new+s[j:]
s=open(W+'switch.h').read()
s=s[s.index('#include "font.h"'):s.index('/* ---- the screen ---- */')]
s=sub(s,'typedef struct { int w,h,alpha; u16* px; GLuint id; } Tex;','typedef struct { int w,h,alpha; u16* px; int dirty,side; u32 at[2]; } Tex;')
s=between(s,'static void tex_new(int i,','static void textures_new(void)','static u32 chipmem(u32 n);\nstatic void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->px=calloc(w*h,2); for (int k=0;k<2;k++) t->at[k]=chipmem(w*h*4); t->dirty=1; }\n')
s=between(s,'static void changed(u32 place,','static u16 tw[256];','static void changed(u32 place,int y0,int rows) { (void)y0; (void)rows; tex[place/0x8000u].dirty=1; }\n')
head='''/* ps3.h : the PlayStation 3's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; the graphics chip draws the triangles with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself).
   Made by derive.py from ps3sys.h, the Switch's lists and textures, and ps3gpu.h. */
#include "ps3sys.h"
#include "progs.h"
'''
open(out+'ps3.h','w').write(head+s+open(E+'/ps3gpu.h').read())
shutil.copy(W+'switchsound.h',out+'ps3sound.h')
m=open(out+'main.c').read()
m=sub(m,'Nintendo Switch. The Dreamcast','PlayStation 3. The Dreamcast'); m=sub(m,'switch.h is this console','ps3.h is this console')
m=sub(m,'"NINTENDO SWITCH"','"PLAYSTATION 3"'); m=sub(m,'#include "switch.h"','#include "ps3.h"'); m=sub(m,'#include "switchsound.h"','#include "ps3sound.h"')
m=sub(m,'"sdmc:/switch/purmark-switch.sav"','"/dev_hdd0/tmp/purmark-ps3.sav"')
m=sub(m,'in a small file on the memory card','in a small file on the hard disk'); m=sub(m,'NO CLOCK: NO MEMORY CARD','NO CLOCK: NOT SAVED')
m=sub(m,'"sdmc:/pm/result.txt"','"/dev_hdd0/tmp/pm-result.txt"')
m=sub(m,'h=(h^b[i])*16777619u','h=(h^b[i^3])*16777619u') # the same order of bytes as on the Dreamcast, so that the check number can be compared
m=sub(m,'int main(void) {','void cmain(void) {')
open(out+'main.c','w').write(m)
s=open(out+'ps3sound.h').read(); s=sub(s,'/* switchsound.h :','/* ps3sound.h :'); s=sub(s,'The Switch plays','The PlayStation 3 plays'); open(out+'ps3sound.h','w').write(s)
