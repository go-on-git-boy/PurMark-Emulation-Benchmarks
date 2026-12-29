/* pack_cdtv.c : used by make_cdtv.py. Pictures of 320 x 240 numbers (32 colours) as changes, chosen for a 68000 of 7 MHz to unpack straight into bit planes: the console draws into the picture before the last one, so what is the same there costs nothing.
   pack LAMBDA LIMIT MOST [v] : LAMBDA: processor cycles that a byte on the disc is worth; LIMIT: most bytes for a picture after the first; MOST: most processor cycles.
   stdin: 8 tables of 32 x 32 (which colours count as the same from one picture to the next, 8 steps of tolerance), then the pictures. stdout: 256 places for copies (each: 1 = from the picture itself, 0 = from the last one; columns; rows; as 3 ints), then for each picture its length and codes (codes_cdtv.py). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "codes_cdtv.h"
#define W 320
#define H 240
#define C 200
typedef unsigned char u8; enum { NEW,STAY,COPY,FILL,ZERO,ONES,NEXT };
static u8 likes[8][1024],in[W*H],now[W*H],s1[W*H],s2[W*H]; /* s1, s2: the numbers that the console really shows */
static u8 a[C][H+8],p1[C][H+8],p2[C][H+8]; static int code_of[8][256],cyc_of[8][256];
typedef struct { int own,dc,dy; } Place; static Place U[4000],T[256]; static int nu,nt; static double gain[4000];
static void planes(const u8* q,u8 (*o)[H+8]) { int p,x,y,b; for (p=0;p<5;p++) for (x=0;x<40;x++) for (y=0;y<H;y++) { const u8* s=q+y*W+x*8; int t=0; for (b=0;b<8;b++) t=t<<1|(s[b]>>p&1); o[p*40+x][y]=t; } }
static float c0[H+1],cl[H+2]; static int kind[H],len[H],plc[H],lk[H];
/* the best codes for one column from its end up. ps: places to try. Gives the cost, writes nothing */
static float column(int c,int nr,float lam,const Place* ps,int np) { const u8* s=a[c]; int y,t,k,same,e; static int run[H+1],sm[H+1];
	run[H]=sm[H]=0; for (y=H-1;y>=0;y--) { sm[y]=nr>0&&s[y]==p2[c][y]?sm[y+1]+1:0; run[y]=y<H-1&&s[y]==s[y+1]?run[y+1]+1:1; }
	c0[H]=cl[H]=0; for (y=H-1;y>=0;y--) { float best=1e30f,v; int L=0,B=0,z;
		if (sm[y]==H-y) { c0[y]=0; kind[y]=9; len[y]=H-y; continue; }
		for (t=1;t<=H-y&&t<=96;t++) if (code_of[NEW][t]) { v=cyc_of[NEW][t]+lam*(1+t)+c0[y+t]; if (v<best) best=v,kind[y]=NEW,len[y]=t; }
		for (t=1;t<=sm[y];t++) if (code_of[STAY][t]) { v=cyc_of[STAY][t]+lam+c0[y+t]; if (v<best) best=v,kind[y]=STAY,len[y]=t; }
		z=s[y]==0?ZERO:s[y]==255?ONES:FILL; for (t=1;t<=run[y];t++) if (code_of[z][t]) { v=cyc_of[z][t]+lam*(z==FILL?2:1)+c0[y+t]; if (v<best) best=v,kind[y]=z,len[y]=t; }
		if (y<H-1) for (k=0;k<np;k++) { const Place* p=ps+k; int d=c+p->dc,r=y+p->dy,m,l; const u8* q; if (d<0||d>=C||r<0||r>=H-1||(!p->own&&!nr)) continue; q=(p->own?a[d]:p1[d])+r; if (q[0]!=s[y]||q[1]!=s[y+1]) continue; m=H-(r>y?r:y); for (l=2;l<m&&q[l]==s[y+l];l++) ; if (l>L) L=l,B=k; }
		for (t=2;t<=L;t++) if (code_of[COPY][t]) { v=cyc_of[COPY][t]+lam*2+c0[y+t]; if (v<best) best=v,kind[y]=COPY,len[y]=t,plc[y]=B; }
		c0[y]=best; }
	return c0[0]; }
static int enc(int nr,float lam,u8* o,double* cyc) { int c,y,n=0,last=0,t; double k=cyc_of[7][0]; for (c=0;c<C;c++) { column(c,nr,lam,T,nt); for (y=0;y<H&&kind[y]!=9;y+=len[y]) { if (c>last) { for (t=c-last;t;) { int u=t; while (!code_of[NEXT][u]) u--; o[n++]=code_of[NEXT][u]; k+=cyc_of[NEXT][u]; t-=u; } last=c; }
			o[n++]=code_of[kind[y]][len[y]]; k+=cyc_of[kind[y]][len[y]]; if (kind[y]==NEW) { memcpy(o+n,a[c]+y,len[y]); n+=len[y]; } else if (kind[y]==COPY) o[n++]=plc[y]; else if (kind[y]==FILL) o[n++]=a[c][y]; } }
	o[n++]=0; *cyc=k; return n; }
/* what the unpacker makes of the codes: has to be the picture */
static void check(const u8* o,const u8 (*own)[H+8]) { static u8 q[C][H+8]; int c=0,y=0,l; memcpy(q,p2,sizeof q); for (;;) { int b=*o++,k=codes[b].kind; l=codes[b].len; if (k==7) break; if (k==NEXT) { c+=l; y=0; continue; } if (k==COPY) { Place* p=T+*o++; while (l--) q[c][y]=(p->own?q[c+p->dc]:p1[c+p->dc])[y+p->dy],y++; } else if (k==FILL) { while (l--) q[c][y++]=*o; o++; } else if (k==NEW) while (l--) q[c][y++]=*o++; else if (k==STAY) y+=l; else while (l--) q[c][y++]=k==ZERO?0:255; }
	for (c=0;c<C;c++) if (memcmp(q[c],own[c],H)) { fprintf(stderr,"wrong in column %d\n",c); exit(1); } }
int main(int argc,char** v) { float lam0=atof(v[1]); int limit=atoi(v[2]),nr,i,k,n=0,x,y; double most=atof(v[3]); u8 *all=0; static u8 out[200000];
	for (i=0;i<CODES;i++) { code_of[codes[i].kind][codes[i].len]=i; cyc_of[codes[i].kind][codes[i].len]=codes[i].cycles; }
	fread(likes,1,sizeof likes,stdin); while (all=realloc(all,(size_t)(n+1)*W*H),fread(all+(size_t)n*W*H,1,W*H,stdin)==W*H) n++;
	/* the places: tried on some of the pictures, the 256 that save the most stay */
	for (x=-6;x<=6;x++) for (y=-28;y<=28;y++) U[nu++]=(Place){0,x,y}; for (x=-8;x<0;x++) for (y=-12;y<=12;y++) U[nu++]=(Place){1,x,y}; for (y=-1;y>=-60;y--) U[nu++]=(Place){1,0,y}; for (k=1;k<5;k++) for (x=-1;x<=1;x++) for (y=-4;y<=4;y++) U[nu++]=(Place){1,-40*k+x,y};
	if (n>2) { int st=n/9+1; for (nr=2;nr<n;nr+=st) { planes(all+(size_t)nr*W*H,a); planes(all+(size_t)(nr-1)*W*H,p1); planes(all+(size_t)(nr-2)*W*H,p2); for (i=0;i<C;i++) { column(i,nr,lam0,U,nu); for (y=0;y<H&&kind[y]!=9;y+=len[y]) if (kind[y]==COPY) gain[plc[y]]+=len[y]+1; } }
		for (nt=0;nt<256&&nt<nu;nt++) { int b=0; for (i=1;i<nu;i++) if (gain[i]>gain[b]) b=i; T[nt]=U[b]; gain[b]=-1; } } else { for (i=0;i<nu&&nt<256;i++) if (U[i].own) T[nt++]=U[i]; }
	for (i=0;i<256;i++) { int q[3]={T[i].own,T[i].dc,T[i].dy}; fwrite(q,4,3,stdout); }
	for (nr=0;nr<n;nr++) { int lv,m; double cyc; float lam; const u8* src=all+(size_t)nr*W*H;
		for (lv=0;lv<8;lv++) { for (i=0;i<W*H;i++) now[i]=nr&&likes[lv][src[i]*32+s2[i]]?s2[i]:src[i]; planes(now,a); lam=lam0; for (;;) { m=enc(nr,lam,out,&cyc); if (nr<2||m<=limit||lam>lam0*2.5) break; lam*=1.5f; } if (nr<2||(m<=limit&&cyc<=most)) break; }
		check(out,a); fwrite(&m,4,1,stdout); fwrite(out,1,m,stdout); if (argc>4) fprintf(stderr,"%d %.0f %d %d %.0f\n",nr,cyc,m,lv,lam);
		memcpy(p2,nr?p1:a,sizeof a); memcpy(p1,a,sizeof a); memcpy(s2,nr?s1:now,sizeof now); memcpy(s1,now,sizeof now); }
	return 0; }
