// dpcm.c : turns a sound into the 1-bit steps of the NES sample channel. For every bit it keeps the 64 best ways so far, and it weighs the error like an ear: low and middle notes count more than hiss
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define N 64
typedef struct { float a,b,cost; int lv,from; unsigned char bit; } S;
static int cmp(const void* x,const void* y) { float a=((S*)x)->cost,b=((S*)y)->cost; return a<b?-1:a>b; }
int main(int c,char** v) { // in: floats, the level wanted (0 to 127); out: bytes, first bit lowest. The channel starts at 64
	FILE* f=fopen(v[1],"rb"); fseek(f,0,2); int n=ftell(f)/4&~7; rewind(f); float* w=malloc(n*4+32); if (fread(w,4,n,f)!=n) return 1; fclose(f); int* back=malloc((size_t)n*N*sizeof(int)); S s[N],t[2*N]; int k=1; s[0]=(S){0,0,0,64,0,0}; float p=atof(v[3]),q=.02f;
	for (int i=0;i<n;i++) { int m=0; for (int j=0;j<k;j++) for (int b=0;b<2;b++) { S x=s[j]; int l=x.lv+(b?2:-2); if (l>126||l<0) l=x.lv; float e=l-w[i]; x.a+=(e-x.a)*p; x.b+=(x.a-x.b)*p; x.cost+=x.b*x.b+q*e*e; x.lv=l; x.from=j; x.bit=b; t[m++]=x; }
		if (m>N) { float lo=1e30; qsort(t,m,sizeof(S),cmp); } k=0; for (int j=0;j<m&&k<N;j++) s[k++]=t[j]; float o=s[0].cost; for (int j=0;j<k;j++) { if (s[j].cost<o) o=s[j].cost; } for (int j=0;j<k;j++) { back[(size_t)i*N+j]=s[j].from<<1|s[j].bit; s[j].cost-=o; } }
	unsigned char* o=calloc(n/8,1); int j=0; for (int i=1;i<k;i++) if (s[i].cost<s[j].cost) j=i; for (int i=n-1;i>=0;i--) { int b=back[(size_t)i*N+j]; o[i>>3]|=(b&1)<<(i&7); j=b>>1; }
	f=fopen(v[2],"wb"); fwrite(o,1,n/8,f); fclose(f); return 0; }
