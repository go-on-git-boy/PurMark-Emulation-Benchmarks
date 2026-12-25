/* mixer.h : the music and the noises, worked out by the console's processor: 24000 values a second, left and right.
   The console's part calls mix_open once and then mix_block for every picture change (400 values each), also ahead of time. */
#ifndef MIXALLOC
#define MIXALLOC be_alloc
#endif
#define MR 24000
#define MB 400 /* values for one picture change */
enum { STR,BASS,LEAD,BELL,KICK,SNARE,HAT,BOOM,WIND,ENG,ZAP,WAVES };
static i16* wav[WAVES]; static int wlen[WAVES],wloop[WAVES]; static U32 mrs=7; static float* wt;
static float mrnd(void) { mrs=mrs*1664525u+1013904223u; return (i32)mrs*(1/2147483648.f); }
static float* wnew(int k,int n,int loop) { load_step(); if (!wt) wt=MIXALLOC(22401*sizeof(float)); wav[k]=MIXALLOC((n+2)*2); wlen[k]=n; wloop[k]=loop; return wt; }
static void wnorm(int k) { float m=1e-6f; const float* w=wt; for (int i=0;i<wlen[k];i++) if (fabsf(w[i])>m) m=fabsf(w[i]); m=.9f*32767/m; for (int i=0;i<wlen[k];i++) wav[k][i]=w[i]*m; wav[k][wlen[k]]=wloop[k]?wav[k][0]:0; }
/* a loop of 224 values holds four waves, that is 428.6 a second; h: which wave, how strong, where it starts */
static void wcyc(int k,int n,const float* h) { float* w=wnew(k,224,1); for (int i=0;i<224;i++) { w[i]=0; for (int j=0;j<n;j++) w[i]+=h[j*3+1]*sinf(6.2831853f*h[j*3]*(i%56)/56+h[j*3+2]); } wnorm(k); }
static void wlow(float* w,int n,float a) { float y=0; for (int i=0;i<n;i++) { y+=(w[i]-y)*a; w[i]=y; } }
#define T_ float t=i/24000.f
static void waves(void) { float h[36]; for (int i=0;i<12;i++) { h[i*3]=i+1; h[i*3+1]=1.f/(i+1); h[i*3+2]=(i+1)*(i+1)*.7f; } wcyc(STR,12,h); for (int i=0;i<8;i++) { h[i*3]=i*2+1; h[i*3+1]=1.f/(i*2+1); h[i*3+2]=0; } wcyc(LEAD,8,h);
	{ static const float a[]={1,1,0,2,.5f,.4f,3,.35f,1,4,.15f,2,5,.1f,.5f},b[]={1,1,0,3,.4f,0,5,.25f,1,8,.2f,0},c[]={1,1,0,2,.8f,1,3,.5f,2,4,.6f,.3f,6,.4f,1,8,.2f,2}; wcyc(BASS,5,a); wcyc(BELL,4,b); wcyc(ENG,6,c); }
	float* w=wnew(KICK,6500,0); for (int i=0;i<6500;i++) { T_; w[i]=sinf(6.2831853f*(48*t+9*(1-expf(-t*28))))*expf(-t*13); } wnorm(KICK);
	w=wnew(SNARE,4900,0); for (int i=0;i<4900;i++) { T_; w[i]=mrnd()*.8f*expf(-t*20)+sinf(6.2831853f*190*t)*.6f*expf(-t*28); } wnorm(SNARE);
	w=wnew(HAT,1750,0); { float l=0; for (int i=0;i<1750;i++) { T_; float r=mrnd(); w[i]=(r-l)*expf(-t*75); l=r; } } wnorm(HAT);
	w=wnew(BOOM,22400,0); for (int i=0;i<22400;i++) w[i]=mrnd(); wlow(w,22400,.12f); wlow(w,22400,.23f); for (int i=0;i<22400;i++) { T_; w[i]*=expf(-t*3.2f); } wnorm(BOOM);
	w=wnew(WIND,5600,1); for (int i=0;i<5600;i++) w[i]=mrnd(); wlow(w,5600,.23f); for (int i=0;i<750;i++) { float a=i/750.f; w[i]=w[i]*a+w[4850+i]*(1-a); } wlen[WIND]=4850; wnorm(WIND);
	w=wnew(ZAP,8400,0); for (int i=0;i<8400;i++) { T_; w[i]=sinf(6.2831853f*(2400*(1-expf(-t*9))/9))*expf(-t*7); } wnorm(ZAP); }
/* 48 voices; every one gets louder, falls to a level, goes on from there and ends */
typedef struct { const i16* w; U32 pos,end,step; int loop,on; float l,r,e; float up,down,level,hold,rel; int upx,holdx,holddn,relx; } Voice; static Voice vo[48];
static float mrate(int r,int dn) { return (dn?8-(r&3):7-(r&3))*powf(2,11-(r>>2))/32768; }
static void play(int c,int v,int s,int p,int l,int r,int a1,int a2) { Voice* q=&vo[c*24+v]; q->w=wav[s]; q->pos=0; q->end=(U32)wlen[s]<<16; q->loop=wloop[s]; q->step=(p>0x3FFF?0x3FFF:p)<<4; q->on=1; q->e=0; q->l=l*(9.f/16/16384*.656f*26000/.9f); q->r=r*(9.f/16/16384*.656f*26000/.9f);
	q->upx=a1>>15&1; q->up=mrate(a1>>8&127,0); q->down=8*powf(2,11-(a1>>4&15))/32768; q->level=((a1&15)+1)/16.f; q->holdx=a2>>15&1; q->holddn=a2>>14&1; q->hold=mrate(a2>>6&127,q->holddn); q->relx=a2>>5&1; q->rel=8*powf(2,11-(a2&31))/32768; }
static void off(int c,int v) { if (vo[c*24+v].on) vo[c*24+v].on=4; } static void quiet(void) { for (int i=0;i<48;i++) if (vo[i].on) vo[i].on=4; } static void vpitch(int c,int v,int p) { vo[c*24+v].step=p<<4; }
/* pitch of the half tones: 4096 plays 428.6 a second. Note 0 is A at 55 */
static int pitch(int n) { static const U16 tone[12]={526,557,590,625,662,702,743,788,834,884,937,992}; return tone[n%12]<<(n/12); }
/* four tunes: the basses of eight bars, major or minor, speed in pictures for a sixteenth */
static const U8 bass[4][8]={{12,12,19,19,17,17,12,19},{15,15,18,18,20,20,18,13},{12,12,12,12,15,15,17,10},{8,8,8,9,8,8,13,11}}, minor[4][8]={{0,0,0,0,0,0,0,0},{1,1,0,0,0,0,0,0},{1,1,1,1,0,0,0,0},{1,1,1,0,1,1,1,0}}, mspeed[4]={8,7,7,6};
static const U8 lead[4][16]={{0,99,7,99,12,99,11,7,99,4,99,7,2,99,4,99},{12,12,99,10,99,7,99,10,12,99,15,99,14,12,10,7},{0,99,99,3,99,99,7,99,10,99,7,99,3,99,5,99},{12,99,11,99,12,99,8,99,7,99,3,2,99,0,99,99}};
static void music(int k,int f,int len) { int sp=mspeed[k]; if (f%sp) return; int n=f/sp,st=n&15,b=(n>>4)&7,root=bass[k][b],mi=minor[k][b]; int full=n>=16||k>1;
	if (f>len-40) return;
	if (st==0) { static const U8 ma[4]={0,4,7,12}; for (int i=0;i<4;i++) { int q=24+root+ma[i]-(i==1&&mi); play(0,i*2+((n>>4)&1)*8,STR,pitch(q),0x0700,0x0480,0x8A8F,0x5FCF); play(0,i*2+1+((n>>4)&1)*8,STR,pitch(q)+pitch(q)/180,0x0480,0x0700,0x8A8F,0x5FCF); off(0,i*2+((n>>4)&1^1)*8); off(0,i*2+1+((n>>4)&1^1)*8); } }
	if ((k==2?(st&3)==2||st==0:(st&1)==0||k==3)) play(0,16,BASS,pitch(root+(k!=2&&(st&2)?12:0)),0x1500,0x1500,0x80CF,0x5FC9);
	if (full&&(st&3)==0&&(k!=0||(st&4)==0)) play(0,17,KICK,4096,0x2400,0x2400,0x80FF,0x1FC0);
	if (full&&(st&7)==4) play(0,18,SNARE,4096,0x1500,0x1800,0x80FF,0x1FC0);
	if (full&&((st&3)==2||(k&1))) play(0,19,HAT,4096+(st&1)*500,0x0A00,0x0600,0x80FF,0x1FC0);
	int l=lead[k][st]; if (l!=99&&(n>=8)) { play(0,20+(n&1),k==0||k==2?BELL:LEAD,pitch(36+root+l-(l==4&&mi)),0x0A00,0x0800,0x80AF,0xCF0A); play(0,22+(n&1),k==0||k==2?BELL:LEAD,pitch(36+root+l-(l==4&&mi)),0x0280,0x0480,0x99AF,0xCF0A); } }
static void noises(int k,int f) { if (k==0) { if (f==0) { play(1,0,WIND,2600,0x0C00,0x0C00,0x9FFF,0x5FCD); play(1,1,WIND,3900,0x0600,0x0900,0x9FFF,0x5FCD); } if (f%97==40) play(1,2+(f&1),WIND,5200,0x1400,0x0400,0xCAAF,0x5FCA); vpitch(1,0,2600+(f&255)*3); }
	if (k==1) { if (f==0) { play(1,4,ENG,800,0x0D00,0x0D00,0x80FF,0x5FCB); play(1,5,ENG,806,0x0A00,0x0A00,0x80FF,0x5FCB); play(1,6,WIND,1900,0x0900,0x0900,0x80FF,0x5FCB); } { int g=f%150,p=640+g*4+(f>>1); vpitch(1,4,p); vpitch(1,5,p+p/70); } if (f%110==70) play(1,7,ENG,1300,0x0200,0x0E00,0xB0AF,0x5FCA); }
	if (k==2&&f%224==0) play(1,8,WIND,7000,0x0500,0x0500,0xBFFF,0x5FCC);
	if (k==3) { if (f%50==25) play(1,10+((f/50)&3),BOOM,3400+(f%7)*200,0x2600,0x2000,0x80FF,0x1FC0); for (int i=0;i<6;i++) if (f%80==i*13+12) play(1,14+(i&1),BOOM,5200,0x1200,0x1800,0x80FF,0x1FC0); for (int i=0;i<6;i++) if (f%80==i*13) play(1,16+i,ZAP,4096+i*300,i&1?0x1000:0x0600,i&1?0x0600:0x1000,0x80FF,0x1FC0); } }
/* f: picture changes since the title page came */
static void mix_events(int f) { if (f<TITLE-12) { if (f%8==0&&f>8) { static const U8 up[8]={0,7,12,16,19,16,12,7}; int n=f/8; if (f<200) play(0,20+(n&3),BELL,pitch(24+(n>>3&1?17:12)+up[n&7]),0x0800,0x0800,0x80AF,0xCE0B); } return; }
	int g=f-TITLE-SETUP; if (g<0) return; int k=g/TICKS,q=g%TICKS; if (k<4) { if (q==600) quiet(); if (q<600) { music(k,q,600); noises(k,q); } }
	else if (g>=4*TICKS+24&&g<4*TICKS+400&&g%10==4) { static const U8 en[12]={0,4,7,12,16,19,24,19,24,28,31,36}; int n=(g-4*TICKS-24)/10; if (n<12) play(0,n*2,BELL,pitch(24+en[n]),0x0A00,0x0A00,0x80AF,0xCF0E); } else if (g==4*TICKS+420) quiet(); }
static void mix_open(void) { waves(); }
static int mixf; /* the next picture change to work out */
static void mix_block(i16* out) { static i32 a[MB*2]; mix_events(mixf++); memset(a,0,sizeof a);
	for (int n=0;n<48;n++) { Voice* q=&vo[n]; if (!q->on) continue; for (int b=0;b<MB&&q->on;b+=16) { float e=q->e; /* how loud after 16 more values */
			if (q->on==1) { e+=q->up*32*(q->upx&&e>.75f?.25f:1); if (e>=1) { e=1; q->on=2; } } else if (q->on==2) { e-=q->down*32*e; if (e<=q->level) { e=q->level; q->on=3; } } else if (q->on==3) { if (q->holddn) e-=q->hold*32*(q->holdx?e:1); else e+=q->hold*32; } else e-=q->rel*32*(q->relx?e:1);
			if (q->down*32>1&&q->on==2) { e=q->level; q->on=3; } if (e>1) e=1; if (e<0) e=0; i32 l=q->e*q->l*16,r=q->e*q->r*16,dl=((i32)(e*q->l*16)-l)/16,dr=((i32)(e*q->r*16)-r)/16; q->e=e; const i16* w=q->w; U32 p=q->pos,st=q->step; i32* o=a+b*2;
			for (int i=0;i<16;i++) { const i16* k=w+(p>>16); i32 s=k[0]+((k[1]-k[0])*(i32)(p>>4&0xFFF)>>12); o[0]+=s*(l>>4)>>15; o[1]+=s*(r>>4)>>15; o+=2; l+=dl; r+=dr; p+=st; if (p>=q->end) { if (q->loop) p-=q->end; else { q->on=0; break; } } } q->pos=p; if (q->on>=3&&e<.0001f) q->on=0; } }
	for (int i=0;i<MB*2;i++) { i32 s=a[i]; out[i]=s>32700?32700:s<-32700?-32700:s; } }
/* works out everything up to `to`; where the picture ran ahead, the notes are kept but not the sound between */
static void mix_skip(int to) { while (mixf<to) mix_events(mixf++); }
