# ref.py : second way to the check number. The game (game.c) is compiled for a PC with gcc, with the plainest drawing instead of draw.s, one point a byte. Needs gcc, python3 with Pillow
import os,re,shutil,subprocess,sys,tempfile
H=os.path.dirname(os.path.abspath(__file__)); T=tempfile.mkdtemp(); ch=ck=0
for f in ("game.c","gen.py","letters.py","plat.h"): shutil.copy(f"{H}/{f}",T)
p=open(T+"/plat.h").read(); p=re.sub(r"typedef unsigned char.*","typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned u32; typedef int s32; typedef u8 pos;",p); p=re.sub(r"(?m)^#define (MULU|MUL|SCALE)\(.*$","",p); open(T+"/plat.h","w").write(p)
g=open(T+"/game.c").read(); open(T+"/game.c","w").write(g.replace("while (now()-t<HZ*4);",""))
open(T+"/r.c","w").write(r'''
#include "data.c"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
u8 gc,gx0,gx1,gy,gy1,gstrip,stage,base,low[4]; u16 ch,ck,fps[4]; volatile u16 tick; volatile u8 shown; static u8 b[PH+HUDH][PW]; static long out;
static void put(int x,int y,int c) { if (x<0||x>=PW||y<0||y>=PH+HUDH) { ++out; return; } b[y][x]=c; }
static int col(int x,int y) { return ((x^y)&1)?gc>>4:gc&15; }
void span(void) { for (int x=gx0;x<=gx1;++x) put(x,gy,col(x,gy)); }
void row(void) { for (int x=0;x<PW;++x) put(x,gy,col(x,gy)); }
void strip_(void) { for (int y=gy;y<=gy1;++y) for (int x=gstrip*8;x<gstrip*8+8;++x) put(x,y,col(x,y)); }
void line_(void) { int x0=gx0,y0=gy,x1=gx1,y1=gy1,t; int dx=abs(x1-x0),dy=abs(y1-y0); if (dy>=dx?y1<y0:x1<x0) { t=x0;x0=x1;x1=t;t=y0;y0=y1;y1=t; }
	if (dy>=dx) { int e=dy/2; for (int i=0;i<=dy;++i) { put(x0,y0,col(0,0)); ++y0; e-=dx; if (e<0) { e+=dy; x0+=x1>=x0?1:-1; } } } else { int e=dx/2,s=y1<y0?-1:1; for (int i=0;i<=dx;++i) { put(x0,y0,gc&15); ++x0; e-=dy; if (e<0) { e+=dx; y0+=s; } } } }
void spr(u8 id,s16 x,s16 y) { int w=spr_w[id],h=spr_h[id],n=(w+1)/2; const u8* p=spr_data+spr_off[id]; for (int j=0;j<h;++j) for (int i=0;i<w;++i) { int c=p[j*n+i/2]>>(i&1?4:0)&15,X_=x+i,Y_=y+j; if (c&&X_>=0&&X_<PW&&Y_>=0&&Y_<PH) b[Y_][X_]=c; } }
void clear_to(u8 l) { memset(b,X_,l*PW); }
u16 pixels(void) { u16 h=0; for (int y=0;y<PH;++y) for (int x=0;x<PW;x+=2) h=(u16)(h<<1|h>>15)+(b[y][x]|b[y][x+1]<<4); return h; }
static u16 t; u16 now(void) { return ++t; } void show(void) {} void look(u8 k) {} void blank(void) { memset(b,0,sizeof b); } void song(u8 a) {} void hush(void) {} void letter(u8 x,u8 y,u8 c,char t) {} void hudtext(const char* t) {}
void next(void) { printf("%d %d %ld",ch,ck,out); exit(0); }
#include "game.c"
int main(int n,char** a) { ch=atoi(a[1]); ck=atoi(a[2]); main_(); }
''')
for k in range(1,5):
    subprocess.run(f"PG={k} python3 gen.py {re.search(r'gen.py ([0-9 ]+)',open(H+'/build.sh').read())[1]} > data.c && gcc -w -O1 -DPAGE={k} r.c -o r",shell=True,check=True,cwd=T)
    ch,ck,out=map(int,subprocess.run(["./r",str(ch),str(ck)],cwd=T,capture_output=True,text=True).stdout.split()); print(f"scene {k}: {ch:04X}{ck:04X}, points outside {out}")
shutil.rmtree(T)
