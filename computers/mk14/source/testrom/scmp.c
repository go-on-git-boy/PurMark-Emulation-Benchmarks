/* scmp.c: the SC/MP processor in plain C, for looking into the game: scmp ROM PROGRAM ADDRESS NUMBER [PICTURE]: NUMBER times the places 0880-08B8 when the program comes to ADDRESS */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned char u8; typedef unsigned short u16; static u8 m[4096]; static u16 P[4]; static u8 A,E,S; static unsigned long cy;
static u16 a12(u16 p,int d){return ((p+d)&0xfff)|(p&0xf000);}
static u16 ea(int o){int r=o&3; u16 p=P[r]; u8 b=m[P[0]&0xfff]; P[0]=a12(P[0],1); signed char d=b==0x80?(signed char)E:(signed char)b; u16 e=a12(p,d); if(o&4){P[r]=e; return d<0?e:p;} return e;}
static void add(u8 v){int t=A+v+(S>>7); A=t; S=(S&0x7f)|(t>255?128:0);}
int main(int c,char**v){FILE*f=fopen(v[1],"rb"); fread(m,1,512,f); f=fopen(v[2],"rb"); fread(m+512,1,3584,f); m[0x7ff]=0x5a; int at=strtol(v[3],0,16),n=atoi(v[4]);
 while(n&&cy<200000000){ if((P[0]&0xfff)==at){n--; printf("%9lu P1 %03X A %02X E %02X:",cy,P[1]&0xfff,A,E); for(int i=0;i<57;i++)printf("%s%02X",i%8?" ":"  ",m[0x880+i]); puts(""); if(c>5)for(int y=0;y<32;y++){for(int x=0;x<64;x++)putchar(m[strtol(v[5],0,16)+y*8+x/8]>>(7-x%8)&1?35:46);puts("");}}
  u8 o=m[P[0]&0xfff],t; P[0]=a12(P[0],1); u16 e;
  if(o&128){ if(o==0x8f){t=m[P[0]&0xfff];P[0]=a12(P[0],1);cy+=13+2*A+514*t;A=255;continue;}
   int k=o&0xf8; if(k>=0xc0){ if((o&7)==4){t=m[P[0]&0xfff];P[0]=a12(P[0],1);cy+=10;} else {e=ea(o);cy+=18; if(k==0xc8){m[e&0xfff]=A;continue;} t=m[e&0xfff];}
     switch(k){case 0xc0:A=t;break;case 0xd0:A&=t;break;case 0xd8:A|=t;break;case 0xe0:A^=t;break;case 0xf0:add(t);cy++;break;case 0xf8:add(~t);cy+=2;break;default:printf("bad %02X\n",o);return 1;} continue;}
   if((o&0xfc)==0xa8||(o&0xfc)==0xb8){e=ea(o);A=m[e&0xfff]+=(o&16)?-1:1;cy+=22;continue;}
   if(k==0x90||k==0x98){signed char d=m[P[0]&0xfff];P[0]=a12(P[0],1);int j=o>>2&3; cy+=9; if(j==0||(j==1&&!(A&128))||(j==2&&!A)||(j==3&&A)){P[0]=a12(P[o&3],d);cy+=2;} continue;}
   printf("bad %02X at %03X\n",o,P[0]-1); return 1;}
  cy+=6; switch(o){case 8:break;case 0x40:A=E;break;case 1:t=A;A=E;E=t;break;case 0x50:A&=E;break;case 0x58:A|=E;break;case 0x60:A^=E;break;case 0x70:add(E);break;case 0x78:add(~E);break;
   case 0x30:case 0x31:case 0x32:case 0x33:t=A;A=P[o&3];P[o&3]=(P[o&3]&0xff00)|t;cy+=2;break; case 0x34:case 0x35:case 0x36:case 0x37:t=A;A=P[o&3]>>8;P[o&3]=(P[o&3]&255)|t<<8;cy+=2;break;
   case 0x3c:case 0x3d:case 0x3e:case 0x3f:e=a12(P[0],-1);P[0]=a12(P[o&3],1);P[o&3]=e;cy++;break;
   case 0x1c:A>>=1;break;case 0x1d:A=A>>1|(S&128);break;case 0x1e:A=A>>1|A<<7;break;case 0x1f:t=A&1;A=A>>1|(S&128);S=(S&127)|t<<7;break;
   case 2:S&=127;break;case 3:S|=128;break;case 6:A=S;break;case 7:S=A;break;default:printf("bad %02X at %03X\n",o,P[0]-1);return 1;}
 }
 printf("%lu\n",cy);}
