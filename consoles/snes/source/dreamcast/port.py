# port.py : turns the source of the Dreamcast version into a library for this computer: port.py SOURCEDIR > dc.c ; gcc -O2 -shared -fPIC -w -o dc.so dc.c -lm
import re,sys
D=sys.argv[1]+"/"; R=lambda n:open(D+n).read()
b=R("base.h"); i=b.index("/* start, and an interrupt"); j=b.index("typedef union { u32 u[8]"); b=b[:i]+b[j:]
b=re.sub(r'#define R\(a\).*\n#define P\(a\).*\n','static int mark_,nat,ntube; static u32 regs_[65536]; static u32 dummy_; static u32 fogc; static float fog0,fog1;\n#define R(a) dummy_\n#define P(a) regs_[(a)&65535]\n',b)
b=re.sub(r'void\* memset.*\nvoid\* memcpy.*\n','',b); b=b.replace("int main(void);","")
b=re.sub(r'static inline void send\(.*\n','static void submit(const u32* w);\nstatic inline void send(const u32* d) { submit(d); }\nstatic u32* sq;\n',b)
b=re.sub(r'#define VR .*\n','static unsigned char vram[8<<20];\n#define VR ((uintptr_t)vram)\n',b)
s=b+"@@"+"".join(R(n) for n in ())
sh=R("shapes.h")
sh=re.sub(r'#define FTRV.*\n#define PREF.*\nstatic vu32\* sq2.*\nstatic void xmtrx.*\n','''static float XM[16];
#define FTRV(x,y,z,w) do { float a_=x,b_=y,c_=z,d_=w; x=XM[0]*a_+XM[4]*b_+XM[8]*c_+XM[12]*d_; y=XM[1]*a_+XM[5]*b_+XM[9]*c_+XM[13]*d_; z=XM[2]*a_+XM[6]*b_+XM[10]*c_+XM[14]*d_; w=XM[3]*a_+XM[7]*b_+XM[11]*c_+XM[15]*d_; } while (0)
static vu32 qbuf[8]; static vu32* sq2(void) { return qbuf; }
static void PREF(vu32* q) { if (q==qbuf) submit((const u32*)q); }
static void xmtrx(const float* p) { memcpy(XM,p,64); }
''',sh)
sh=re.sub(r' __asm__\("fr\d+"\)','',sh); sh=sh.replace('__asm__ volatile("pref @%0"::"r"(v+2));','')
sh=re.sub(r'__asm__ volatile\("fipr[^;]*;','w=x*a+y*b+z*c+w*d;',sh)
sh=sh.replace("static void haze(float from,float to,u32 color) {","static void haze(float from,float to,u32 color) { fogc=color; fog0=from; fog1=to; fogged=0; return;")
sh=sh.replace("now_at=p; const float* q","now_at=p; nat++; ntube=0; const float* q").replace("static APART void tube(P3 a,P3 b,P3 c,float ra,float rb,float rc,float flat,int kind,int rings,int c0,int change,int c1,int side) {","static APART void tube(P3 a,P3 b,P3 c,float ra,float rb,float rc,float flat,int kind,int rings,int c0,int change,int c1,int side) { ntube++;").replace("float z1,int col) {","float z1,int col) { ntube++;").replace("u32 a,u32 b) { float X,Y,iz;","u32 a,u32 b) { ntube++; float X,Y,iz;").replace("u32 c0,u32 c1) { float X","u32 c0,u32 c1) { ntube++; float X")
assert sh.count("ntube++")==4,sh.count("ntube++")
sh=re.sub(r'#ifdef STAT.*?#endif\n','#define MARK(k) { mark_=k; nat=ntube=0; }\n',sh,flags=re.S)
sh=sh.replace("static void haze","static u32 fogged;\nstatic void haze",1) if False else sh
ar=R("art.h").replace("0xE1000000|(TX_LIVE","(uintptr_t)vram+(TX_LIVE").replace("(vu32*)((uintptr_t)vram+(TX_LIVE(slot*2+(liveside^1))+half*512))","(vu32*)(vram+TX_LIVE(slot*2+(liveside^1))+half*512)")
assert "vram+TX_LIVE" in ar
be=R("benchmark.c"); p1=be[be.index("static float power"):be.index("#include \"shapes.h\"")]; i=be.index("#define STEPS 600"); j=be.index("extern u32 bss0"); p2=be[i:j]
p2=re.sub(r'static void finish.*\n','',p2); p2=re.sub(r'static void begin.*\n','static void begin(int part) { step=0; rs=7; memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f); }\n',p2); p2=p2.replace("sq=(vu32*)0xE0000000;","")
kept="static struct { u32 magic,version,check,runs,score,best,sum; } kept; static int lastscore;\n"
o=b+p1+sh+R("colormap.h")+ar+R("models.h")+R("load.h")+R("scenes.h").replace('#include "jokes.h"',R("jokes.h"))+kept+p2
o=o.replace('#include "font.h"',R("font.h"))
def sub(a,b,n=1):
    global o; assert o.count(a)==n,(o.count(a),a); o=o.replace(a,b)
# seen from a little to the side too: the pictures for scrolling are wider than the screen
sub("for (int i=0;i<4;i++) quad(i*160,0,160,480,.0002f","for (int i=-1;i<5;i++) quad(i*160,0,160,480,.0002f")
sub("s*edge[0]-d*edge[1]<r&&","s*edge[0]-d*edge[1]<r+d*.35f&&")
sub("if (X+w<0||X-w>640||","if (X+w<-160||X-w>800||")
# for the 2D consoles: the land of FLIGHT can stand still
sub("static void flight(float T) { travel=T*4;","static int freeze=-1; static void flight(float T) { travel=freeze>=0?freeze:T*4;")
# RACE without the camera leaning to the side (calm 1), and from the middle (calm 2)
sub("view(cx_(-12)+fsin(T*.13f)*1.2f,5.4f+fsin(T*.4f)*.12f+g.shake*.05f,-13.5f,.0f,.017f,fsin(T*.11f)*.008f)","view(cx_(-12)+(calm>1?0:fsin(T*.13f)*1.2f),5.4f+(calm>1?0:fsin(T*.4f)*.12f+g.shake*.05f),-13.5f,.0f,.017f,calm?0:fsin(T*.11f)*.008f)")
sub("static float travel;","static float travel; static int calm;")
print('#include <stdint.h>\n#include <string.h>\n#include <stdlib.h>\n#include <math.h>\n#define CONSOLE "SUPER NINTENDO"\n#define FOOT 1.0f\n'+o+open("back.c").read())
