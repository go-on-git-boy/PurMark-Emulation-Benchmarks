"""derive.py DREAMCAST_SOURCE OUT : the source for the PlayStation 4. The Dreamcast's files are changed by the Switch's derive.py (the processor turns and
lights every point there too); here only what belongs to the Switch is put right: the drawing layer, the sound, the file with the results, the name."""
import sys,os,subprocess,shutil
E=os.path.dirname(os.path.abspath(__file__)); W=E+'/../switch/'; dc,out=sys.argv[1],sys.argv[2]+'/'
subprocess.run([sys.executable,W+'derive.py',dc,sys.argv[2]],check=True)
def sub(s,a,b):
    assert a in s,a[:70]; return s.replace(a,b,1)
def between(s,a,b,new):
    i=s.index(a); j=s.index(b,i); return s[:i]+new+s[j:]
s=open(W+'switch.h').read()
s=s[s.index('#include "font.h"'):s.index('/* ---- the screen ---- */')]
s=sub(s,'typedef struct { int w,h,alpha; u16* px; GLuint id; } Tex;','typedef struct { int w,h,alpha; u16* px; u32* seen; u32 d[8]; } Tex;')
s=between(s,'static void tex_new(int i,','static void textures_new(void)','static void picture_of(u32* d,const void* p,int w,int h);\nstatic void tex_new(int i,int w,int h,int alpha) { Tex* t=tex+i; t->w=w; t->h=h; t->alpha=alpha; t->px=calloc(w*h,2); t->seen=chipmem(w*h*4); picture_of(t->d,t->seen,w,h); }\n')
s=between(s,'static void changed(u32 place,','static u16 tw[256];','''static void changed(u32 place,int y0,int rows) { Tex* t=tex+place/0x8000u; const u16* s=t->px+y0*t->w; u32* d=t->seen+y0*t->w; /* the chip reads 8 bits a color */
	if (!t->alpha) for (int i=0;i<rows*t->w;i++) { u32 c=s[i],r=c>>11,g=c>>5&63,b=c&31; d[i]=(r<<3|r>>2)|(g<<2|g>>4)<<8|(b<<3|b>>2)<<16|0xff000000u; }
	else for (int i=0;i<rows*t->w;i++) { u32 c=s[i]; d[i]=(c>>8&15)*17|(c>>4&15)*17<<8|(c&15)*17<<16|(c>>12)*17<<24; } }
''')
head='''/* ps4.h : the PlayStation 4's way to do what base.h and the Dreamcast's chips do, under the same names, so that scenes.h needs no change.
   The processor turns and lights every point, as the Dreamcast's does; the graphics chip draws the triangles with their depth, so pictures on them lie right.
   One picture is kept as a list and drawn in this order: solid things that take shadows, the shadows, the other solid things, then the see-through things from far to near (the Dreamcast's chip sorts those itself).
   Made by derive.py from ps4sys.h, the Switch's lists and textures, and ps4gpu.h. */
#include "ps4sys.h"
#include "chips.h"
'''
open(out+'ps4.h','w').write(head+s+open(E+'/ps4gpu.h').read())
shutil.copy(W+'switchsound.h',out+'ps4sound.h')
m=open(out+'main.c').read()
m=sub(m,'Nintendo Switch. The Dreamcast','PlayStation 4. The Dreamcast'); m=sub(m,'switch.h is this console','ps4.h is this console')
m=sub(m,'"NINTENDO SWITCH"','"PLAYSTATION 4"'); m=sub(m,'#include "switch.h"','#include "ps4.h"'); m=sub(m,'#include "switchsound.h"','#include "ps4sound.h"')
m=sub(m,'"sdmc:/switch/purmark-switch.sav"','"/data/purmark-ps4.sav"'); m=sub(m,'kept on its own','kept on its own') if 'kept on its own' in m else m
m=sub(m,'in a small file on the memory card','in a small file on the hard disk'); m=sub(m,'NO CLOCK: NO MEMORY CARD','NO CLOCK: NOT SAVED')
m=sub(m,'"sdmc:/pm/result.txt"','"/data/pm-result.txt"')
open(out+'main.c','w').write(m)
s=open(out+'ps4sound.h').read(); s=sub(s,'/* switchsound.h :','/* ps4sound.h :'); s=sub(s,'The Switch plays','The PlayStation 4 plays'); open(out+'ps4sound.h','w').write(s)
