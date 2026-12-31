// disc.c: writes a video disc for the Bandai Playdia. disc PICTURES SOUND TITLE FILM RESULT OUT.bin
// PICTURES: 248x216 RGB, one after another, first TITLE of them for the title page, then FILM, then RESULT; SOUND: 37800 Hz, one voice, 16 bit
// 75 sectors a second, 15 pictures a second: every picture gets 5 sectors, the last one closes it (F2), every eighth sector is sound.
// The last RESULT pictures repeat for ever by a jump on the disc. Every picture takes as many bits as its sectors hold.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8; typedef unsigned int u32;
enum {W=248,H=216,LEAD=150};
static u8 rgb[W*H*3],buf[1<<16]; static int nb;                          // bits so far
static void bits(u32 v,int n){ while(n--){ if(!(nb&7)) buf[nb>>3]=0; if(v>>n&1) buf[nb>>3]|=128>>(nb&7); nb++; } }
// ---- pictures: blocks of 4x4, pairs of (zeros before, value) in codes of 2 to 13 bits
static const struct {unsigned short c; u8 n,run,lev;} CODE[63]={{16,13,0,25},{17,13,5,4},{18,13,0,24},{19,13,0,23},{20,13,3,8},{21,13,3,7},{22,13,3,6},{23,13,2,8},{24,13,2,7},{25,13,2,6},{26,13,1,9},{27,13,1,8},{28,13,1,7},{29,13,0,22},{30,13,0,21},{31,13,0,20},
{16,12,9,1},{17,12,8,1},{18,12,7,1},{19,12,5,3},{20,12,5,2},{21,12,4,5},{22,12,4,4},{23,12,4,3},{24,12,3,5},{25,12,3,4},{26,12,2,5},{27,12,1,6},{28,12,0,19},{29,12,0,18},{30,12,0,17},{31,12,0,16},
{8,10,3,3},{9,10,2,4},{10,10,2,3},{11,10,1,5},{12,10,0,15},{13,10,0,14},{14,10,0,13},{15,10,0,12},{4,8,6,1},{5,8,4,2},{6,8,3,2},{7,8,1,4},{4,7,5,1},{5,7,2,2},{6,7,0,8},{7,7,0,7},{4,6,4,1},{5,6,1,2},{6,6,0,6},{7,6,0,5},
{36,8,1,3},{37,8,0,11},{38,8,0,10},{39,8,0,9},{5,5,3,1},{6,5,2,1},{7,5,0,4},{8,4,1,1},{9,4,0,3},{5,3,0,2},{3,2,0,1}};
static signed char where[16][26]; static const int SCAN[16]={0,1,4,8,5,2,3,6,9,12,13,10,7,11,14,15};
static u8 QL[16],QC[16]; static float dct[4][4],plane[3][W*H];
static void prepare(void){
	memset(where,-1,sizeof where); for(int i=0;i<63;i++) where[CODE[i].run][CODE[i].lev]=i;
	for(int v=0;v<4;v++) for(int u=0;u<4;u++){ QL[v*4+u]=16+(u+v)*5; QC[v*4+u]=18+(u+v)*9; }
	for(int u=0;u<4;u++) for(int x=0;x<4;x++) dct[u][x]=(u?sqrt(.5):.5)*cos((2*x+1)*u*M_PI/8);
}
static void split(void){ // into light and two colours, these at half the size
	memset(plane,0,sizeof plane);
	for(int y=0;y<H;y++) for(int x=0;x<W;x++){ u8*p=rgb+(y*W+x)*3; float r=p[0],g=p[1],b=p[2],l=.299f*r+.587f*g+.114f*b; plane[0][y*W+x]=l-128; int k=y/2*(W/2)+x/2; plane[1][k]+=(b-l)/1.772f/4; plane[2][k]+=(r-l)/1.402f/4; }
}
static int block(float*p,int stride,const u8*q,int f,int*pred,int keep){
	float t[4][4],c; int l[16];
	for(int y=0;y<4;y++) for(int u=0;u<4;u++){ c=0; for(int x=0;x<4;x++) c+=p[y*stride+x]*dct[u][x]; t[y][u]=c; }
	for(int v=0;v<4;v++) for(int u=0;u<4;u++){ c=0; for(int y=0;y<4;y++) c+=t[y][u]*dct[v][y]; c*=64.f/(q[v*4+u]*f); float a=fabsf(c); int n=v|u?(int)(a+.38f):(int)(a+.5f); l[v*4+u]=c<0?-n:n; }
	int dc=l[0]; l[0]-=*pred; if(keep) *pred=dc;
	int run=0,pos=0;
	for(int i=0;i<16;i++){
		int v=l[SCAN[i]]; if(!v){ run++; continue; }
		int a=abs(v),k=a<26?where[run][a]:-1; if(a>511) return 0;
		if(k>=0){ bits(CODE[k].c,CODE[k].n); bits(v<0,1); } else { bits(8,6); bits(run,4); bits(v&1023,10); }
		run=0; pos=i+1;
	}
	if(pos<16) bits(1,2);
	return 1;
}
static int picture(int f){
	nb=0; bits(0x400,19); bits(1,3); bits(0,2); bits(f,8); for(int i=0;i<16;i++) bits(QL[i],8); for(int i=0;i<16;i++) bits(QC[i],8);
	for(int r=0;r<27;r++){
		bits(0x20<<5|(r+1),19); int pred[3]={0,0,0};
		for(int m=0;m<31;m++){
			for(int b=0;b<4;b++) if(!block(plane[0]+(r*8+b/2*4)*W+m*8+b%2*4,W,QL,f,pred,b==0)) return 0;
			for(int c=1;c<3;c++) if(!block(plane[c]+r*4*(W/2)+m*4,W/2,QC,f,pred+c,1)) return 0;
		}
	}
	bits(0x21,14); while(nb&7) bits(0,1);
	return 1;
}
// ---- sound: groups of 8 times 28 values, the filter and the size of the steps that fit best
static short*snd; static long ns,at; static int s1,s2;
static void sound(u8*d){
	static const int K0[4]={0,60,115,98},K1[4]={0,0,-52,-55};
	for(int g=0;g<18;g++,d+=128) for(int u=0;u<8;u++){
		double best=1e30; int bh=0,b1=0,b2=0; u8 bn[28]={0};
		for(int f=0;f<4;f++) for(int r=0;r<13;r++){
			int p1=s1,p2=s2; double e=0; u8 n[28];
			for(int i=0;i<28&&e<best;i++){
				int x=at+i<ns?snd[at+i]:0,p=(K0[f]*p1+K1[f]*p2+32)/64,st=1<<(12-r),q=(int)floor((double)(x-p)/st+.5); q=q<-8?-8:q>7?7:q;
				int o=q*st+p; o=o<-32768?-32768:o>32767?32767:o; e+=(double)(x-o)*(x-o); p2=p1; p1=o; n[i]=q&15;
			}
			if(e<best){ best=e; bh=f<<4|r; b1=p1; b2=p2; memcpy(bn,n,28); }
		}
		s1=b1; s2=b2; at+=28; int h=u<4?u:u+4; d[h]=d[h+4]=bh;
		for(int i=0;i<28;i++) d[16+i*4+u/2]|=u&1?bn[i]<<4:bn[i];
	}
}
// ---- sectors with their sums
static u32 ET[256]; static u8 F[256],B[256]; static FILE*out; static int lba;
static void ecc(u8*d,int ma,int mi,int mu,int inc){
	u8*o=d+ma*mi; for(int j=0;j<ma;j++){ int k=(j>>1)*mu+(j&1); u8 x=0,y=0; for(int i=0;i<mi;i++){ u8 t=d[k]; k+=inc; if(k>=ma*mi) k-=ma*mi; x=F[x^t]; y^=t; } x=B[F[x]^y]; o[j]=x; o[j+ma]=x^y; }
}
static void sector(int file,int sub,const u8*data){
	static u8 s[2352]; memset(s,0,2352); memset(s+1,255,10); int m=lba+150,form2=sub&32,n=form2?2324:2048; u32 c=0;
	memcpy(s+24,data,n); s[16]=s[20]=file; s[18]=s[22]=sub;
	for(int i=16;i<24+n;i++) c=c>>8^ET[(c^s[i])&255];
	for(int i=0;i<4;i++) s[24+n+i]=c>>(8*i);
	if(!form2){ ecc(s+12,86,24,2,86); ecc(s+12,52,43,86,88); }
	int t[3]={m/4500,m/75%60,m%75}; for(int i=0;i<3;i++) s[12+i]=t[i]/10<<4|t[i]%10; s[15]=2;
	fwrite(s,2352,1,out); lba++;
}
static u8 d[2400]; static int is_sound(int l){ l-=LEAD; return (l%8==7&&l%5!=4)||(l%8==6&&(l+1)%5==4); }
static void audio(void){ memset(d,0,2324); sound(d); sector(1,0x64,d); }
int main(int c,char**v){
	FILE*P=fopen(v[1],"rb"),*S=fopen(v[2],"rb"); int nt=atoi(v[3]),nf=atoi(v[4]),nr=atoi(v[5]),lo=999,hi=0; double sum=0; out=fopen(v[6],"wb");
	fseek(S,0,2); ns=ftell(S)/2; rewind(S); snd=malloc(ns*2); if(fread(snd,2,ns,S)!=ns) return 1;
	for(int i=0;i<256;i++){ u32 e=i; for(int k=0;k<8;k++) e=e>>1^(e&1?0xD8018001:0); ET[i]=e; F[i]=i<<1^(i&128?0x1D:0); } for(int i=0;i<256;i++) B[i^F[i]]=i;
	prepare(); memset(d,0,2048); while(lba<LEAD) sector(0,8,d);
	int loop=0;
	for(int n=0;n<nt+nf+nr;n++){
		if(fread(rgb,sizeof rgb,1,P)!=1) return 2;
		if(n==nt+nf) loop=lba;
		split(); int room=2013; for(int i=0;i<4;i++) if(!is_sound(lba+i)) room+=2047;
		if(n<nt||n>=nt+nf) room=2013+3*2047; // the same picture again and again: always the same steps, so that nothing shimmers
		int a=9,b=255; while(a<b){ int m=(a+b)/2; if(picture(m)&&nb/8<=room) b=m; else a=m+1; } // the finest steps that fit
		if(!picture(a)||nb/8>room){ fprintf(stderr,"picture %d does not fit\n",n); return 3; }
		if(n>=nt&&n<nt+nf){ sum+=a; if(a<lo) lo=a; if(a>hi) hi=a; }
		int used=nb/8,o=0; memset(buf+used,255,sizeof buf-used);
		for(int i=0;i<4;i++){ if(is_sound(lba)){ audio(); continue; } d[0]=0xF1; memcpy(d+1,buf+o,2047); o+=2047; sector(1,8,d); }
		memset(d,0,35); d[0]=0xF2; memcpy(d+35,buf+o,2013); sector(1,8,d);
	}
	// back to the result page, whatever is pressed: only the first of the seven targets is there. A target counts minutes, seconds and steps of five sectors
	int t=loop+150; memset(d,255,2048); d[0]=0xF2; d[1]=0x64; d[2]=0; d[3]=t/4500; d[4]=t/75%60; d[5]=t%75/5; if(t%5) return 4; sector(1,9,d);
	fclose(out); printf("sectors %d, steps %d to %d, on average %.1f, result page at %d\n",lba,lo,hi,sum/nf,loop); return 0;
}
