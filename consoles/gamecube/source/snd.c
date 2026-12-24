/* snd.c : music and noises, whole numbers, made while playing. 48000 pairs a second */
#include "bench.h"
#include <string.h>
static volatile int want=-1,hitw; static int cur=-1; static uint32_t pos; static uint32_t ph[8]; static int32_t env_[8],vol[8]; static int32_t nz=1; static int32_t lp,lp2,bang,bph,kick,kph; 
static const uint16_t note[13]={262,277,294,311,330,349,370,392,415,440,466,494,523}; /* one octave */
static uint32_t inc(int n) { int o=0; while (n>=12) { n-=12; o++; } while (n<0) { n+=12; o--; } uint32_t f=note[n]; f=o>=0?f<<o:f>>-o; return f*89478u; } /* 2^32/48000 */
static const int8_t bass[4][8]={{0,0,7,7,9,9,5,5},{0,0,0,3,5,5,3,-2},{0,7,0,7,5,12,5,7},{0,0,1,0,0,0,-2,-4}},chord[4][3]={{0,4,7},{0,3,7},{0,4,9},{0,3,6}},mel[4][16]={{12,14,16,-1,19,16,14,-1,12,11,12,-1,7,9,11,-1},{12,-1,15,12,-1,10,12,-1,17,-1,15,12,-1,10,7,-1},{12,16,19,16,21,19,16,-1,14,17,21,17,19,17,14,-1},{12,-1,-1,13,12,-1,-1,8,7,-1,-1,8,12,-1,15,-1}}; static const uint16_t beat[4]={9000,6200,5800,6900};
void snd_scene(int s) { want=s; } void snd_hit(int k) { hitw=k; }
static inline int32_t tri(uint32_t p) { int32_t a=(int32_t)(p>>16); a=a<32768?a:65535-a; return a*2-32768; }
void snd_fill(int16_t* o,int n) { if (want!=cur) { cur=want; pos=0; memset(env_,0,sizeof env_); kick=bang=0; } if (hitw) { bang=hitw>1?30000:16000; bph=0; hitw=0; }
	for (int i=0;i<n;i++) { if (cur<0) { o[i*2]=o[i*2+1]=0; continue; } uint32_t b=beat[cur],st=pos/b,in=pos%b; int bar=st/16&7; if (!in) { int r=bass[cur][bar]; if (!(st&1)||cur==1) { ph[0]=0; env_[0]=9000; vol[0]=inc(r-24+(st&4&&cur==2?12:0)); } if (!(st&3)) { kick=15000; kph=0; } int m=mel[cur][st&15]; if (m>=0) { env_[1]=6500; vol[1]=inc(m+r); } for (int k=0;k<3;k++) if (!(st&15)) { vol[2+k]=inc(chord[cur][k]+r); env_[2+k]=1800; } env_[5]=(st&7)==4?7000:(st&1)?2200:1200; }
		int32_t l=0,r=0; ph[0]+=vol[0]; l+=(tri(ph[0])>>3)*env_[0]>>12; r=l; ph[1]+=vol[1]; int32_t q=(((int32_t)ph[1]>>31)|1)*env_[1]/4+(tri(ph[1]*2)*(env_[1]>>4)>>14); l+=q; r+=q/2; for (int k=0;k<3;k++) { ph[2+k]+=vol[2+k]+k*9000; int32_t s=(int32_t)(ph[2+k]>>17)-16384; s=s*env_[2+k]>>14; l+=k==1?s/2:s; r+=k==2?s/2:s; }
		nz=nz*1664525+1013904223; int32_t w=nz>>17; int32_t hs=w*(env_[5]>>3)>>11; l+=hs; r+=hs; kph+=(kick>>1)*560+1200000; int32_t kk=(tri(kph)>>2)*(kick>>4)>>8; l+=kk; r+=kk; lp+=(w-lp)>>5; lp2+=(lp-lp2)>>4; int32_t bg=lp*3*(bang>>6)>>8; l+=bg; r+=bg; if (cur==0||cur==1) { l+=lp2*2; r+=lp*1/2; }
		if (!(i&15)) { env_[0]-=env_[0]>>8; env_[1]-=env_[1]>>9; kick-=kick>>6; bang-=bang>>9; env_[5]-=env_[5]>>5; for (int k=0;k<3;k++) env_[2+k]-=env_[2+k]>>12; }
		l=l*9/16; r=r*9/16; o[i*2]=l>32000?32000:l<-32000?-32000:l; o[i*2+1]=r>32000?32000:r<-32000?-32000:r; pos++; } }
