/* run.h : the run: title page, four scenes, result page */
static void begin(void) { o=ot; pk=pkt; for (int i=0;i<OTN;i++) o[i]=NIL; }
/* draw the list, far to near; the sound is fed on the way */
static void render(void) { int n=0; for (int z=OTN;z--;) for (u32 i=ot[z];i!=NIL;) { const u32* p=pkt+i; command(p+1); i=p[0]&0xFFFFFF; if (!(++n&31)) listen(); } }
static void flip(void) { u32* d=(u32*)lcd_get_frame(); const u32* q=(const u32*)frame_; for (int i=320*240/16;i--;d+=8,q+=8) { d[0]=q[0]; d[1]=q[1]; d[2]=q[2]; d[3]=q[3]; d[4]=q[4]; d[5]=q[5]; d[6]=q[6]; d[7]=q[7]; } lcd_set_frame(); listen(); }
/* the title's night behind the cat, as in the Dreamcast version; its steps are broken up by a fine pattern */
static void title_back(void) { static const u8 D[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}};
	for (int y=0;y<240;y++) { s32 r=10+(74-10)*y/240,g=4+(24-4)*y/240,b=16+(48-16)*y/240; u32 c[4]; for (int x=0;x<4;x++) { int d=D[y&3][x]; c[x]=((r+(d>>1))>>3)<<11|((g+(d>>2))>>2)<<5|((b+(d>>1))>>3); } for (int x=0;x<320;x++) frame_[y*320+x]=c[x&3]; } }
static void start_screen(void) { CT(24,160<<16); CT(25,120<<16); fine_=0; }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static int fps[4],low[4],speed[4]; /* pictures a second and the slowest second, both times ten and as they are; steps a second as a part of full speed, in thousandths */
static u32 check;
static void scene(int k,u32 start) {
	start_screen(); memset(bits,0,sizeof bits); memset(gs,0,sizeof gs); memset(gv,0,sizeof gv); shake=0; rs=k*7919+1; step=now=0; fine_=k>1; cx=cy=cz=0;
	if (k==0) flight_in(); else if (k==1) race_in(); else if (k==2) crowd_in(); else battle_in();
	until(start); song(40+k*105,40+(k+1)*105);
	u32 first=0,last=0,mark=0; int pics=0,inmark=0,worst=999,last_step=0;
	for (;step<STEPS_;step++) { now=step; half_=step&1; logic(k); if (step%PACE) continue;
		
		begin(); film_step(); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle();
		render();
		until(start+step); flip(); u32 t=now_tick();
		if (!pics) first=mark=t; else { inmark++; if (t-mark>=60) { int f=(inmark*60+(t-mark)/2)/(t-mark); if (f<worst) worst=f; mark=t; inmark=0; } }
		last=t; last_step=step; pics++; }
	u32 took=last-first; if (!took) took=1; fps[k]=((pics-1)*600+took/2)/took; speed[k]=(last_step*1000+took/2)/took; if (speed[k]>1000) speed[k]=1000; low[k]=worst==999?(fps[k]+5)/10:worst;
	/* the check: all that moves by rules of its own, and the last picture as it was drawn */
	for (int i=0;i<24;i++) { ch=(ch<<1|ch>>31)^gs[i]; ck=(ck<<1|ck>>31)+gv[i]+ch; } for (int i=0;i<96;i++) { ch+=bits[i].x*31+bits[i].y; ck^=(ch<<3)+bits[i].z; } ck+=rs;
	{ u32 h=check; const u32* p=(const u32*)frame_; for (int i=0;i<320*240/2;i++) h=((h<<5)|(h>>27))+p[i]; check=h^k; }
	until(start+SLOT); }
static char* digits(char* e,int v,int point) { return num(e,v,point); }
static void right(int x,int y,const char* t,int c) { put(x-length(t)*7,y,t,c); }
/* the mean of the four speeds, each a part of full speed, of 1000 */
static int score_of(void) { unsigned long long p=1; for (int i=0;i<4;i++) p*=(u32)speed[i]; int lo=0,hi=1000; while (lo<hi) { int m=(lo+hi+1)/2; unsigned long long q=(unsigned long long)(m*m)*(u32)(m*m); if (q<=p) lo=m; else hi=m-1; } return lo; }
static void panel(int score,int before,u32 v) { char b[48],*e=b+40;
	for (int y=31;y<229;y++) for (int x=18;x<302;x++) frame_[y*320+x]=y<33||y>=227?C_ROSE:RGB(0x1a,0x0a,0x12);
	middle(38,"YOU HAVE BEEN MEASURED",C_GOLD);
	put(28,57,"SCENE",C_GREY); put(84,57,"REAL FPS",C_GREY); put(148,57,"LOWEST",C_GREY); put(198,57,"SPEED",C_GREY); put(240,57,"GAME FPS",C_GREY);
	for (int i=0;i<4;i++) { int y=70+i*12; put(28,y,NAME[i],C_BONE); right(139,y,digits(e,fps[i],1),C_GOLD); right(189,y,digits(e,low[i],0),C_BONE); e[0]=0; char* s=digits(e-1,(speed[i]+5)/10,0); e[-1]='%'; e[0]=0; right(232,y,s,C_BONE); right(295,y,"60.0",C_BONE); }
	{ char* s=digits(e,score,0); int x=(320-length(s)*14-14-100)/2; put_big(x,117,s,C_GOLD); put_big(x+length(s)*14+10,117,"OF 1000",C_GOLD); }
	if (score>=1000) middle(141,"NOBODY IS LEFT TO FORGIVE YOU.",C_ROSE);
	else { char t[48]; char* q=t; for (const char* s="THE OTHER ";*s;) *q++=*s++; for (const char* s=digits(e,1000-score,0);*s;) *q++=*s++; for (const char* s=" FORGIVE YOU.";*s;) *q++=*s++; *q=0; middle(141,t,C_ROSE); }
	put(68,152,"LAST TIME",C_GREY); put(190,152,before?digits(e,before,0):"--",C_BONE); put(68,164,"BEST SCORE",C_GREY); put(190,164,kept[1]?digits(e,kept[1],0):"--",C_BONE);
	for (int i=0;i<8;i++) { int d=v>>(28-i*4)&15; b[i]=d<10?'0'+d:'A'+d-10; } b[8]=0; put(68,178,"SAME RUN CHECK",C_GREY); put(182,178,b,C_BONE); middle(190,v==EXPECT?"AS IT SHOULD BE":"NOT AS IT SHOULD BE",v==EXPECT?C_GREY:C_ROSE);
	middle(203,"PurMark Emulation Benchmarks",C_GREY); middle(214,CONSOLE ", VERSION " VERSION,C_GREY); }
int main(void) {
	static const Sound S={RATE,16,1,100}; extern u8 bss_[],bss_end[]; for (u8* p=bss_;p<bss_end;p++) *p=0; wave=waveout_open(&S);
	/* a tick begins just before a picture of the screen ends: an emulator hands a picture over there and goes on with the next one, so no time is lost */
	lcd_set_frame(); clock0=GetTickCount()-300;
	load(640,192,64,64,letters); load(704,0,128,256,sky_pic); load(832,0,192,256,large); load(640,256,192,256,large2); load(320,480,256,1,large_pal); { static u16 c[256]; for (int i=0;i<128;i++) c[i]=large_pal[256+i]; for (int i=0;i<16;i++) c[128+i]=font_pal[i]; load(320,481,256,1,c); } load(320,482,256,1,sky_pal); load(320,483,256,1,film_pal);
	start_screen(); load_kept();
	if (PART>=0) for (;;) scene(PART,now_tick());
	u32 start=now_tick()+2; until(start); song(0,40);
	for (now=0;now<INTRO;now+=PACE) { step=now; half_=now&1; begin(); film_step(); title(); title_back(); render(); title_words(); until(start+now); flip(); }
	start+=INTRO; start_screen(); ch=ck=0; check=0;
	for (int k=0;k<4;k++) { scene(k,start); start+=SLOT; if ((s32)(now_tick()-start)>0) start=now_tick(); }
	u32 v=check^ch^(ck<<7|ck>>25); int score=score_of(),before=kept[0]; if (score) { kept[0]=score; if (score>kept[1]) kept[1]=score; save_kept(); }
	start_screen(); until(start); song(460,500); fine_=1; now=0;
	for (u32 t=0;;t+=PACE) { step=now; half_=now&1; begin(); film_step(); mouth(); render(); panel(score,before,v); until(start+t); flip(); now+=PACE; if (now>16383) now-=4096; } }
