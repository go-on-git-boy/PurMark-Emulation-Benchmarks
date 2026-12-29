/* pack_cd32.c : used by make_cd32.py. Pictures of 320 x 240 numbers as changes, chosen for a 68020 of 14 MHz to unpack: the console draws into the picture before the last one, so what is the same there costs nothing.
   pack LAMBDA LIMIT < pictures > for each picture: length (4 bytes), 240 words (which tenths of a line differ from the picture before the last), codes. LAMBDA: processor cycles that a byte on the disc is worth; LIMIT: most bytes for a picture after the second, LAMBDA goes up until it fits.
   Codes: 00-3F n+1 new points | 40-7E n+1 stay, 7F and a word: so many stay | 80-BE n+3 from the last picture, moved by the word behind it, BF: word, word | C0-FE n+3 of one colour, FF: word, colour */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 320
#define H 240
#define N (W*H)
typedef unsigned char u8;
static u8 a[N+8],p1[N+8],p2[N+8]; static int head[1<<16],chain[N]; static float c0[N+1],cl[N+2]; static u8 kind[N],lk[N]; static int len[N],off[N],ml[N],mo[N]; /* ml, mo: the longest match of every place, found once for all tries of a picture */
static unsigned hash(const u8* p) { unsigned v; memcpy(&v,p,4); return (v*2654435761u)>>16; }
static float copy_cost(int l) { return l<12?100+l*13.f:150+l*5.5f; }
static float fill_cost(int l) { return l<12?90+l*9.f:140+l*2.4f; }
static int enc(int nr,float lam,u8* out,int again) { int i,k,n=0; c0[N]=0; cl[N]=0; cl[N+1]=0;
	static int same[N+1],run[N+1]; same[N]=0; run[N]=0; for (i=N-1;i>=0;i--) { same[i]=nr>1&&a[i]==p2[i]?same[i+1]+1:0; run[i]=i<N-1&&a[i]==a[i+1]?run[i+1]+1:1; }
	for (i=N-1;i>=0;i--) { float best=1e30f,s; int r;
		s=70+lam+14+lam+cl[i+1]; best=s; kind[i]=0;
		if ((r=same[i])) { if (r>65535) r=65535; s=45+lam*(r>63?3:1)+c0[i+r]; if (s<best) best=s,kind[i]=1,len[i]=r; }
		if ((r=run[i])>=3) { if (r>65535) r=65535; s=fill_cost(r)+lam*(r>65?4:2)+c0[i+r]; if (s<best) best=s,kind[i]=3,len[i]=r; }
		if (nr>0&&i<N-4&&!(same[i]>40&&i&7)) { static const int fixed[]={0,1,-1,2,-2,W,-W,W+1,W-1,-W+1,-W-1,2*W,-2*W,3,-3}; int q,d,L=0,O=0;
			#define TRY(o_) { int o=(o_),s0=i+o; if (s0>=0&&o>=-32768&&o<32768) { int l=0,m=N-(s0>i?s0:i); while (l<m&&a[i+l]==p1[s0+l]) l++; if (l>L) L=l,O=o; } }
			if (again&&i+1<N&&kind[i+1]==2&&off[i+1]!=mo[i]) TRY(off[i+1]); if (again&&ml[i]>L) L=ml[i],O=mo[i]; if (!again) {
			for (k=0;k<15;k++) TRY(fixed[k]);
			if (i+1<N&&kind[i+1]==2) TRY(off[i+1]);
			if (L<200) for (q=head[hash(a+i)],d=0;q>=0&&d<24;q=chain[q],d++) TRY(q-i); ml[i]=L; mo[i]=O; }
			if (L>=4) { int t; for (t=L;t>=4;) { s=copy_cost(t)+lam*(t>65?5:3)+c0[i+t]; if (s<best) best=s,kind[i]=2,len[i]=t,off[i]=O; if (t>40&&t<L-8) t=40; else t--; } } }
		c0[i]=best; s=14+lam+cl[i+1]; if (best<=s) cl[i]=best,lk[i]=0; else cl[i]=s,lk[i]=1; }
	for (i=0;i<N;) { int l=len[i];
		#define W16(v) (out[n++]=(v)>>8&255,out[n++]=(v)&255)
		if (kind[i]==0) { int j=i+1; while (j<N&&lk[j]&&j-i<64) j++; out[n++]=j-i-1; memcpy(out+n,a+i,j-i); n+=j-i; i=j; if (0) kind[i]=0; if (i<N&&lk[i]) kind[i]=0; continue; }
		if (kind[i]==1) { if (l<64) out[n++]=0x3F+l; else out[n++]=0x7F,W16(l); }
		else if (kind[i]==2) { if (l<66) out[n++]=0x80+l-3; else out[n++]=0xBF,W16(l); W16(off[i]); }
		else { if (l<66) out[n++]=0xC0+l-3; else out[n++]=0xFF,W16(l); out[n++]=a[i]; }
		i+=l; }
	return n; }
int main(int c,char** v) { float lam0=atof(v[1]); int limit=atoi(v[2]),nr=0,i,k; static u8 out[3*N]; double cyc=0;
	while (fread(a,1,N,stdin)==N) { int n,again=0; float lam=lam0; u8 bits[H*2];
		memset(head,-1,sizeof head); for (i=0;i<N-4;i++) { unsigned h=hash(p1+i); chain[i]=head[h]; head[h]=i; }
		for (;;) { n=enc(nr,lam,out,again); again=1; if (nr<2||n<=limit||lam>400) break; lam=lam*1.6f+4; }
		for (k=0;k<H;k++) { int w=0,g; for (g=0;g<10;g++) if (nr<2||memcmp(a+k*W+g*32,p2+k*W+g*32,32)) w|=0x8000>>g; bits[k*2]=w>>8; bits[k*2+1]=w; }
		while (n&3) out[n++]=0;
		k=n+sizeof bits; fwrite(&k,4,1,stdout); fwrite(bits,1,sizeof bits,stdout); fwrite(out,1,n,stdout); memcpy(p2,p1,N); memcpy(p1,a,N); nr++; }
	return 0; }
