# make.py SOURCE : takes the Dreamcast game's own files and makes them run on this computer: the few console instructions become plain C, nothing else changes
import re,sys,os
S=sys.argv[1]; r=lambda n: open(os.path.join(S,n)).read(); os.makedirs('build',exist_ok=True); w=lambda n,t: open('build/'+n,'w').write(t)
b=r('base.h'); a=b.index('static float fsin'); 
i=b.index('static inline void send('); j=b.index('\n',i)
w('base.h','#include "font.h"\n#define APART __attribute__((noinline))\n#define MARK(k) layer=k\n'+b[a:i]+'static inline void send(const u32* d) { for (int i=0;i<8;i++) sq[i]=d[i]; ta((const u32*)sq); sq=(vu32*)(unsigned long)(0xE0000000u|(((u32)(unsigned long)sq+32)&0x3f)); } /* through the two store queues, as on the console: a vertex that does not write every word keeps what was left there */'+b[j:]); w('font.h',r('font.h'))
s=r('shapes.h'); s=re.sub(r'register float (\w+) __asm__\("fr\d+"\)',r'float \1',s); s=re.sub(r',(\w) __asm__\("fr\d+"\)',r',\1',s)
s=re.sub(r'#define FTRV.*','#define FTRV(x,y,z,w) ftrv(&(x),&(y),&(z),&(w))',s); s=re.sub(r'#define PREF\(q\).*','#define PREF(q) pref((void*)(q))',s)
s=re.sub(r'(static void xmtrx\(const float\* p\)) \{.*\}',r'\1 { memcpy(XM,p,64); }',s); s=s.replace('__asm__ volatile("pref @%0"::"r"(v+2));','')
s=re.sub(r'__asm__ volatile\("fipr.*?"f"\(d\)\);','w=x*a+y*b+z*c+w*d;',s); s=re.sub(r'#ifdef STAT.*?#else\n#define MARK\(k\)\n#endif\n','',s,flags=re.S)
s=s.replace('static void haze(float from,float to,u32 color) {','static void haze(float from,float to,u32 color) { fog0=from; fog1=to; fogc=color;')
s=s.replace('static APART void model(const Part* p,const Pose* o,u32 tcw,int size,int shadowed) {','static APART void model(const Part* p,const Pose* o,u32 tcw,int size,int shadowed) { part_++;') # so that one figure can be picked
w('shapes.h',s)
for n in ('art.h','models.h','colormap.h','load.h','jokes.h','scenes.h'): w(n,r(n))
c=r('benchmark.c'); i=c.index('static float power'); w('power.h',c[i:c.index('\n',i)]+'\n'); i=c.index('#define GREY'); j=c.index('static void tenth'); t=c[i:j].replace('kept.runs','0').replace('kept.score','0').replace('kept.best','0'); w('show.h',t)
i=c.index('static P3 bowl'); j=c.index('\teol(); hdr(SEETHROUGH',i); w('mouth.h',c[i:j]+'\teol(); }\n')
