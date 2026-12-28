/* logic.h : from the Atari 7800 version, with room for own code in more places (PULL, see logic_z80.s). What is the same on every console of this group: sparks that push each other away, 24 springs, the shaking of the beat. Whole numbers only, so that every run and every emulator gets the same. After the logic() of the Dreamcast version.
   One spark a step is held against all others, 6 springs a step move on. Needs u8 s8 u16 s16, ZP, NB (sparks) */
#ifdef PULL
extern u16 rs; extern s16 sp[24],sv[24];
#else
static ZP u16 rs;
#endif
static ZP u16 step, ck, ch; static ZP u8 part;
/* places and speeds in two bytes each, the low ones and the high ones apart: that is what an 8 bit processor is quick with. MOVE: written in the console's own language, does the same as sparks_move here */
#ifdef MOVE
extern u8 xl[NB],xh[NB],yl[NB],yh[NB],vxl[NB],vxh[NB],vyl[NB],vyh[NB],life[NB]; extern ZP u8 fall_,bounce_; void sparks_move(void);
#else
static u8 xl[NB],xh[NB],yl[NB],yh[NB],vxl[NB],vxh[NB],vyl[NB],vyh[NB],life[NB]; static ZP u8 fall_,bounce_;
static void sparks_move(void) { u8 i=NB; u16 a; while (i--) { if (!life[i]) continue; --life[i]; a=(u16)(xh[i]<<8|xl[i])+(u16)(vxh[i]<<8|vxl[i]); xl[i]=(u8)a; xh[i]=a>>8; a=(u16)(yh[i]<<8|yl[i])+(u16)(vyh[i]<<8|vyl[i]); yl[i]=(u8)a; yh[i]=a>>8; a=(u16)(vyh[i]<<8|vyl[i])+(u16)(s16)(s8)fall_;
	if (yh[i]>=215) { if (bounce_&&!(a&0x8000)) a=(u16)-(a>>1); else life[i]=0; } vyl[i]=(u8)a; vyh[i]=a>>8; if (xh[i]>=159) life[i]=0; } }
#endif
static void put(u8* l,u8* h,u8 i,u16 v) { l[i]=(u8)v; h[i]=v>>8; } static u8 shake;
#ifndef PULL
static s16 sp[24], sv[24];
#endif
#ifdef PULL
extern u8 at_; void pull(void); void springs(void);
#endif
static u8 rnd(void) { rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return (u8)rs; }
static void logic_start(u8 k) { u8 i; part=k; step=0; { static const u16 seed[4]={0x1D35,0x7A4B,0xC0D7,0x5E19}; rs=seed[k]; } shake=0; for (i=0;i<NB;++i) { life[i]=xl[i]=xh[i]=yl[i]=yh[i]=vxl[i]=vxh[i]=vyl[i]=vyh[i]=0; } for (i=0;i<24;++i) { sp[i]=((s16)i-12)*200; sv[i]=0; } }
static __attribute__((noinline)) void born(u8 i) { u8 a=rnd(),b=rnd(); life[i]=part==3?70:120; put(vxl,vxh,i,((s16)(b&63)-32)*4);
	if (part==0) { xl[i]=0; xh[i]=(u16)(a<160?a:a-128); yl[i]=0; yh[i]=(u16)(20+(b>>1)); put(vyl,vyh,i,-20); }
	else if (part==1) { xl[i]=0; xh[i]=(u16)((a&1?40:100)+(b&31)); yl[i]=0; yh[i]=(u16)(120+(a>>2)); put(vyl,vyh,i,-200-(s16)a); }
	else if (part==2) { xl[i]=0; xh[i]=(u16)(30+(a>>1)); yl[i]=0; yh[i]=(u16)(50+(b>>1)); put(vyl,vyh,i,0); }
	else { xl[i]=0; xh[i]=(u16)(24+(a&3)*36+(b&7)); yl[i]=0; yh[i]=(u16)176; put(vyl,vyh,i,-500-((s16)b<<1)); } }
static __attribute__((noinline)) void logic(void) { static const s8 fall[4]={-1,9,0,14}; static const u8 every[4]={10,6,10,9}; static ZP u8 i,j,cnt; static ZP u8 x,y,d; static ZP s16 vx,vy; 
	if (++cnt>=every[part]||step==0) { cnt=0; for (i=0;i<NB;++i) if (!life[i]) { born(i); break; } }
	fall_=fall[part]; bounce_=part&1; sparks_move();
	{ static ZP u8 turn; if (step==0||++turn>=NB) turn=0; i=turn; } 
#ifdef PULL
	at_=i; if (life[i]) pull(); /* written in the console's own language, the same as below */
#else
	if (life[i]) { x=xh[i]; y=yh[i]; vx=vy=0; for (j=0;j<NB;++j) if (j!=i&&life[j]) { d=xh[j]-x; if ((u8)(d+20)>40) continue; vx-=(s8)d; d=yh[j]-y; if ((u8)(d+40)>80) continue; vy-=(s8)d; } put(vxl,vxh,i,(u16)(vxh[i]<<8|vxl[i])+vx); put(vyl,vyh,i,(u16)(vyh[i]<<8|vyl[i])+vy); }
#endif
	d=part==3?15:part==1?20:40; { static ZP u8 beat; if (step==0) beat=0; if (!beat) { shake=255; beat=d; } --beat; } shake-=shake>>3;
	j=((u8)step&3)*6;
#ifdef PULL
	at_=j; springs(); j+=6;
#else
	for (d=0;d<6;++d,++j) { s16 e=sp[j]; vx=sv[j]; vx-=vx>>4; vx-=e>>6; e-=sp[j?j-1:23]; if (e<128&&e>-128) vx+=e<0?-24:24; vx+=(s8)(rnd()&15)-8; sv[j]=vx; sp[j]+=vx; }
#endif
	ck=(u16)(ck<<1|ck>>15)+(u16)(xh[i]<<8|xl[i])+(u16)sp[j-1]; ch=(u16)(ch<<1|ch>>15)^(u16)(yh[i]<<8|yl[i])^(u16)sv[j-1]^shake; ++step; }
