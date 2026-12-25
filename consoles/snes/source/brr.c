/* brr.c : sound to the 9 byte blocks of the Super Nintendo. brr IN.s16 OUT.brr LOOPBLOCKS : every so many blocks one with the marks "end" and "again" (0: only the last, without "again") */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int clamp(int v) { return v>32767?32767:v<-32768?-32768:v; }
static const int A[4]={0,60,115,98},B[4]={0,0,-52,-55},S[4]={0,6,6,6};
static int guess(int f,int p1,int p2) { return f==0?0:f==1?p1-(p1>>4):f==2?p1*2+((-p1*3)>>5)-p2+(p2>>4):p1*2+((-p1*13)>>6)-p2+((p2*3)>>4); }
int main(int c,char** v) { FILE* f=fopen(v[1],"rb"); fseek(f,0,2); long n=ftell(f)/2; rewind(f); short* x=calloc(n+16,2); if (fread(x,2,n,f)!=n) return 1; fclose(f); long bl=(n+15)/16,loop=atol(v[3]); f=fopen(v[2],"wb"); int h1=0,h2=0;
	for (long b=0;b<bl;b++) { double best=1e30; unsigned char o[9]; int b1=0,b2=0; for (int k=b?0:0;k<(b?4:1);k++) for (int sh=0;sh<13;sh++) { int p1=h1,p2=h2; double e=0; unsigned char q[9]={sh<<4|k<<2}; for (int i=0;i<16;i++) { int t=x[b*16+i]/2,g=guess(k,p1,p2),d=t-g,bs=0; double be=1e30; int bv=0,r0=(d*2+(sh?(1<<(sh-1)):0))>>sh; for (int z=r0-1;z<=r0+1;z++) { if (z<-8||z>7) continue; int y=clamp(((z<<sh)>>1)+g); y=(short)(y*2)>>1; double w=(double)(t-y)*(t-y); if (w<be) be=w,bs=z,bv=y; } if (be>1e29) { bs=d<0?-8:7; bv=clamp(((bs*(1<<sh))>>1)+g); bv=(short)(bv*2)>>1; be=(double)(t-bv)*(t-bv); } e+=be; q[1+i/2]|=(bs&15)<<(i&1?0:4); p2=p1; p1=bv; } if (e<best) best=e,memcpy(o,q,9),b1=p1,b2=p2; }
		h1=b1; h2=b2; if (loop?b%loop==loop-1:b==bl-1) o[0]|=loop?3:1; fwrite(o,1,9,f); }
	return fclose(f); }
