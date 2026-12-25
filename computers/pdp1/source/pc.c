/* pc.c : the same game on a PC, for the check number and for a look. pc OUT writes a picture for some steps (pgm) */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static unsigned char S[1024][1024]; static int fr; static const char* out; void frame(void); static long dots,big;
#define FRAME frame()
#define DONE printf("k %d %04X%04X mix %d\n",k+1,ch,ck,mix)
#define PAGE page_()
#define LAST (page_(),dots=1,page_(),0)
void page_(void);
#include "pics.h"
#include "game.c"
s16 line_x,line_y,line_a,line_b,line_n,show_x,show_y,show_p,show_s; 
static void dot(int x,int y) { x=(x>>8)+512; y=511-(y>>8); ++dots; if (x>=0&&y>=0&&x<1024&&y<1024) for (int a=0;a<4;++a) for (int b=0;b<4;++b) if (x+a<1024&&y+b<1024) S[y+b][x+a]=255; }
void line_(void) { while (line_n--) { line_x+=line_a; line_y+=line_b; if (abs(line_x)>131071||abs(line_y)>131071) ++big; dot(line_x,line_y); } }
void glyph_(void) { for (int r=0;r<6;++r) for (int c=0;c<5;++c) if (PICS[show_p*2+r/3]>>(17-(r%3)*5-c)&1) dot(show_x+c*show_s,show_y-r*show_s); }
void page_(void) { if (dots) { char n[99]; sprintf(n,"%s/%03d.pgm",out,fr++); FILE* f=fopen(n,"wb"); fprintf(f,"P5 1024 1024 255\n"); fwrite(S,1,sizeof S,f); fclose(f); dots=0; memset(S,0,sizeof S); } }
s16 mulf(s16 a,s16 b) { if (b<0||b>255||abs(a)>131071) printf("mulf %d %d\n",a,b); return a<0?-(-a*b>>8):a*b>>8; }
s16 mull(s16 a,s16 b) { if (b<0||b>255) printf("mull\n"); return a*b; }
s16 at_(s16 n) { return n; }
static long tot; void frame(void) { tot+=dots; if (step%40==1&&dots) page_(); dots=0; memset(S,0,sizeof S); }
int main(int c,char** v) { out=v[1]; main_(); printf("check %04X%04X outside %ld dots %ld\n",ch,ck,big,tot); }
