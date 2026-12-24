/* lz.c IN OUT : makes a program smaller, for computers whose cartridge or tape is too short. Unpackers: unlz6809.s and others here.
   Bits come from bytes of their own, highest first. A run of bytes: its length, then the bytes. A copy: bit 0 = same distance as last time, bit 1 = new distance:
   the high part plus 1 as a length (256 = the end), the low byte; then the length (less 1 for a new distance). After a run always a copy comes, after a copy bit 0 = a run, 1 = a copy with a new distance.
   Lengths: for every bit after the first one a 0 and the bit, then a 1. The first thing is a run. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAX 65536
typedef struct { int cost,from,len,off,last,kind; } N;	/* kind 0 run, 1 same distance, 2 new distance */
static unsigned char d[MAX],o[MAX*2]; static N L[MAX+1],M[MAX+1]; static int head[MAX],next_[MAX],n,op,bp=-1,mask=0;
static int g(int v) { int b=0; while (v>>=1) ++b; return 2*b+1; }
static void bit(int b) { if (!mask) { bp=op++; o[bp]=0; mask=128; } if (b) o[bp]|=mask; mask>>=1; }
static void gam(int v) { int b=0; while (v>>(b+1)) ++b; while (b--) { bit(0); bit(v>>b&1); } bit(1); }
static void put(N* a,int cost,int from,int len,int off,int last,int kind) { if (cost<a->cost) { a->cost=cost; a->from=from; a->len=len; a->off=off; a->last=last; a->kind=kind; } }
int main(int c,char** v) {
	FILE* f=fopen(v[1],"rb"); int i,k,j,s; n=fread(d,1,MAX,f); fclose(f);
	for (i=0;i<=n;++i) L[i].cost=M[i].cost=1<<30; M[0].cost=-1; M[0].last=0; memset(head,-1,sizeof head);
	for (i=0;i<n;++i) {
		if (M[i].cost<1<<30) for (k=1;i+k<=n&&k<4000;++k) put(&L[i+k],M[i].cost+1+g(k)+8*k,i,k,0,M[i].last,0);
		if (L[i].cost<1<<30&&L[i].last) { int q=L[i].last; for (k=1;i+k<=n&&d[i+k-1]==d[i+k-1-q];++k) put(&M[i+k],L[i].cost+1+g(k),i,k,q,q,1); }
		s=L[i].cost<M[i].cost?0:1; { int base=(s?M[i].cost:L[i].cost),best=1; if (i+1<n) { int h=d[i]|d[i+1]<<8;
			for (j=head[h];j>=0;j=next_[j]) { int q=i-j,m=2; if (q>32000) break; while (i+m<n&&d[i+m]==d[j+m]) ++m; for (k=best+1;k<=m;++k) put(&M[i+k],base+1+g((q-1>>8)+1)+8+g(k-1),i,k,q,q,2|s<<2); if (m>best) best=m; }
			next_[i]=head[h]; head[h]=i; } }
	}
	{ static N st[MAX]; int t=0,m; N* a; i=n; m=L[n].cost<M[n].cost?0:1; if (n==0) return 1;
	while (i>0) { a=m?&M[i]:&L[i]; st[t++]=*a; if (a->kind==0) m=1; else if (a->kind==1) m=0; else m=a->kind>>2; i=a->from; }
	i=0; k=t; m=0; while (t--) { a=&st[t]; if (a->kind==0) { if (i) bit(0); gam(a->len); memcpy(o+op,d+i,a->len); op+=a->len; } else if (a->kind==1) { bit(0); gam(a->len); } else { bit(1); gam((a->off-1>>8)+1); o[op++]=(a->off-1)&255; gam(a->len-1); } i+=a->len; }
	bit(1); gam(256); }
	{ /* unpack again and compare */ static unsigned char u[MAX+999]; int p=0,w=0,q=0,run=1; mask=0; 
#define B ({ if (!mask) { bp=p++; mask=128; } int z=!!(o[bp]&mask); mask>>=1; z; })
#define G ({ int x=1; while (!B) x=x*2+B; x; })
	for (;;) { if (run) { k=G; while (k--) u[w++]=o[p++]; if (!B) { k=G; while (k--) { u[w]=u[w-q]; ++w; } run=!B; if (run) continue; } } j=G; if (j==256) break; q=(j-1<<8)+o[p++]+1; k=G+1; while (k--) { u[w]=u[w-q]; ++w; } run=!B; }
	if (w!=n||memcmp(u,d,n)||p!=op) { fprintf(stderr,"lz: wrong %d %d\n",w,n); return 1; } }
	f=fopen(v[2],"wb"); fwrite(o,1,op,f); fclose(f); printf("%d to %d\n",n,op); return 0;
}
