/* psg.c : turns a sound into one byte for each sample: which of the three tone channels of the sound chip gets which new loudness, so that the sum of the three follows the sound. For every sample it keeps the best ways so far and looks which one ends up nearest */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define N 64
#define C (N*40)
typedef struct { float a,cost; unsigned short s; short from; unsigned char byte; } S;
static float L[16]; static float SUM[4096];
static int cmp(const void* x,const void* y) { float a=((S*)x)->cost,b=((S*)y)->cost; return a<b?-1:a>b; }
int main(int c,char** v) { /* in: floats, the sum wanted (0 to 3); out: bytes. argv[3]: how much the error of the sample before counts */
	FILE* f=fopen(v[1],"rb"); fseek(f,0,2); int n=ftell(f)/4; rewind(f); float* w=malloc(n*4+4); if (fread(w,4,n,f)!=n) return 1; fclose(f); float p=atof(v[3]); int T=atoi(v[4]); /* writes for each sample */ { float* q=malloc((size_t)n*T*4); for (int i=0;i<n*T;i++) q[i]=w[i/T]; w=q; n*=T; }
	for (int i=0;i<15;i++) L[i]=powf(10,-i/10.f); L[15]=0; for (int i=0;i<4096;i++) SUM[i]=L[i&15]+L[i>>4&15]+L[i>>8];
	short* back=malloc((size_t)n*N*2); unsigned char* by=malloc((size_t)n*N); static S s[N],t[C]; int k=1; s[0]=(S){0,0,0xFFF,0,0}; static int seen[4096]; double err=0;
	for (int i=0;i<n;i++) { int m=0; for (int j=0;j<k;j++) { for (int ch=0;ch<3;ch++) { int sh=ch*4,rest=s[j].s&~(15<<sh); float base=SUM[rest|15<<sh],need=w[i]-base; /* the three loudnesses around what is needed, and the same as before */
			int g=need<=.02f?15:(int)(-10*log10f(need)); if (g<0) g=0; if (g>15) g=15; for (int d=-1;d<3;d++) { int l=g+d; if (l<0||l>15) continue; S x=s[j]; x.s=rest|l<<sh; float e=SUM[x.s]-w[i]; if (i%T==T-1) { x.a=e+p*s[j].a; x.cost+=x.a*x.a; }  x.from=j; x.byte=0x90|ch<<5|l; t[m++]=x; } } }
		qsort(t,m,sizeof(S),cmp); int q=0; for (int j=0;j<m&&q<N;j++) { /* the same three loudnesses in another order are the same way */ int a=t[j].s&15,b=t[j].s>>4&15,d=t[j].s>>8,x; if (a>b) x=a,a=b,b=x; if (b>d) x=b,b=d,d=x; if (a>b) x=a,a=b,b=x; x=a|b<<4|d<<8; if (seen[x]==i+1) continue; seen[x]=i+1; s[q]=t[j]; back[(size_t)i*N+q]=t[j].from; by[(size_t)i*N+q]=t[j].byte; q++; } k=q; float o=s[0].cost; if (i%T==T-1) err+=o; for (int j=0;j<k;j++) s[j].cost-=o; }
	unsigned char* o=malloc(n); int j=0; for (int i=n-1;i>=0;i--) { o[i]=by[(size_t)i*N+j]; j=back[(size_t)i*N+j]; } f=fopen(v[2],"wb"); fwrite(o,1,n,f); fclose(f); fprintf(stderr,"error %.4f\n",sqrt(err/n)); return 0; }
