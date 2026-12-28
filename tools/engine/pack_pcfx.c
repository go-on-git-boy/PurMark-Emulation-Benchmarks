/* pack_pcfx.c : used by make_pcfx.py. LZ4 blocks chosen for a V810 to unpack, not only to be small: copies from a whole number of words back are cheap there, byte by byte ones are dear.
   pack LAMBDA < pictures of N bytes each > for each picture: length (4 bytes), block. The picture before is the dictionary; NEW with a 0 length of dictionary for the first */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define N 61440
static unsigned char w[2*N]; static int head[1<<16],chain[2*N]; static float cost[N+1]; static int mlen[N],moff[N];
static unsigned hash(const unsigned char* p) { unsigned v; memcpy(&v,p,4); return (v*2654435761u)>>16; }
static float copy_cost(int off,int len) { if (off<3) return 25+len*1.3f; if (!(off&3)) return 15+len*1.6f; if (off<8||len<12) return 10+len*13.f; return 70+len*3.3f; }
int main(int c,char** v) { float lam=c>1?atof(v[1]):12,seq=c>2?atof(v[2]):110; int first=1;
	while (fread(w+N,1,N,stdin)==N) { int base=first?N:0; int i,p; memset(head,-1,sizeof head);
		for (p=base;p<2*N-4;p++) { unsigned h=hash(w+p); chain[p]=head[h]; head[h]=p; }
		cost[N]=0;
		for (i=N-1;i>=0;i--) { int at=N+i,max=N-5-i; float best=cost[i+1]+lam+9; mlen[i]=0;
			if (max>=4) { int cl[4]={0},co[4]={0}; static const int fixed[]={1,2,4,256,512,N,N-4,N+4,N-256,N+256,N-512,N+512,N-252,N-260,N+252,N+260}; int k,q,depth;
				#define TRY(o_) { int o=(o_); if (o>0&&o<65536&&at-o>=base) { int l=0,m=at-o<N&&N-(at-o)<max?N-(at-o):max; /* a copy from the picture before stays in it */ while (l<m&&w[at+l]==w[at+l-o]) l++; if (l>=4) { int kind=o<3?0:!(o&3)?1:2; if (l>cl[kind]) cl[kind]=l,co[kind]=o; } } }
				for (k=0;k<16;k++) TRY(fixed[k]);
				/* other places with the same four points: the chain is in order of place, newest first, start before "at" */
				for (q=chain[at],depth=0;q>=0&&depth<40;q=chain[q],depth++) if (at-q<65536) TRY(at-q);
				for (k=0;k<3;k++) if (cl[k]) { int l=cl[k],o=co[k],t; for (t=l;t>=4;) { float s=cost[i+t]+copy_cost(o,t)+seq+lam*(3+(t>18?1+(t-19)/255:0)); if (s<best) best=s,mlen[i]=t,moff[i]=o; if (t>40&&t<l-8) t=40; else t--; } }
			}
			cost[i]=best; }
		{ static unsigned char out[2*N]; int n=0,lit=0; 
			#define LEN(x) { int r=(x)-15; while (r>=255) out[n++]=255,r-=255; out[n++]=r; }
			for (i=0;i<N;) { if (!mlen[i]) { i++; continue; } { int ll=i-lit,m=mlen[i]-4; out[n++]=(ll<15?ll:15)<<4|(m<15?m:15); if (ll>=15) LEN(ll); memcpy(out+n,w+N+lit,ll); n+=ll; out[n++]=moff[i]&255; out[n++]=moff[i]>>8; if (m>=15) LEN(m); i+=mlen[i]; lit=i; } }
			{ int ll=N-lit; out[n++]=(ll<15?ll:15)<<4; if (ll>=15) LEN(ll); memcpy(out+n,w+N+lit,ll); n+=ll; }
			fwrite(&n,4,1,stdout); fwrite(out,1,n,stdout); }
		memcpy(w,w+N,N); first=0; }
	return 0; }
