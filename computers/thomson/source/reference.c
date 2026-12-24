/* reference.c : the same game with the plainest possible drawing, for a PC. It has to give the same check number as the MO5. See reference.sh */
#include "data.c"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
u8 gc,gx0,gx1,gy,gy1,gstrip,buf[5504]; static u8 P[2][8]={{0,255,0x88,0xAA,0x77,255,0xF0,0x80},{0,255,0x22,0x55,0xDD,0,0x0F,8}};
static void put(int x,int y,int v){ if(x<0||x>255||y<0||y>171)return; u8*p=buf+y*32+x/8; int b=128>>(x&7); if(v)*p|=b;else *p&=~b; }
void span(void){ for(int x=gx0;x<=gx1;++x) put(x,gy,P[gy&1][gc]>>(7-(x&7))&1); }
void row(void){ memset(buf+gy*32,P[gy&1][gc],32); }
void strip_(void){ if(gy1==255)return; for(int y=gy;y<=gy1;++y) buf[y*32+gstrip]=P[y&1][gc]; }
void line_(void){ int x0=gx0,y0=gy,x1=gx1,y1=gy1; if(x1<x0){int t=x0;x0=x1;x1=t;t=y0;y0=y1;y1=t;} int dx=x1-x0,dy=abs(y1-y0),s=y1<y0?-1:1,e;
 if(dy>=dx){ e=dy/2; for(int i=0;i<=dy;++i){put(x0,y0,1); y0+=s; e-=dx; if(e<0){e+=dy;++x0;}} } else { e=dx/2; for(int i=0;i<=dx;++i){put(x0,y0,1);++x0;e-=dy;if(e<0){e+=dx;y0+=s;}} } }
void spr(u8 id,s16 x,s16 y){ int wb=(spr_w[id]+7)/8; const u8*p=spr_data+spr_off[id]; for(int j=0;j<spr_h[id];++j) for(int b=0;b<wb;++b,p+=2) for(int i=0;i<8;++i) if(y+j<160&&!(p[0]>>(7-i)&1)) put(x+b*8+i,y+j,p[1]>>(7-i)&1); }
void letter(u8 x,u8 y,u8 c,char t){} void hudtext(const char*t){} void clear_to(u8 l){memset(buf,0,l*32);} u16 pixels(void){u16 h=0;for(int n=0;n<5120;++n)h=(u16)(h<<1|h>>15)+buf[n];return h;}
u16 mulu(u8 a,u8 b){return a*b;} s16 mul8(s8 a,s8 b){return a*b;} u16 scale(u16 w,u8 b){return (w>>8)*b+((w&255)*b>>8);}
static u16 t; u16 now(void){return t+=1;} static FILE*f; void show(void){ if(f)fwrite(buf,1,5120,f);} void look(u8 k){} void blank(void){} void song(u8 a){} void hush(void){} 
#include "game.c"
void done(void){ printf("ref check %04X%04X\n",ch,ck); exit(0);} int main(void){main_();}
